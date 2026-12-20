#pragma once
#include <stdint.h>

// Soft-start ramp for both tracks (one step per RAMP_INTERVAL_MS in main.cpp).
// Jim, 2026-11-21: with the v2 masthead the robot can still tip on fast forward
// stops and fast reverse starts. Both swing the combined speed toward reverse
// (the masthead's inertia pitches the robot forward, over the mast end), so those changes use the slower step for
// both tracks together; spins and the other direction keep the normal step.
// Releasing the deadman is unaffected: main.cpp coasts immediately.
namespace drive {
constexpr int RAMP_STEP = 5;       // percent per interval: 0 -> 50 in 200 ms
constexpr int RAMP_STEP_TIP = 2;   // percent per interval: 0 -> 50 in 500 ms

// Jim, 2026-11-21: "ramp release". Letting go (deadman off or a zero command)
// while the robot moves forward ramps to zero at RAMP_STEP_TIP instead of
// freewheeling, so a forward stop cannot pitch it over the mast end. Reverse,
// spins and every safety stop (disarm, link timeout, battery, OTA) still coast
// at once; main.cpp's coastAll() cancels a ramp in progress.
inline bool rampOnRelease(int currentLeft, int currentRight) { return currentLeft + currentRight > 0; }

inline int rampStep(int currentLeft, int currentRight, int targetLeft, int targetRight) {
  return (targetLeft + targetRight) < (currentLeft + currentRight) ? RAMP_STEP_TIP : RAMP_STEP;
}

// A direction reversal always crosses zero before energizing the other PWM
// input, which avoids commanding both halves of a BTS7960 during transition.
inline int8_t rampToward(int8_t current, int8_t target, int step) {
  if (current == target) return current;
  if ((current > 0 && target < 0) || (current < 0 && target > 0)) target = 0;
  if (current < target) return static_cast<int8_t>(current + step < target ? current + step : target);
  return static_cast<int8_t>(current - step > target ? current - step : target);
}
}  // namespace drive
