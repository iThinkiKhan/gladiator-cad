"""Runs tools/drive_calibrate.py against a simulated gateway on 127.0.0.1. No hardware."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TOOL = pathlib.Path(__file__).resolve().parents[1] / "tools/drive_calibrate.py"

class Robot:
    """RIGHT track 10 % stronger. Ramps, coasts and drops the session like the S3."""
    def __init__(self, drop_after=None, state=None):
        self.lock, self.t0, self.last = threading.Lock(), time.monotonic(), time.monotonic()
        self.l = self.r = self.tl = self.tr = 0.0; self.yaw = 175.0; self.epoch, self.client, self.armed = 5, 0, False
        self.renewed = 0; self.drop, self.state, self.commands = drop_after, state, []
    def tick(self):
        now = time.monotonic(); dt, self.last = now - self.last, now
        if self.armed and (now - self.renewed > .35 or (self.drop and now - self.armedAt > self.drop)):
            self.armed, self.client, self.tl, self.tr = False, 0, 0, 0; self.epoch += 1
        for side, target in (("l", self.tl), ("r", self.tr)):
            v = getattr(self, side); setattr(self, side, v + max(-250*dt, min(250*dt, target - v)))
        self.yaw = (self.yaw + (1.1*self.r - self.l) * dt + 180) % 360 - 180
    def field(self):
        with self.lock:
            self.tick()
            return {"connected": True, "transport": "UART", "volts": 15.1, "amps": 2.0, "controller": {
                "s3Ms": 100000 + int((self.last - self.t0)*1000), "epoch": self.epoch, "client": self.client, "armed": self.armed,
                "state": self.state or ("DRIVE" if self.armed else "SAFE"), "battery": "OK", "batteryLockout": False,
                "owner": 4 if self.armed else 0, "leftPercent": round(self.l), "rightPercent": round(self.r)},
                "sensors": {"imu": {"meta": {"health": "OK"}, "gameDerived": {"valid": True, "yawDeg": self.yaw, "rollDeg": -14.75, "pitchDeg": 4.93}}}}
    def control(self, c):
        with self.lock:
            self.tick(); self.commands.append(c)
            if c["epoch"] != self.epoch: return
            if c["operation"] == 1: self.armed, self.client, self.armedAt = True, c["client"], self.last
            if c["operation"] == 2 and self.armed: self.tl, self.tr = c["left"], c["right"]
            if c["operation"] == 0: self.armed, self.client, self.tl, self.tr = False, 0, 0, 0; self.epoch += 1
            self.renewed = self.last

def serve(robot):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def reply(self, d):
            b = json.dumps(d).encode(); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self): self.reply(robot.field() if self.path == "/api/field" else {"uartStable": True, "uptimeMs": 100000})
        def do_POST(self):
            robot.control(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); self.reply({"queued": True})
        def log_message(self, *a): pass
    s = ThreadingHTTPServer(("127.0.0.1", 0), H); s.handle_error = lambda *a: None  # a client exiting mid-poll
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port

def tool(port, out, *args):
    return subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args)], capture_output=True, text=True, timeout=60,
                          env={**os.environ, "DRIVE_CAL_HOST": f"127.0.0.1:{port}", "DRIVE_CAL_OUT": out})

with tempfile.TemporaryDirectory() as out, tempfile.TemporaryDirectory() as bad:
    jobs, res = [], {}
    def job(name, robot, where, *args):
        port = serve(robot)
        t = threading.Thread(target=lambda: res.__setitem__(name, (tool(port, where, *args), robot))); t.start(); jobs.append(t)
    job("a", Robot(), out, "run", "a", "--forward", 50, 49, "--back", 50, 49)
    job("b", Robot(), out, "run", "b", "--forward", 44, 50, "--back", 44, 50)
    job("drop", Robot(drop_after=1.2), bad, "run", "d", "--forward", 50, 49, "--back", 50, 49)
    job("busy", Robot(state="ARMED"), bad, "run", "e", "--forward", 50, 49, "--back", 50, 49)
    job("equal", Robot(), bad, "run", "f", "--forward", 50, 50, "--back", 50, 49)
    job("level", Robot(), out, "level", "x", "--seconds", 3, "--mount", -10.65, 4.96)
    for t in jobs: t.join()
    for n in "ab":
        r, robot = res[n]; assert r.returncode == 0, r.stdout + r.stderr
        assert not robot.armed and robot.commands[-1]["operation"] == 0 and max(abs(c["left"]) for c in robot.commands) <= 50
    assert res["drop"][0].returncode == 1 and "session lost" in res["drop"][0].stdout and res["drop"][1].commands[-1]["operation"] == 0
    assert res["busy"][0].returncode and not res["busy"][1].commands, "nothing is sent to a robot that is not SAFE"
    assert res["equal"][0].returncode and not res["equal"][1].commands
    fit = tool(1, out, "fit").stdout
    for line in ("FORWARD_TRIM = -5", "REVERSE_TRIM = -5"): assert line in fit, fit   # (1.1-1)/(1.1+1) = 4.8 % held on RIGHT
    assert res["level"][0].returncode == 0, res["level"][0].stderr
    spec = importlib.util.spec_from_file_location("cal", TOOL); cal = importlib.util.module_from_spec(spec); spec.loader.exec_module(cal)
    roll, pitch = cal.new_mount(-14.75, 4.93, {"ROLL": -10.65, "PITCH": 4.96})
    assert abs(roll - 4.0) < .15 and abs(pitch + .1) < .15, (roll, pitch)
    print(fit + "Calibration tool passed: full cycle, fit, lost session, busy robot, equal-track refusal, level.")
