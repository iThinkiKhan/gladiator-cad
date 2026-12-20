"""Drive-trim and IMU-level calibration for Gladiator, through the C6's normal control session.

  python -I tools/drive_calibrate.py run LABEL --forward 50 49 --back 50 49 [--power 50] [--seconds 2.5]
  python -I tools/drive_calibrate.py fit [--power 50]
  python -I tools/drive_calibrate.py level LABEL          (robot still; moves nothing)
  python -I tools/drive_calibrate.py mount LABEL_A LABEL_B (readings facing opposite ways)

`run` drives forward, coasts, drives back, then disarms. Robot on the floor with about 2 m clear
each way, someone beside it, nobody else driving. LEFT and RIGHT are magnitudes; keep them
different by at least 1 so the S3's own straight trim stays out of the measurement.
Commands renew every 50 ms, and the S3 stops by itself about 350 ms after they cease. Any
unexpected state disarms. It never takes control from another operator and never touches the mast.

`fit` turns the runs into trim percentages for FORWARD_TRIM / REVERSE_TRIM in src/Orientation.h:
positive holds LEFT back, negative holds RIGHT back. Yaw + is counter-clockwise from above.
Results go to diagnostics/drive-calibration/.
"""
import argparse, json, math, os, pathlib, random, threading, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(os.environ.get("DRIVE_CAL_OUT") or ROOT / "diagnostics/drive-calibration")
HOST = os.environ.get("DRIVE_CAL_HOST", "192.168.8.1")  # a test fixture may use 127.0.0.1:port
assert HOST == "192.168.8.1" or HOST.startswith("127.0.0.1:"), "only the robot's gateway or a local fixture"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
SETTLE_S = 0.9  # ignore this much of each burst: ramp, track slack and status delay


def get(path, timeout=0.4):
    with OP.open(f"http://{HOST}{path}", timeout=timeout) as r:
        return json.load(r)


def wrap(deg):
    return (deg + 180) % 360 - 180


def imu_of(s):
    return (s.get("sensors") or {}).get("imu") or {}


def check_ready(s):
    c, imu = s["controller"], imu_of(s)
    meta = (imu.get("meta") or {}).get("health")
    problems = [text for bad, text in (
        (not s.get("connected") or str(s.get("transport")).upper() != "UART", "S3 not connected over UART"),
        (c.get("state") != "SAFE" or c.get("armed"), f"S3 is {c.get('state')}, not SAFE"),
        (c.get("batteryLockout") or c.get("battery") != "OK", f"battery {c.get('battery')}"),
        (c.get("owner") not in (0, 4), "another control source is active"),
        (c.get("s3Ms", 0) <= 90000, "S3 up less than 90 s"),
        (meta not in ("OK", "DEGRADED") or not (imu.get("gameDerived") or {}).get("valid"), f"IMU {meta}")) if bad]
    g = get("/api/status", 2)
    if not g.get("uartStable") or g.get("uptimeMs", 0) <= 90000:
        problems.append("C6 link not settled")
    if problems:
        raise RuntimeError("not ready: " + "; ".join(problems))


