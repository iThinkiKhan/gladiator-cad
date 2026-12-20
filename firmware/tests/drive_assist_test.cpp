// Assisted driving (src/drive/Assist.h). Host: g++ -std=c++17 tests/drive_assist_test.cpp
// A simple tracked-robot model: track speeds lag the command, the weak side is configurable,
// and the IMU reports at 50 Hz through a 40 ms delay. It checks signs, stability and limits.
// It cannot prove the gains on carpet; the floor runs do that.
#include "../src/drive/Assist.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>

using namespace drive;
static const TrimTable NONE = {{0, 0, 0, 0}};

struct Robot {
  double gain = 0.8, lag = 0.2, weakRight = 0;  // deg/s per percent of (right-left); seconds; fraction
  double noise = 0, yaw = 100, leftSpeed = 0, rightSpeed = 0, roll = 0, pitch = 0;
  bool imu = true;
  uint32_t ms = 1000;
  Assist assist;
  Tracks out;
  Attitude seen;
  std::deque<Attitude> pipe;
  int peakStep = 0;
  Robot() { assist.reset(0, 0); }
  void tick(Mode mode, int l, int r, uint8_t power, const TrimTable &f = NONE, const TrimTable &b = NONE) {
    Attitude a;
    a.valid = true; a.yawDeg = float(wrapDeg(float(yaw)) + noise * ((std::rand() % 200) - 100) / 100.0);
    a.rollDeg = float(roll); a.pitchDeg = float(pitch); a.stampMs = ms;
    pipe.push_back(a);
    if (pipe.size() > 2) { seen = pipe.front(); pipe.pop_front(); }
    Attitude given = seen;
    given.valid = imu && given.valid;
    const Tracks before = out;
    out = assist.step(mode, l, r, power, out, given, f, b, ms);
    for (int d : {std::abs(out.left - before.left), std::abs(out.right - before.right)}) if (d > peakStep) peakStep = d;
    assert(std::abs(int(out.left)) <= power && std::abs(int(out.right)) <= power);
    // Both inputs of a driver are never swapped without passing zero.
    assert(int(before.left) * int(out.left) >= 0 && int(before.right) * int(out.right) >= 0);
    leftSpeed += (out.left - leftSpeed) * 0.02 / lag;
    rightSpeed += (out.right * (1 - weakRight) - rightSpeed) * 0.02 / lag;
    yaw += gain * (rightSpeed - leftSpeed) * 0.02;
    ms += 20;
  }
  void run(Mode mode, int l, int r, uint8_t power, double seconds, const TrimTable &f = NONE, const TrimTable &b = NONE) {
    for (int i = 0; i < int(seconds * 50 + 0.5); ++i) tick(mode, l, r, power, f, b);
  }
  double turned(double from) const { return yaw - from; }
};

