# Gladiator A15: I2C rail and BNO in the left sponson (2026-12-22, Claude)

**Replaced as Experimental master by [A16](../experimental-a16-rear-wire-cutout-20261223/README.md) later on 2026-12-23.** Was the master that day (Jim: "Promote A15"). The A14 master it replaced is in `previous_master_backup/`. No A15 part is printed or copied to Incoming.
Everything not listed here is unchanged from [A14](../experimental-a14-one-deck-20261221/README.md): style rules, Pi bay, fit test results.
Open `Gladiator_A15_Bus_In_Sponson.FCStd`. Pictures in `pictures/`.

Jim: "Im considering replacing the i2c hub with a breadboard power rail that is 9.5mm wide, 82.5mm long, and 9.25 thick. I could then find a new place to position the BNO, or just make a carrier for it on the rear panel"
Jim: "everybody is sharing a ground thanks to my star config. Power is also distributed. I should just need the data lines, like the I do with the current bus"

## What changed from A14
- **Rail:** cut to about 41 mm, one line SDA, one line SCL, no power or ground. On the left sponson floor just ahead of the S3.
  Two M2 with 6 mm washers hold its long edges; the front end is open, so the cut length may vary.
- **BNO:** flat, chip up, header to the robot left, on a raised block on the inner side of the rail. Its plugs hang under the overhanging edge, facing the rail.
  Jim, on which way the header faces on the robot now: "robots left, towards the center of the bot" Two M2 with 6 mm washers.
- **Rear panel:** breadboard and its posts are gone. Switch, antenna, screws and outside shape are the same as A14.
- **Not slimmer:** at 5 mm less depth the antenna is 1 mm from the center lid, which has to slide back 4 mm to come out, and the switch keeper runs into the spine.

## Print files
`stl/` holds the two parts A15 changed. **17 is out of date: print from the [A16](../experimental-a16-rear-wire-cutout-20261223/README.md) `stl/`, which has the full set.**

Hardware: 4x M2x5, 4x M2 heat-set inserts (2.8 bore), 4x 6 mm M2 washers. The two from the old breadboard mount can be reused.

## Checked in CAD
No overlaps with any part (8,232 pairs). Plug room is clear: 18 mm from rail plugs to the lid, 14.4 mm from BNO to lid. Rail, BNO and S3 lift out.
Rear panel pulls straight back; power unit and left lid still come off. Both STLs watertight, one piece, matching CAD volume.
With the nose lid on, the front BNO screw needs a driver no longer than 50 mm or a short hex key (motor driver above it).

## Open
- BNO mounting: board thickness 1.6 and clear corners at both short ends are assumed. The washers overlap the board by 1.2 mm.
- Heading direction matches the robot now, so no heading change is expected; confirm it disarmed. Redo the level trim (`IMU_MOUNT_ROLL_DEG`, `IMU_MOUNT_PITCH_DEG`).
- Hole positions on the rail are drawn as the usual pattern, not measured. Routes for the drop sensor, INA226 and mast wires are not modelled.

## Rebuild
`BR` = breps of the A14 parts, `OUT` = scratch, `ROOT` = this folder, `BASE` = A14 FCStd: `build.py`, `checks.py` (`PART=over|panel|lid|sponson|inserts`), `assemble.py` (freecad under xvfb-run), `export.py`.