class Cycle:
    def __init__(self, a):
        self.a, self.client, self.seq, self.epoch = a, random.randint(1, 2**31 - 1), 0, 0
        self.key = "fixture" if HOST != "192.168.8.1" else json.loads(
            (ROOT / "diagnostics/gateway-private/credentials.json").read_text())["adminKey"]
        self.latest, self.at, self.log = None, 0.0, []
        self.t0, self.stop = time.monotonic(), threading.Event()

    def send(self, op, left=0, right=0, deadman=0, observed=0):
        self.seq += 1
        body = dict(epoch=self.epoch, client=self.client, sequence=self.seq, observedMs=observed, operation=op,
                    deadman=deadman, overdrive=0, power=self.a.power, left=left, right=right)
        req = urllib.request.Request(f"http://{HOST}/api/control", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "X-Gladiator-Key": self.key})
        with OP.open(req, timeout=0.3) as r:
            reply = json.loads(r.read() or b"{}")
        if reply.get("result"):
            raise RuntimeError(f"S3 rejected operation {op}: {reply}")

    def poll(self):
        while not self.stop.is_set():
            try:
                s = get("/api/field")
                self.latest, self.at = s, time.monotonic()
                c, p = s["controller"], ((s.get("sensors") or {}).get("power") or {}).get("derived") or {}
                g = imu_of(s).get("gameDerived") or {}
                self.log.append(dict(t=round(self.at - self.t0, 3), phase=self.phase, s3Ms=c.get("s3Ms"),
                    state=c.get("state"), left=c.get("leftPercent"), right=c.get("rightPercent"),
                    yaw=g.get("yawDeg") if g.get("valid") else None, volts=s.get("volts"),
                    amps=s.get("amps") or p.get("currentAmps")))
            except Exception:
                pass  # hold() aborts on age
            time.sleep(0.04)

    def hold(self, phase, seconds, left=0, right=0, deadman=0):
        self.phase = phase
        end = time.monotonic() + seconds
        while (t := time.monotonic()) < end:
            if t - self.at > 0.3:
                raise RuntimeError(f"status lost during {phase}")
            c = self.latest["controller"]
            if not self.latest.get("connected") or c.get("batteryLockout") or not c.get("armed") or c.get("client") != self.client:
                raise RuntimeError(f"session lost during {phase}: {c.get('state')} battery {c.get('battery')}")
            self.send(2, left, right, deadman, c["s3Ms"])
            time.sleep(max(0, 0.05 - (time.monotonic() - t)))

    def disarm(self):
        for _ in range(5):
            try:
                self.send(0)
                return True
            except Exception:
                time.sleep(0.05)
        return False

    phase = "start"

    def run(self):
        a, error = self.a, None
        s = get("/api/field", 2)
        check_ready(s)  # nothing has been sent yet
        threading.Thread(target=self.poll, daemon=True).start()
        try:
            self.epoch = s["controller"]["epoch"]
            self.send(1, observed=s["controller"]["s3Ms"])
            limit = time.monotonic() + 1
            while not (self.latest and self.latest["controller"].get("armed") and self.latest["controller"].get("client") == self.client):
                if time.monotonic() > limit:
                    raise RuntimeError("no arm confirmation")
                time.sleep(0.03)
            self.hold("settle", 0.3)
            print(f"Forward {a.seconds} s, L/R {a.forward[0]}/{a.forward[1]}", flush=True)
            self.hold("forward", a.seconds, a.forward[0], a.forward[1], 1)
            self.hold("coast1", 1.3)
            print(f"Back {a.seconds} s, L/R {a.back[0]}/{a.back[1]}", flush=True)
            self.hold("backward", a.seconds, -a.back[0], -a.back[1], 1)
            self.hold("coast2", 1.3)
        except (Exception, KeyboardInterrupt) as e:
            error = f"{type(e).__name__}: {e}"
            print("ABORT", error, flush=True)
        finally:
            print("Disarmed." if self.disarm() else "WARNING: disarm not acknowledged; the S3 stops itself within about 350 ms.", flush=True)
            self.phase = "after"
            time.sleep(0.4)
            self.stop.set()
        return error


def measure(samples, phase):
    rows = [r for r in samples if r["phase"] == phase]
    if not rows:
        return None
    start = rows[0]["t"]
    rows = [r for r in rows if r["t"] - start >= SETTLE_S and r["yaw"] is not None]
    if len(rows) < 6 or rows[-1]["t"] - rows[0]["t"] < 0.6:
        return None
    # Least squares through unwrapped yaw, on the S3's own clock.
    xs, ys, yaw = [], [], rows[0]["yaw"]
    for r in rows:
        yaw += wrap(r["yaw"] - yaw)
        xs.append(r["s3Ms"] / 1000)
        ys.append(yaw)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if not sxx:
        return None
    left, right = rows[-1]["left"], rows[-1]["right"]
    amps = [r["amps"] for r in rows if isinstance(r["amps"], (int, float))]
    total = abs(left) + abs(right)
    return dict(applied=[left, right], yawRate=round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx, 2),
                trim=round(100 * (abs(right) - abs(left)) / total, 1) if total else None,
                amps=round(sum(amps) / len(amps), 2) if amps else None)