int main() {
  int plants = 0;
  // Heading hold: forward and reverse, either side weak, across slow and lively robots.
  for (double gain : {0.4, 0.8, 1.3}) for (double lag : {0.10, 0.20, 0.35}) for (double weak : {-0.15, 0.0, 0.15})
    for (int sign : {1, -1}) for (int power : {50, 75}) {
      Robot r; r.gain = gain; r.lag = lag; r.weakRight = weak; r.noise = 0.05;
      const double start = r.yaw;
      double worst = 0, late = 0;
      for (int i = 0; i < 300; ++i) {
        r.tick(Mode::Assisted, sign * power, sign * power, power);
        worst = fmax(worst, fabs(r.turned(start)));
        if (i > 200) late = fmax(late, fabs(r.turned(start)));
      }
      if (worst > 12 || late > 2) { printf("gain %.1f lag %.2f weak %.2f sign %d power %d: worst %.1f late %.1f\n", gain, lag, weak, sign, power, worst, late); assert(false); }
      assert(r.assist.status.holding);
      assert(r.out.left * sign > 25 && r.out.right * sign > 25);  // correction never stops the robot
      ++plants;
    }
  { // The same weak side without a heading: it veers, gently and without a fault.
    Robot r; r.weakRight = 0.15; r.imu = false; const double start = r.yaw;
    r.run(Mode::Assisted, 50, 50, 50, 3);
    assert(fabs(r.turned(start)) > 10 && !r.assist.status.holding && r.out.left == 50 && r.out.right == 50);
  }
  { // Turn signs: left faster turns clockwise (yaw falls). Then the new heading is kept.
    Robot r; double start = r.yaw;
    r.run(Mode::Assisted, 50, 20, 50, 1.5);
    assert(r.turned(start) < -15 && r.assist.status.turnControl && r.out.left > r.out.right);
    r.run(Mode::Assisted, 50, 50, 50, 1.5);
    assert(r.assist.status.holding);
    start = r.yaw; r.run(Mode::Assisted, 50, 50, 50, 2);
    assert(fabs(r.turned(start)) < 2);
  }
  // Turn-rate control narrows the spread between sluggish and lively surfaces, and never reverses a turn.
  { double assisted[2], open[2]; int n = 0;
    for (double gain : {0.5, 1.2}) {
      Robot r; r.gain = gain; r.run(Mode::Assisted, -40, 40, 50, 2); double a = r.yaw; r.run(Mode::Assisted, -40, 40, 50, 1);
      assert(r.out.left < 0 && r.out.right > 0);
      assisted[n] = r.yaw - a; open[n++] = gain * 80;
    }
    assert(assisted[0] > open[0] && assisted[1] < open[1] && assisted[1] / assisted[0] < 0.8 * open[1] / open[0]);
  }
  { // Ramps: forward stop and reverse start stay at or under the anti-tip rate (2 % per 20 ms, both tracks).
    Robot r; r.run(Mode::Assisted, 100, 100, 100, 2); assert(r.out.left == 100 && r.out.right == 100);
    int sum = 200;
    for (int i = 0; i < 120; ++i) { r.tick(Mode::Assisted, -100, -100, 100); const int s = r.out.left + r.out.right; assert(sum - s <= 6); sum = s; }
    assert(sum == -200);
    Robot s; int steps = 0; while (s.out.left < 50 && steps < 100) { s.tick(Mode::Assisted, 50, 50, 50); ++steps; }
    assert(steps >= 16 && steps <= 22 && s.peakStep <= 4);  // about 0.36 s to 50 %
  }
  { // IMU lost while holding: correction fades, motion continues, a new heading is taken on return.
    Robot r; r.weakRight = 0.1; r.run(Mode::Assisted, 50, 50, 50, 3); assert(fabs(r.assist.status.correction) > 1);
    r.imu = false; r.peakStep = 0; r.run(Mode::Assisted, 50, 50, 50, 1);
    assert(!r.assist.status.headingOk && fabs(r.assist.status.correction) < 0.01F && r.out.left == 50 && r.out.right == 50);
    r.imu = true; r.yaw += 170;  // restarted IMU: new yaw zero
    r.run(Mode::Assisted, 50, 50, 50, 0.4); const double start = r.yaw; r.run(Mode::Assisted, 50, 50, 50, 3);
    assert(r.assist.status.holding && fabs(r.turned(start)) < 8 && r.peakStep <= OUTPUT_STEP);
  }
  { // An old report is not a heading, even if it still says valid.
    Assist a; a.reset(0, 0); Attitude old; old.valid = true; old.stampMs = 1000; Tracks out;
    for (uint32_t ms = 1000; ms < 1600; ms += 20) out = a.step(Mode::Assisted, 50, 50, 50, out, old, NONE, NONE, ms);
    assert(!a.status.headingOk && !a.status.holding && a.status.tiltDeg == 0);
  }
  { // Blocked against a wall or lifted and turned: it gives up instead of winding up.
    Robot r; r.gain = 0; r.run(Mode::Assisted, 50, 50, 50, 1);
    for (int i = 0; i < 50; ++i) { r.yaw += 1; r.tick(Mode::Assisted, 50, 50, 50); assert(fabs(r.assist.status.correction) <= HOLD_LIMIT); }
    r.run(Mode::Assisted, 50, 50, 50, 1); assert(fabs(r.assist.status.headingErrorDeg) < 2);
  }
  { // Precision: capped at 40 whatever the power, small commands still turn the tracks, fine steps.
    Robot r; r.run(Mode::Precision, 100, 100, 100, 2); assert(r.out.left <= 40 && r.out.left >= 38);
    Robot s; s.run(Mode::Precision, 5, 5, 50, 2); assert(s.out.left > 20 && s.out.left < 28);
    Robot z; z.run(Mode::Precision, 0, 0, 50, 1); assert(z.out.left == 0 && z.out.right == 0);
    int last = 0; for (int c = 5; c <= 50; c += 5) { Robot q; q.run(Mode::Precision, c, c, 50, 2); assert(q.out.left >= last); last = q.out.left; }
    Robot t; t.run(Mode::Precision, 25, 25, 25, 2); assert(t.out.left == 25);  // a lower power setting still wins
  }
  { // Tilt: free to 12 degrees, then less power, with a floor that can still climb.
    Robot r; r.pitch = 10; r.run(Mode::Assisted, 100, 100, 100, 3); assert(r.out.left == 100 && !r.assist.status.tiltLimited);
    r.pitch = 30; r.run(Mode::Assisted, 100, 100, 100, 3); assert(r.out.left == 50 && r.assist.status.tiltLimited);
    Robot s; s.roll = -30; s.run(Mode::Assisted, 50, 50, 50, 3); assert(s.out.left == 45);
    r.pitch = 0; r.run(Mode::Assisted, 100, 100, 100, 3); assert(r.out.left == 100);
  }
  { // Trim still applies underneath, so a lost IMU leaves the calibrated behaviour.
    const TrimTable f = {{10, 10, 10, 10}}, b = {{-10, -10, -10, -10}};
    Robot r; r.imu = false; r.run(Mode::Assisted, 50, 50, 50, 2, f, b); assert(r.out.left == 41 && r.out.right == 50);
    Robot s; s.imu = false; s.run(Mode::Assisted, -50, -50, 50, 2, f, b); assert(s.out.left == -50 && s.out.right == -41);
  }
  { // Entering from a moving state does not jump.
    Robot r; r.out.left = 60; r.out.right = 60; r.assist.reset(60, 60); r.tick(Mode::Assisted, 60, 60, 75); assert(abs(r.out.left - 60) <= 1);
    // A lowered ceiling applies at once.
    r.tick(Mode::Assisted, 25, 25, 25); assert(r.out.left <= 25 && r.out.right <= 25);
  }
  printf("Assist passed: heading hold on %d simulated robots, turn signs and rate, ramps, IMU loss and restart, blocked robot, precision, tilt, trim.\n", plants);
}
