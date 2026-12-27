# Gladiator: competition robotics review (A21)

2026-12-27 — Proposed research direction and offline diagnostic prototype, not a CAD or firmware release.

## Current evidence

- `cad/body-v3/INDEX.md` identifies Experimental A21 as current; A21's README documents the independent BNO stand and S3 tray. The owner reports body printing has begun; physical fit remains to be verified.
- A14's README and `docs/ai/DECISIONS.md` select the Orange Pi Zero 2W as the C6 replacement and new compute module. The older firmware documentation still describes the C6 implementation: equivalent Pi runtime features cannot be assumed installed or hardware-tested.
- `firmware/docs/GLADIATOR_LINK.md` documents versioned communication and S3 authority. `firmware/docs/SENSOR_CORE.md` documents the independent sensor task, raw/derived data, health and timestamps. The existing bench recorder writes JSONL snapshots.
- V1 is frozen; carry forward the power system unchanged. Do not touch the active A21 model or print files during this review.

## Research and selection

| Framework | Useful idea | Proposed Gladiator application |
|---|---|---|
| FIRST/WPILib | Subsystems, ownership, isolated logging | Study and document the existing architecture; adopt offline diagnostic practices first |
| AdvantageScope | Logs, health plots and post-test analysis | Use a small adapter from existing bench captures |
| ROS 2 | Typed publish/subscribe and recorded topic logs | Evaluate read-only sensor/health interoperability on a development machine before deciding whether a Pi deployment is worthwhile |
| Gazebo | Virtual sensors and physics | Independent virtual environment for navigation, terrain sensing and arm experiments |
| RoboMaster/Mech Warfare | Arena-based scoring and game state | Standalone virtual scoreboard and non-projectile game events, independent of physical controls |

Avoid wholesale WPILib or ROS 2 migration until there is a measured requirement. Retain the existing low-level controller and V2 link. The existing hardware integration is not a tested competitor robot, and the source reports host tests separately from physical acceptance.

## Proposed non-weapon accessory program (review only)

- Sensor module: removable environmental sensing or rotating LiDAR experiment; evaluate independent sensor data and equipment health.
- Inspection module: secondary camera/illumination; separate observations from any motion or game control.
- Manipulator: bench and virtual arm experiments to evaluate reach, repeatability and service access.
- Game: display-only health, scores and fictional effects from simulated or commercial non-projectile game events; independent of drive/actuator authority.

Do not select or change attachment geometry, loads, connectors, power distribution, or electrical pin assignments while A21 is printing. Physical fit, mass budget, service access and safe power isolation are future requirements for each approved non-weapon module. No mounting, aiming, triggering or firing integration for projectile launchers is included. Game scoring has no hardware command or motion output.

## First integration: offline health and power analysis

`firmware/tools/export_health_advantagescope.py` converts existing Sensor Core v1 JSONL capture files to AdvantageScope CSV List format. It reads the firmware's `uptimeUs`, preserves relative microsecond timestamps and exports power and health metadata only. It neither connects to a robot nor writes back to a capture. It rejects non-increasing time (e.g. a reboot) and requires a new output filename.

From the firmware folder:

```sh
python tools/export_health_advantagescope.py diagnostics/sensor-bench.jsonl diagnostics/sensor-health.csv
python -m unittest discover -s tests -p test_export_health_advantagescope.py -v
```

Open the CSV in AdvantageScope and inspect:
- /Power/busVolts, currentAmps, watts and freshReading.
- /Health/*/health, rateHz, ageMs and errorCount.
- /Health/I2C/started and /Health/sensorWorkerMaxUs.

A number shown by a plot may be held from an earlier record; use freshReading and age/health to identify unavailable data. The converter suppresses stale, invalid or missing live power values rather than substituting zeros. The 250 ms exclusive age cutoff matches the existing bench script's power freshness check; it is an analysis criterion, not a new robot cutoff. The input is snapshot data, not lossless full-rate sensor recording. Use the original JSONL as the source of truth.

Validation: six synthetic unit tests passed using Python 3.12. The converter's CLI is separate from live recording. No A21 hardware, Pi service, AdvantageScope GUI import or physical sensor tests have been verified.

## Suggested work order

1. Complete A21 assembly and retain known-good V1 as a reference.
2. Capture and inspect power/health baseline with the existing bench tools, with the robot disarmed; compare notes with the already accepted V1 power system.
3. Assess Pi resource usage with the existing video workload; review sensor data availability before any new framework dependency.
4. Inspect sensor-only interoperability and isolated simulation with recorded data. Use standalone display-only games for testing game states.
5. Review requirements of individual non-weapon accessory modules and physical serviceability after A21 is assembled; do not alter the current print files or master.

## Sources

- [WPILib command-based programming](https://docs.wpilib.org/en/stable/docs/software/commandbased/commands-v2/what-is-command-based.html)
- [WPILib telemetry logs](https://docs.wpilib.org/en/stable/docs/software/telemetry/datalog.html)
- [AdvantageScope](https://github.com/Mechanical-Advantage/AdvantageScope)
- [AdvantageScope CSV format](https://docs.advantagescope.org/getting-started/manage-files/)
- [ROS 2 topics (documentation mirror)](https://ros2docs.robook.org/rolling/Concepts/Basic/About-Topics.html)
- [Gazebo ROS 2 interoperability](https://gazebosim.org/docs/latest/ros2_interop/)
- [RoboMaster University League overview](https://www.robomaster.com/en-US/robo/college-league)
- [Cal Poly robotics competition overview](https://www.calpolyrobotics.org/projects/archived-projects)
