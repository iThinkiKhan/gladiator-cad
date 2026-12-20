#include "../src/Orientation.h"
#include "../src/BoardConfig.h"
#include "../src/DrivePower.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>

static_assert(board::LEFT_R_EN == 2 && board::LEFT_L_EN == 2 &&
              board::LEFT_RPWM == 42 && board::LEFT_LPWM == 41 && !board::LEFT_SEPARATE_ENABLES, "new left wiring");
static_assert(board::RIGHT_R_EN == 16 && board::RIGHT_L_EN == 11 &&
              board::RIGHT_RPWM == 17 && board::RIGHT_LPWM == 12 && board::RIGHT_SEPARATE_ENABLES, "new right wiring");
static_assert(orientation::MOTOR_INVERTED, "both physical track polarities reverse");

float angleError(float a, float b) { return std::remainder(a - b, 360.0F); }
int main() {
  int commandChecks = 0, quaternionChecks = 0;
  // Turns, zero and Overdrive are untouched; straight commands follow the measured table,
  // whichever track it holds back. An empty table leaves every command alone.
  for (bool overdrive : {false, true}) for (int l = -100; l <= 100; ++l) for (int r = -100; r <= 100; ++r) {
    int8_t newL = l, newR = r;
    orientation::straightTrim(newL, newR, overdrive);
    if (overdrive || l != r || l == 0) assert(newL == l && newR == r);
    else {
      assert((newL > 0) == (l > 0) && (newR > 0) == (l > 0));        // direction kept
      assert(std::abs(int(newL)) <= 100 && std::abs(int(newR)) <= 100);
      assert(std::max(std::abs(int(newL)), std::abs(int(newR))) >= std::abs(l)); // strong side never loses power
    }
    ++commandChecks;
  }
  auto capped = [](int command, int power, int &outL, int &outR) {
    int8_t a = command, b = command; orientation::straightTrim(a, b, false); drivepower::cap(a, b, power, false); outL = a; outR = b;
  };
  // At each measured power the applied ratio is the table's: (100-a)/(100+a) for trim a.
  const int powers[] = {25, 50, 75, 100};
  for (int sign : {1, -1}) for (int i = 0; i < 4; ++i) {
    int L, R;
    const int p = powers[i];
    capped(sign * p, p, L, R);
    const auto &table = sign > 0 ? orientation::FORWARD_TRIM : orientation::REVERSE_TRIM;
    const double a = table.percent[i], left = a > 0 ? (100 - a) / (100 + a) : 1, right = a < 0 ? (100 + a) / (100 - a) : 1;
    assert(std::abs(L - sign * p * left) <= 1.5 && std::abs(R - sign * p * right) <= 1.5);
  }
  constexpr float rad = 0.01745329251994F, deg = 57.295779513F;
  for (int roll = -80; roll <= 80; roll += 20) for (int pitch = -80; pitch <= 80; pitch += 20)
    for (int yaw = -180; yaw <= 180; yaw += 15) {
      const float cr = std::cos(roll*rad/2), sr = std::sin(roll*rad/2);
      const float cp = std::cos(pitch*rad/2), sp = std::sin(pitch*rad/2);
      const float cy = std::cos(yaw*rad/2), sy = std::sin(yaw*rad/2);
      float w = cr*cp*cy + sr*sp*sy, x = sr*cp*cy - cr*sp*sy;
      float y = cr*sp*cy + sr*cp*sy, z = cr*cp*sy - sr*sp*cy;
      orientation::rebaseQuaternion(w, x, y, z);
      float nr = std::atan2(2*(w*x+y*z), 1-2*(x*x+y*y))*deg;
      float np = std::asin(std::max(-1.0F,std::min(1.0F,2*(w*y-z*x))))*deg;
      float ny = std::atan2(2*(w*z+x*y), 1-2*(y*y+z*z))*deg;
      assert(std::abs(angleError(nr, -roll)) < 0.001F);
      assert(std::abs(np + pitch) < 0.001F);
      assert(std::abs(angleError(ny, yaw+180)) < 0.001F);
      ++quaternionChecks;
    }
  std::cout << commandChecks << " track/trim cases; " << quaternionChecks << " IMU frame cases passed\n";
}