def cmd_run(a):
    for side in a.forward + a.back:
        assert 15 <= side <= a.power, "each track between 15 and --power"
    assert 25 <= a.power <= 75 and a.power % 25 == 0, "power 25, 50 or 75"
    assert 1.6 <= a.seconds <= 2.5, "burst 1.6 to 2.5 s"
    if a.forward[0] == a.forward[1] or a.back[0] == a.back[1]:
        raise SystemExit("Keep LEFT and RIGHT different by at least 1, so the S3's stored trim is not applied.")
    path = OUT / f"{a.label}.json"
    if path.exists():
        raise SystemExit(f"{path.name} already exists; use a new label")
    cycle = Cycle(a)
    error = cycle.run()
    result = dict(label=a.label, power=a.power, seconds=a.seconds, requested=dict(forward=a.forward, back=a.back),
                  error=error, forward=measure(cycle.log, "forward"), backward=measure(cycle.log, "backward"), samples=cycle.log)
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=1))
    for d in ("forward", "backward"):
        print(f"{d:8} {result[d]}")
    return 1 if error else 0


def zero_crossing(points):
    """Trim that gives no turn, from [(trim, yaw rate)]. Needs two different trims."""
    if len({t for t, _ in points}) < 2:
        return None
    mt, mr = (sum(p[i] for p in points) / len(points) for i in (0, 1))
    slope = sum((t - mt) * (r - mr) for t, r in points) / sum((t - mt) ** 2 for t, _ in points)
    if abs(slope) < 0.05:
        return None
    trim = mt - mr / slope
    worst = max(abs(r - (mr + slope * (t - mt))) for t, r in points)
    inside = min(t for t, _ in points) - 3 <= trim <= max(t for t, _ in points) + 3
    return dict(trim=trim, slope=slope, worst=worst, inside=inside)


def cmd_fit(a):
    runs = [json.loads(p.read_text()) for p in sorted(OUT.glob("*.json"))]
    for power in ([a.power] if a.power else (25, 50, 75)):
        for d, table in (("forward", "FORWARD_TRIM"), ("backward", "REVERSE_TRIM")):
            points = [(r[d]["trim"], r[d]["yawRate"]) for r in runs
                      if r.get("power") == power and not r.get("error") and not r.get("exclude") and r.get(d) and r[d]["trim"] is not None]
            if not points:
                continue
            for t, rate in points:
                print(f"  {power} % {d:8} trim {t:+6.1f}  yaw {rate:+7.2f} deg/s")
            z = zero_crossing(points)
            # More trim slows LEFT: a left (CCW, +) turn forward, a right (-) one in reverse.
            if not z or (z["slope"] > 0) != (d == "forward"):
                print(f"{power} % {d}: no usable fit yet; run again with a different L/R split")
            else:
                print(f"{power} % {d}: {table} = {z['trim']:+.0f}   ({len(points)} runs, {z['slope']:+.2f} deg/s per %, "
                      f"worst miss {z['worst']:.1f} deg/s)" + ("" if z["inside"] else "  EXTRAPOLATED: confirm with a run there"))
    return 0


