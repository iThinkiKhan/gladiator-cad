#pragma once
#include <math.h>
#include <stdint.h>
#include "../DrivePower.h"
#include "Ramp.h"
#include "StraightTrim.h"

// Assisted driving (2026-12-20). The operator still holds the deadman and chooses every
// direction; this only shapes the two track commands. It runs after main.cpp has passed the
// source, arm, deadman and battery checks, and it never runs on release: letting go, the
// watchdog, disarm and lockout all keep their existing paths. Manual mode does not use it.
//
// Units: track percent, degrees, seconds. Yaw is the BNO085 game rotation vector,
// + = counter-clockwise from above. "Steer" is half of left minus right, so + turns clockwise.
namespace drive {
enum class Mode : uint8_t { Manual = 0, Assisted = 1, Precision = 2 };
constexpr uint8_t MODE_COUNT = 3;

struct Tuning {
  float powerCeiling;       // highest track percent in this mode
  float startPercent;       // added to a moving track so small commands overcome friction
  float towardForward;      // combined speed change, percent per second
  float towardReverse;      // same toward reverse: never above the anti-tip rate (100)
  float steerSlew;          // steer change, percent per second
  float steerFade;          // fraction of steering removed at 100 % speed
  float minimumHoldSpeed;   // heading hold needs at least this much combined speed
};
constexpr Tuning ASSISTED = {100, 0, 140, 100, 300, 0.40F, 10};
// 25 % did not move the robot in November, with the right idler still binding. Re-measure.
constexpr Tuning PRECISION = {40, 20, 80, 80, 150, 0, 4};

constexpr float HOLD_P = 1.2F;          // steer percent per degree of heading error
constexpr float HOLD_I = 0.8F;          // per degree-second
constexpr float HOLD_D = 0.12F;         // per degree/second of yaw rate
constexpr float HOLD_LIMIT = 20;        // most steer that heading hold may add
constexpr float HOLD_GIVE_UP_DEG = 35;  // blocked or picked up: take the new heading instead
constexpr float TURN_RATE_PER_STEER = 1.6F;  // degrees/second per steer percent (November data)
constexpr float TURN_P = 0.10F, TURN_I = 0.30F;
constexpr float TURN_SHARE = 0.40F;     // a turn may be corrected by at most this fraction
constexpr float CORRECTION_SLEW = 200;  // percent per second
constexpr float STEER_DEADBAND = 2;     // requested steer below this means "straight"
constexpr float TILT_FREE_DEG = 12, TILT_FULL_DEG = 25, TILT_SHARE = 0.5F, TILT_FLOOR = 45;
constexpr uint32_t HEADING_EXPIRY_MS = 200;
constexpr int OUTPUT_STEP = 8;          // last step limit, and the zero crossing for the drivers

struct Attitude {
  bool valid = false;
  float yawDeg = 0, rollDeg = 0, pitchDeg = 0;
  uint32_t stampMs = 0;  // when the IMU report arrived
};
struct Tracks { int8_t left = 0, right = 0; };
struct AssistStatus {
  bool headingOk = false, holding = false, turnControl = false, tiltLimited = false;
  uint8_t limit = 0;
  float tiltDeg = 0, headingErrorDeg = 0, yawRate = 0, correction = 0;
};

inline float clampf(float v, float limit) { return v > limit ? limit : v < -limit ? -limit : v; }
inline float wrapDeg(float v) { while (v > 180) v -= 360; while (v < -180) v += 360; return v; }
inline float slew(float now, float want, float step) { return now + clampf(want - now, step); }

class Assist {
public:
  AssistStatus status;

  // Call when motion starts, or when any other path has driven the tracks.
  void reset(int8_t left, int8_t right) {
    speed_ = (left + right) * 0.5F;
    steer_ = (left - right) * 0.5F;
    correction_ = integral_ = 0;
    holding_ = turning_ = false;
    count_ = 0;
    tiltKnown_ = false;
    lastMs_ = 0;
    status = AssistStatus();
  }

