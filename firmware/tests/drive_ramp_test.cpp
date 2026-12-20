// Anti-tip ramp (src/drive/Ramp.h), 2026-11-21. Host: g++ -std=c++17 tests/drive_ramp_test.cpp
#include "../src/drive/Ramp.h"
#include <cassert>
#include <cstdio>
static int intervals(int l, int r, int tl, int tr) {
  int n = 0;
  while (l != tl || r != tr) {
    const int step = drive::rampStep(l, r, tl, tr);
    l = drive::rampToward(l, tl, step); r = drive::rampToward(r, tr, step); ++n; assert(n < 1000);
  }
  return n;
}
int main() {
  assert(intervals(0, 0, 50, 50) == 10);      // forward start: 200 ms
  assert(intervals(50, 50, 0, 0) == 25);      // forward stop: 500 ms (tip risk)
  assert(intervals(0, 0, -50, -50) == 25);    // reverse start: 500 ms (tip risk)
  assert(intervals(-50, -50, 0, 0) == 10);    // reverse stop: 200 ms
  assert(intervals(0, 0, 50, -50) == 10);     // spin start: both tracks keep the normal step together
  assert(intervals(32, 50, -22, -50) == 50);  // forward to reverse: slow step throughout; right 50->0->-50 at 2 % = 1 s
  // A reversal always passes through zero on each track.
  int8_t v = 10; v = drive::rampToward(v, -50, 5); assert(v == 5); v = drive::rampToward(0, -50, 2); assert(v == -2);
  // Release ramp: only forward motion ramps on release; reverse and spins coast at once.
  assert(drive::rampOnRelease(32, 50) && drive::rampOnRelease(0, 50) && drive::rampOnRelease(50, -20));
  assert(!drive::rampOnRelease(-22, -50) && !drive::rampOnRelease(50, -50) && !drive::rampOnRelease(0, 0));
  { int l = 32, r = 50, n = 0; while (l || r) { l = drive::rampToward(l, 0, drive::RAMP_STEP_TIP); r = drive::rampToward(r, 0, drive::RAMP_STEP_TIP); ++n; }
    assert(n == 25); }  // release from 32/50 reaches zero in 500 ms
  { int l = 100, r = 100, n = 0; while (l || r) { l = drive::rampToward(l, 0, drive::RAMP_STEP_TIP); r = drive::rampToward(r, 0, drive::RAMP_STEP_TIP); ++n; }
    assert(n == 50); }  // worst case from full power: 1 s
  std::puts("Ramp passed: forward stop and reverse start take 500 ms, forward start and reverse stop 200 ms, spins unchanged, reversals cross zero; release ramps only forward motion (0.5 s from 50, 1 s from 100).");
}
