# Gladiator A21: BNO stand lifts out on its own (2026-12-27, Claude)

**Replaced as Experimental master by [A23](../experimental-a23-middle-joint-20261228/README.md) on 2026-12-28. Do not print 02 or 03 from here.** Was the master from 2026-12-27 (Jim: "Promote A21"). The [A20](../experimental-a20-lift-out-left-20261226/README.md) master it replaced is in `previous_master_backup/`. The print set, by color and plastic and as ready plates, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A23_Print_Set_20261228/`. Three parts differ from A20: 02 left sponson, 31 S3 tray, 32 BNO stand. `stl/` holds every body part.

Jim: "Take another look at the new components in the left sponson and make any improvements you can."

## What changed
- **32 BNO stand:** its two M3x8 screws sit beside the BNO instead of under it. The stand comes out with the BNO still screwed on and the S3 left in place. In A20 the S3 tray and the BNO had to come off first.
- **02 left sponson:** the two BNO bosses moved to (-5.6, 79.0) and (-5.6, 105.4). Two plain pads hold up the outer edge of the stand.
- **31 and 32:** the lips over the I2C rail are 0.35 above it (was 0.15), so a slightly tall rail does not lift the tray off its mounts.
- BNO, S3 and rail are exactly where they were. The BNO keeps its height: its plugs hang down from the underside.

Hardware is the same as A20: 4 M3 inserts in the sponson, 3 in the tray, same screws.

## Taking the BNO out
Main lid off, two screws, then up 10, back 3, up, toward the outside 6, up. The nose lid overhangs the front of the stand by 2.4 mm, so it does not come straight up. In CAD the board passes about 1 mm under the nose lid.

## Checked in CAD
No overlaps (7,344 pairs, wires and plug room included). Only these three parts and the stand's hardware changed against A20. S3 tray and rail still come out. A straight 5.8 mm driver reaches all seven screws. Insert walls 2 mm (one 98 %). Stand to BNO plugs 0.59, to rail plugs 0.71, to S3 tray 1.0.
STLs closed, one piece. Test slices, scratch only, `0.20mm Standard - New Nozzle`, supports off, guard passed: 02 8 h 32, 31 and 32 together 1 h 35.

## Not checked
Nothing is printed. The real rail height and the S3 underside behind its front end are still to be confirmed.

## Rebuild
`source/`: `build.py` (freecadcmd; env `A14`, `M` = A20 FCStd, `OUT`), `assemble.py` (freecad under xvfb-run; `NEW`), `checks.py` (`PART=` same, over, move, move2, tools, side by side).