  Tracks step(Mode mode, int requestLeft, int requestRight, uint8_t power, Tracks current,
              const Attitude &attitude, const TrimTable &forward, const TrimTable &reverse, uint32_t now) {
    const Tuning &t = mode == Mode::Precision ? PRECISION : ASSISTED;
    float dt = lastMs_ ? (now - lastMs_) * 0.001F : 0.02F;
    if (dt > 0.06F) dt = 0.06F;  // a stalled loop must not become one large step
    lastMs_ = now;
    observe(attitude, now, dt);

    const float operatorPower = power > 100 ? 100 : power;
    const float limit = speedLimit(operatorPower < t.powerCeiling ? operatorPower : t.powerCeiling);
    status.limit = static_cast<uint8_t>(lroundf(limit));
    // Scale instead of clipping, so the whole stick stays useful under a lower limit.
    const float scale = operatorPower > 0 ? limit / operatorPower : 0;
    const float wantSpeed = (requestLeft + requestRight) * 0.5F * scale;
    float wantSteer = (requestLeft - requestRight) * 0.5F * scale;
    const bool straight = fabsf(wantSteer) < STEER_DEADBAND;
    if (straight) wantSteer = 0;
    wantSteer *= 1 - t.steerFade * fabsf(speed_) * 0.01F;

    speed_ = slew(speed_, wantSpeed, (wantSpeed > speed_ ? t.towardForward : t.towardReverse) * dt);
    steer_ = slew(steer_, wantSteer, t.steerSlew * dt);
    correction_ = slew(correction_, correct(straight && fabsf(steer_) < STEER_DEADBAND, t, dt), CORRECTION_SLEW * dt);
    status.correction = correction_;

    int8_t l = static_cast<int8_t>(lroundf(clampf(speed_, 100))), r = l;
    applyStraightTrim(l, r, forward, reverse, false);
    float left = l + steer_ + correction_, right = r - steer_ - correction_;
    if (t.startPercent > 0) { left = lift(left, t.startPercent, limit); right = lift(right, t.startPercent, limit); }
    return finish(left, right, limit, current);
  }

private:
  static constexpr int WINDOW = 5;  // yaw rate over about 80 ms of 50 Hz reports
  float speed_ = 0, steer_ = 0, correction_ = 0, integral_ = 0, target_ = 0;
  float yaw_[WINDOW] = {}, tilt_ = 0;
  uint32_t at_[WINDOW] = {}, lastMs_ = 0;
  int count_ = 0;
  bool holding_ = false, turning_ = false, tiltKnown_ = false;

  static float lift(float v, float start, float limit) {
    if (fabsf(v) < 1 || limit <= start) return v;
    const float raised = start + fabsf(v) * (limit - start) / limit;
    return v < 0 ? -raised : raised;
  }

  static Tracks finish(float left, float right, float limit, Tracks current) {
    // Scale both tracks together so the limit keeps the steering ratio.
    const float peak = fmaxf(fabsf(left), fabsf(right));
    if (peak > limit && peak > 0) { left *= limit / peak; right *= limit / peak; }
    Tracks out;
    out.left = rampToward(current.left, static_cast<int8_t>(lroundf(left)), OUTPUT_STEP);
    out.right = rampToward(current.right, static_cast<int8_t>(lroundf(right)), OUTPUT_STEP);
    // A ceiling that just dropped applies now, not after the output step.
    drivepower::cap(out.left, out.right, static_cast<uint8_t>(lroundf(limit)), false);
    return out;
  }