def cmd_level(a):
    rolls, pitches, yaws, end = [], [], [], time.monotonic() + a.seconds
    while time.monotonic() < end:
        s = get("/api/field", 1)
        if s["controller"].get("state") != "SAFE":
            raise SystemExit("robot is not SAFE; leave it parked")
        g = imu_of(s).get("gameDerived") or {}
        if g.get("valid"):
            rolls.append(g["rollDeg"]); pitches.append(g["pitchDeg"]); yaws.append(g["yawDeg"])
        time.sleep(0.1)
    if len(rolls) < 20 or max(max(v) - min(v) for v in (rolls, pitches)) > 0.8:
        raise SystemExit("IMU not steady; leave the robot still and repeat")
    mount = {m: constant(m) for m in ("ROLL", "PITCH")} if a.mount is None else dict(zip(("ROLL", "PITCH"), a.mount))
    r = dict(roll=sum(rolls) / len(rolls), pitch=sum(pitches) / len(pitches), yaw=yaws[-1], mount=mount)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"level-{a.label}.txt").write_text(json.dumps(r))
    print(f"roll {r['roll']:+.2f}  pitch {r['pitch']:+.2f}  yaw {r['yaw']:+.1f}  (mount in firmware {mount['ROLL']}, {mount['PITCH']})")
    return 0


def constant(axis):
    text = (ROOT / "src/BoardConfig.h").read_text(encoding="utf-8")
    return float(text.split(f"IMU_MOUNT_{axis}_DEG = ")[1].split("F;")[0])


def quat(roll, pitch):
    r, p = math.radians(roll) / 2, math.radians(pitch) / 2
    return (math.cos(r) * math.cos(p), math.sin(r) * math.cos(p), math.cos(r) * math.sin(p), -math.sin(r) * math.sin(p))


def mul(a, b):
    return (a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3], a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2],
            a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1], a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0])


def new_mount(roll, pitch, old):
    """BNO085Sensor.cpp: reading = sensor * conj(mount) * Rz(180). Solve for a level chassis."""
    w, x, y, z = mul(mul(quat(roll, pitch), (0, 0, 0, -1)), quat(old["ROLL"], old["PITCH"]))
    return (math.degrees(math.atan2(2*(w*x + y*z), 1 - 2*(x*x + y*y))),
            math.degrees(math.asin(max(-1, min(1, 2*(w*y - z*x))))))


def cmd_mount(a):
    r = [json.loads((OUT / f"level-{n}.txt").read_text()) for n in (a.first, a.second)]
    if r[0]["mount"] != r[1]["mount"]:
        raise SystemExit("the two readings used different firmware mount values; repeat both")
    turned = abs(wrap(r[1]["yaw"] - r[0]["yaw"]))
    if turned < 165:
        raise SystemExit(f"headings are only {turned:.0f} deg apart; turn the robot to face the other way")
    both = [new_mount(v["roll"], v["pitch"], v["mount"]) for v in r]
    roll, pitch = ((both[0][i] + both[1][i]) / 2 for i in (0, 1))
    print(f"IMU_MOUNT_ROLL_DEG = {roll:.2f}F\nIMU_MOUNT_PITCH_DEG = {pitch:.2f}F\n(floor slope removed: "
          f"{abs(both[0][0] - both[1][0]) / 2:.2f} deg roll, {abs(both[0][1] - both[1][1]) / 2:.2f} deg pitch)")
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    q = sub.add_parser("run"); q.add_argument("label")
    q.add_argument("--forward", nargs=2, type=int, required=True, metavar=("L", "R"))
    q.add_argument("--back", nargs=2, type=int, required=True, metavar=("L", "R"))
    q.add_argument("--power", type=int, default=50); q.add_argument("--seconds", type=float, default=2.5)
    q.set_defaults(go=cmd_run)
    q = sub.add_parser("fit"); q.add_argument("--power", type=int); q.set_defaults(go=cmd_fit)
    q = sub.add_parser("level"); q.add_argument("label"); q.add_argument("--seconds", type=float, default=6)
    q.add_argument("--mount", nargs=2, type=float, metavar=("ROLL", "PITCH"),
                   help="mount values in the INSTALLED firmware, if not those in src/BoardConfig.h")
    q.set_defaults(go=cmd_level)
    q = sub.add_parser("mount"); q.add_argument("first"); q.add_argument("second"); q.set_defaults(go=cmd_mount)
    args = p.parse_args()
    raise SystemExit(args.go(args))
