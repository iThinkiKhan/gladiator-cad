# Gladiator A17: full I2C rail, uncut, in the left sponson (2026-12-23, Claude)

**Previous master, replaced by [A18](../experimental-a18-spine-feet-20261223/README.md) on 2026-12-23. Do not print 00 or 01 from here.**
Experimental master from 2026-12-23 (Jim: "Promote A17"). The A16 master it replaced is in `previous_master_backup/`. No A17 part is printed yet. The print set, sorted by color, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A18_Print_Set_20261223/` (12 is renamed there to say SUPPORT).
Everything not listed here is unchanged from [A16](../experimental-a16-rear-wire-cutout-20261223/README.md), [A15](../experimental-a15-bus-in-sponson-20261222/README.md) and [A14](../experimental-a14-one-deck-20261221/README.md).
Open `Gladiator_A17_Full_Rail.FCStd`. Pictures in `pictures/`.

Jim: "Im not convinced on cutting the rail - I have 5 sections of 5 holes. If i do need to cut it, I would snip the bottom two. The chance of damaging the rail is pretty high, though."

## What changed from A16 (only the left sponson, part 02)
- **Rail:** the full 82.5 x 9.5 x 9.25 rail, front to back on the floor. Its rear section sits under the S3 board and is not used. The other four sections are open: 20 rows, 11 of them under the open main lid. The bus needs 8 (S3, BNO, INA226, mast, four drop sensors).
- **Clamps:** two M2x5 with 6 mm washers on opposite edges, at Y 84 and Y 118. A rail snipped to three sections (about 50 mm) also reaches both, so the same print works either way.
- **S3:** raised 1.5 mm with its posts. Jim: "raise up the s3 a little, no need to cut it too close". Gap to the rail 2.85 mm (was 1.35). The top edge of the rear USB opening is 1.7 mm higher to match, hidden by the USB cover; 2.2 mm of bar is left above it. Going higher would need a taller USB opening and cover.
- **BNO:** 5 mm higher and 2 mm toward the middle, so its plugs clear the rail. Still flat, chip up, header to the robot left. Its two inserts sit 1.8 mm below the post tops with about 1 mm of wall outside (was 0.4). Push them in that deep. Jim: "I only use the first four pins on the BNO, currently"; room is kept for the whole header.
- Screws, washers and inserts are the same count as A15.
- Two paper-thin slivers left from the old A14 S3 posts are removed.

## Assembly
Rail first, then the S3 on top of it. To take the rail out, take the S3 off (four screws).

## Checked in CAD
No overlaps (128 close pairs against A16). S3 plug wires: the measured 28.3 mm plug height reaches up to 1.4 mm into two bosses and two ribs under the lid, but the hard plug housings should end about 8 mm below them (14 mm housing assumed), so only loose wire has to bend aside. S3 and BNO lift out; the rail lifts out with the S3 off. BNO to lid 9.2 mm. All wire runs from A16 still have room. Longest straight driver with the motor driver fitted: 40 mm on the front BNO screw, 50 mm on the front rail screw.

## Print
All 27 body files are in `stl/`. 02 (left sponson) is new here, 17 (rear panel) is from A16, the other 25 are from A14. The number after x is how many to print. The power cassette is in `../r9-secured-power-cassette-20261209/`.
- Joint A/B: Jim, 2026-12-23: "Ab joint is nice after trimming." The gap stays as it is.
- Before the spine and both sponsons: foot check plate (00) on the robot. Before the four sensor pods (22): one real VL53L0X board in test piece E.
- Supports on for 12 and 13.

**Left sponson:** Test slice 2026-12-23 with Jim's presets, supports off, scratch only: 8 h 53 min, 110 g. Same overhangs as the A16 sponson. The wall between each rail screw insert and the rail is 0.55 mm, as in A15: set those inserts before the rail goes in and trim any bulge. Print it after the foot check plate has been tried on the robot.

## Check on the real parts
- **S3 underside: OK.** Jim looked at that end of the real board, 2026-12-23: "It's clear".
- **Rail continuity:** SDA and SCL lines must each run through all the sections used. Some rails are split.
- Row positions are drawn as the usual pattern, not measured.
- **BNO board: measured.** Jim, 2026-12-23: "Both short ends are clear, 2.7m is the thicest part at the center and the board corners are 1.5". The mount is set to 1.5 (was 1.6): the posts end 0.2 below the board top, so the washers grip the board.

## Rebuild
`BASE` = brep of the A14 `Sponson_L`, `M` = A16 FCStd, `OUT` = scratch: `build.py` (freecadcmd; `CHECK=0` skips the checks, `PART=1` or `2` runs half of them), wire room with `vox17.py` and the A16 scripts, then `assemble.py` (freecad under xvfb-run).