  void observe(const Attitude &a, uint32_t now, float dt) {
    const bool fresh = a.valid && isfinite(a.yawDeg) && uint32_t(now - a.stampMs) <= HEADING_EXPIRY_MS;
    if (!fresh) count_ = 0;
    else if (!count_ || a.stampMs != at_[count_ - 1]) {
      // An IMU restart moves yaw to a new zero. Real motion cannot jump this far between reports.
      if (count_ && fabsf(wrapDeg(a.yawDeg - yaw_[count_ - 1])) > 30) { count_ = 0; holding_ = false; }
      if (count_ == WINDOW) {
        for (int i = 1; i < WINDOW; ++i) { yaw_[i - 1] = yaw_[i]; at_[i - 1] = at_[i]; }
        --count_;
      }
      yaw_[count_] = a.yawDeg;
      at_[count_++] = a.stampMs;
    }
    status.headingOk = count_ >= 3;
    status.yawRate = status.headingOk
        ? wrapDeg(yaw_[count_ - 1] - yaw_[0]) * 1000.0F / float(at_[count_ - 1] - at_[0]) : 0;
    if (!fresh) { tiltKnown_ = false; tilt_ = 0; }
    else {
      constexpr float rad = 0.01745329252F;
      const float tilt = acosf(clampf(cosf(a.rollDeg * rad) * cosf(a.pitchDeg * rad), 1)) / rad;
      tilt_ = tiltKnown_ ? tilt_ + (tilt - tilt_) * fminf(1, dt / 0.4F) : tilt;
      tiltKnown_ = true;
    }
    status.tiltDeg = tilt_;
  }

  float speedLimit(float ceiling) {
    float over = (tilt_ - TILT_FREE_DEG) / (TILT_FULL_DEG - TILT_FREE_DEG);
    over = over < 0 ? 0 : over > 1 ? 1 : over;
    // The floor keeps enough power to climb back off a slope.
    const float floor = ceiling < TILT_FLOOR ? ceiling : TILT_FLOOR;
    const float limit = fmaxf(floor, ceiling * (1 - TILT_SHARE * over));
    status.tiltLimited = limit < ceiling - 0.5F;
    return limit;
  }

  // Steer to add, + = clockwise. Returns 0 (and forgets its history) without a fresh heading.
  float correct(bool straight, const Tuning &t, float dt) {
    status.holding = status.turnControl = false;
    status.headingErrorDeg = 0;
    if (!status.headingOk) { holding_ = turning_ = false; integral_ = 0; return 0; }
    const float yaw = yaw_[count_ - 1], rate = status.yawRate;
    if (straight) {
      turning_ = false;
      if (fabsf(speed_) < t.minimumHoldSpeed) { holding_ = false; integral_ = 0; return 0; }
      if (!holding_) {
        // After a turn, let the rotation die down before choosing the heading to keep.
        if (fabsf(rate) > 8) return clampf(HOLD_D * rate, HOLD_LIMIT);
        holding_ = true;
        target_ = yaw;
        integral_ = 0;
      }
      const float error = wrapDeg(yaw - target_);  // + = drifted counter-clockwise
      if (fabsf(error) > HOLD_GIVE_UP_DEG) { holding_ = false; integral_ = 0; return 0; }
      const float room = fminf(HOLD_LIMIT, 5 + 0.5F * fabsf(speed_));
      const float raw = HOLD_P * error + HOLD_D * rate + integral_;
      // Integrate only while the output is not already pinned in that direction.
      if (fabsf(raw) < room || raw * error < 0) integral_ = clampf(integral_ + HOLD_I * error * dt, room);
      status.holding = true;
      status.headingErrorDeg = error;
      return clampf(HOLD_P * error + HOLD_D * rate + integral_, room);
    }
    holding_ = false;
    if (fabsf(steer_) < STEER_DEADBAND) { turning_ = false; integral_ = 0; return 0; }
    if (!turning_) { turning_ = true; integral_ = 0; }
    const float excess = steer_ * TURN_RATE_PER_STEER + rate;  // + = turning clockwise too slowly
    const float room = TURN_SHARE * fabsf(steer_);
    integral_ = clampf(integral_ + TURN_I * excess * dt, room);
    status.turnControl = true;
    return clampf(TURN_P * excess + integral_, room);
  }
};
}  // namespace drive
