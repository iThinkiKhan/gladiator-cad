#pragma once
#include <stdint.h>
#include "drive/StraightTrim.h"

// User decision 2026-10-09: mast is FRONT. CAD +Y is forward; +X is right.
// Relative to the former chassis frame: new L/R = -old R/L. No rewiring.
namespace orientation {
constexpr char NAME[] = "MAST_FRONT";
constexpr float CHASSIS_YAW_REBASE_DEG = 180.0F;
constexpr bool MOTOR_INVERTED = true;

// Measured 2026-11-21 on the v2 masthead (diagnostics/motion-calibration-20261121,
// 50 % power, IMU game-rotation yaw, 2.5 s runs on Jim's floor). The previous
// mirrored calibration held logical RIGHT back by 14 % / 22 % and veered right
// about 25 deg/s; untrimmed (50/49) still veered right 17.5 deg/s forward and
// 23 deg/s in reverse. Logical RIGHT is now the weak track. Left/right at 50 %:
//   forward 40/50 -4.6, 36/50 -2.6, 32/50 -0.3 deg/s  -> hold LEFT back 22 %
//   reverse 40/50 +11.0, 30/50 +4.7, 24/50 +2.0 deg/s -> hold LEFT back 38 %
//     (the trend points just past the tested 35 %; re-check in reverse)
// Ratio-preserving (drive/StraightTrim.h), so the correction survives the 50 %
// power cap and full power.
// 75 % measured 2026-11-23 (v19, after Jim fixed the IMU ground wire), trim bypassed:
//   forward 48/75 +8.2, 63/75 -3.7/-4.5, 58/75 -0.9 deg/s -> 13 % (applies 57/75)
//   reverse 34/75 -2.4/-4.2/-4.8, 40/75 -0.7 deg/s         -> 31 % (applies 40/75)
// 25 % does not move the bot and 100 % is unmeasured: both held at the nearest point.
// Table used until v26: forward {22, 22, 13, 13}, reverse {38, 38, 31, 31}.
//
// 2026-12-20: CLEARED. Jim found the right idler over-tightened and not turning, with the
// track sliding around it, and freed it. Everything above was measured against that drag, so
// it held back a track that is no longer the strong one.
// Remeasured the same day with the idler free (tools/drive_calibrate.py, diagnostics/drive-calibration):
//   50 % forward 50/49 +2.7, 50/45 -0.7 deg/s  -> hold RIGHT back 4 %
//   50 % reverse 50/49 -1.3, 50/46 +1.5 deg/s  -> hold RIGHT back 3 %
// 75 % ran the same split (75/69, 75/71) and drifted right 3.0 / 4.5 deg/s; Jim put that down to
// the surroundings, not the robot, so 75 % keeps the 50 % values. 25 % and 100 % are unmeasured.
constexpr drive::TrimTable FORWARD_TRIM = {{-4, -4, -4, -4}};
constexpr drive::TrimTable REVERSE_TRIM = {{-3, -3, -3, -3}};
inline void straightTrim(int8_t &left, int8_t &right, bool overdrive) {
  drive::applyStraightTrim(left, right, FORWARD_TRIM, REVERSE_TRIM, overdrive);
}

// q_new_chassis = q_old_chassis * Rz(pi). Right multiplication changes the
// body frame, not the world heading reference. Raw sensor quaternion untouched.
inline void rebaseQuaternion(float &w, float &x, float &y, float &z) {
  const float oldW = w, oldX = x, oldY = y, oldZ = z;
  w = -oldZ; x = oldY; y = -oldX; z = oldW;
}
}
