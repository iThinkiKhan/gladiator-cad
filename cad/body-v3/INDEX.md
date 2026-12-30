# cad/body-v3 index

V3 body work. Folder names are `<what>-<date>`. Each folder has its own README where one exists.

## Current design (build on this)

| Folder | What | Status |
|---|---|---|
| [A24 finger fit](experimental-a24-finger-fit-20261230/README.md) | Full Experimental body with every body print file in its `stl/`. Looser spine tabs on both sponsons, plus two fit strips. | **Current Experimental master** (Jim, 2026-12-30). |
| [A23 middle joint](experimental-a23-middle-joint-20261228/README.md) | Looser middle spine tab on both sponsons. | Built on by A24. Do not print 02 or 03 from here. |
| [A22 lid supports](experimental-a22-lid-supports-20261227/README.md) | A21 with the lid screw mounts of both sponsons grown out of the wall. | Built on by A23. Do not print 02 or 03 from here. |
| [A21 BNO stand](experimental-a21-bno-stand-20261227/README.md) | BNO stand lifts out on its own, build scripts. | Built on by A22. Do not print 02 or 03 from here. |
| [A20 lift-out left](experimental-a20-lift-out-left-20261226/README.md) | Left sponson electronics on lift-out parts (31, 32), build scripts. | Built on by A21. Do not print 02, 31 or 32 from here. |
| [A19 sensor pods](experimental-a19-sensor-pods-20261224/README.md) | Sensor pods for the real VL53L0X board. | Built on by A20. Do not print 02 from here. |
| [A18 spine feet](experimental-a18-spine-feet-20261223/README.md) | Looser spine feet, build scripts. | Built on by A19. Do not print 22 from here. |
| [A17 full rail](experimental-a17-full-rail-20261223/README.md) | Full I2C rail in the left sponson, build scripts. | Built on by A18. Do not print 00 or 01 from here. |
| [A16 rear wire cutout](experimental-a16-rear-wire-cutout-20261223/README.md) | Rear panel cutout, wire-room check scripts. | Built on by A17. Do not print 02 from here. |
| [A15 bus in sponson](experimental-a15-bus-in-sponson-20261222/README.md) | I2C rail and BNO in the left sponson, build scripts. | Built on by A16. Do not print from here. |
| [A14 one deck](experimental-a14-one-deck-20261221/README.md) | What A15 is built on: style rules, Pi bay, fit tests, scripts. | Previous master. Do not print 02 or 17 from here. |

## Possibly still used (inputs to the power system, not yet judged)

| Folder | What |
|---|---|
| `r9-secured-power-cassette-20261209/` | Secured power cassette: carrier, BMS and buck tray, cover. **Used by A24.** |
| `rear-rail-switch-20261210/` | Rear rail-foot switch fit study. |

## `archive/` (superseded, kept for history)

Earlier concepts and revisions: concept r1 to r8, deck-fit coupons, the r5/r6 body (previous master, replaced by A1), tank sponsons, third-deck study, the sponson service and hardware studies, concept A rev2 and the ground-up A/B/C concepts. Do not build on them. Reuse a part only after checking it against A20 and `measurements/`.

Source paths inside archived scripts were rewritten to `body-v3/archive/...` after the move. The scripts were not re-run.

`archive/experimental-a1-a13-20261221/` holds A1 to A13, the VL53L0X sensor work and the A4 to A6 review packages, moved there on 2026-12-21 (Jim: "we dont need to clutter up the space with tons of old designs"). Files were moved unchanged except relative links in some READMEs. Older notes in `docs/ai/agents/codex-*.md` still give the old `body-v3/experimental-a...` paths: look in `archive/experimental-a1-a13-20261221/` instead. Paths inside those scripts were not changed or re-run.
