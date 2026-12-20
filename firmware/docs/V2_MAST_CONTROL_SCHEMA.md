# V2 mast control schema

The live S3 now uses the initial **angular profile from C6 revision 14**, bounded to 9° left / 7° right and 1.5° down / 2° up. The table below documents the revision 13 pulse profile retained as the commissioning baseline.

| Rev 14 axis | Low µs | Neutral µs | High µs | Shaft limits | Head limits |
| --- | --- | --- | --- | --- | --- |
| Pan (GPIO10, reversed, 1.5 ratio) | 650 | 850 | 1050 | −6.3° / +5.1° | −9° left / +7° right |
| Tilt (GPIO13) | 1300 | 1500 | 1550 | −1.8° / +2.4° | −1.5° down / +2° up |

Applied 2026-11-19 21:49 UTC; re-read from C6 and S3 on 2026-11-20 after a C6 reboot (still revision 14, calibrated, outputs off). Speed 2°/s, 50 Hz. Physical camera aiming is still to be verified. Full values: `angularProfileRevision14` in `v2-mast-control.json`.

Jim selected these installed-mast pulse points on November 19, 2026. C6 setup revision 13 and the S3 saved-position profile were verified with both servo outputs off. The matching machine-readable record is `v2-mast-control.json`. The November 9 readback preserves the previous points.

| Axis | GPIO | Lower pulse | Neutral | Higher pulse |
| --- | --- | --- | --- | --- |
| Pan | 10 | 500 µs right | 850 µs camera forward | 1500 µs left |
| Tilt | 13 | 950 µs down | 1500 µs camera level | 2000 µs up |

PWM is 50 Hz. Use the camera as the direction reference. The screen faces the opposite direction. Jim reported much better belt engagement with the new rotor and no visible harness tension during his manual checks. The camera lifts only slightly above level, so measure the usable upward angle and verify that the mechanism moves freely under load before using it as an angular limit.

The S3 enforces a bounded pulse range on each axis. Pan has no mechanical stop. Continuous rotation and modulo wrapping stay disabled. Check the physical cable position before deliberate arming after a reset or manual repositioning. These servos have no verified head-position feedback or absolute cable-turn reference.

Degree-based aiming needs a repeatable camera-forward and level datum, signed shaft angles and corresponding head angles at measured pulse points, and usable limits inside verified mechanical and harness clearances. Verify the installed pulley ratio used by the firmware. The chassis IMU measures the chassis. Pulse positions are available for manual aiming, and manual degree targets require an applied angular profile. Mast scanning and sequenced mast motion are paused until there is masthead position feedback.

Jim operates the physical tests. Assistant-issued motor or servo movement requires his explicit permission. Opening a page, saving positions or restarting leaves outputs off. The S3 remains the authority for motion and output safety.

## Manual aim without movement on arm

Jim wants to aim manually from wherever the camera was left, without a center move or a new calibration on power-up. On the fitted three-wire servos, the S3 can read its commanded pulse and GPIO state. It cannot read the physical pan or tilt position with the outputs off.

- Fit a positive travel limit on the pan rotor against the fixed pedestal. Set the stops from the measured clearance of the assembled harness and head, with slack at both stops. Place the software limits inside the mechanical stops. This also limits cable twist while the robot is off.
- Choose feedback-capable actuators or measure the actuator position before enabling drive. If the pan belt remains, verify that it preserves indexing, or also measure the rotor at the output. A servo-side reading cannot reveal a belt tooth jump. Inspect the tilt linkage and verify the actual 1500 µs output with the actuator disconnected before another powered tilt arm.
- At startup, read the current pose and keep the actuators idle until deliberate arming. Use the measured pose as the first hold target. Accept direction and speed from the stick, hold on release, and preserve the robot-side lease and limits. Set the travel limits during commissioning and retain them across power cycles.
- Acceptance uses the assembled shell and harness. Power cycle at several physical poses within the operating range. Arming should leave the view where it is. Each controller should move smoothly, hold on release, stop at the software limits and require explicit arming after loss of control.

The rate-jog command installed on S3 v22 and C6 2.4.29 is operation `9`, with signed pan and tilt percentages from -100 to 100. The gateway advertises `leasedRateJog` when it sees support and a valid angular profile on the S3. The S3 integrates the commanded rate within the existing bounds. A zero input or 325 ms without a new stick command holds the last setpoint. The 750 ms operator lease still detaches the outputs on session loss. This prototype path uses the existing arm behavior. The position feedback and mechanical travel limit are the hardware work needed for arming in place.

S3 v23 applies a finer speed response near stick center and ramps the requested rate over 180 ms from zero to full speed. Reversals pass through zero. Releasing either axis holds its exact last setpoint immediately, even when the other axis keeps moving. The saved speed cap, travel bounds, and timeouts still apply. Check settled neutral before the first test, then compare small nudges, normal pans, direction reversals, and independent axis release against a fixed visual target.


## Arm in place (S3 v25, 2026-12-07)

`ENABLE` or `ENABLE_POSITIONS` with `pan` = 1 starts both outputs at the last commanded pulses instead of neutral. The S3 saves that pose once it has rested for a second or the outputs stop, and refuses the request when none is saved. These servos report no position, so a head moved while disarmed returns to the saved pose on arm. `ENABLE` with `pan` = 0 still arms at neutral. Installed 2026-12-07; not yet checked on the mast.

## Current profile (2026-12-07, supersedes revision 14 limits)

Jim set no pan limit and a 7° tilt limit. Manual pan covers 500–2575 µs at 350 µs/s with camera-forward at 850 µs. Tilt is −7° / +7° at 950 / 1500 / 1675 µs and 4°/s. Tilt degrees are nominal and unmeasured. The C6 record (revision 15) holds the tilt values only; saving a calibration from the field page drops the manual pan range.