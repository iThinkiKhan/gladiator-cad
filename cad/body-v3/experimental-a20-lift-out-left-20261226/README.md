# Gladiator A20: lift-out electronics in the left sponson (2026-12-26, Claude)

**Replaced as Experimental master by [A21](../experimental-a21-bno-stand-20261227/README.md) on 2026-12-27. Do not print 02, 31 or 32 from here.** Was the master from 2026-12-26 (Jim: "Promote A20"). The [A19](../experimental-a19-sensor-pods-20261224/README.md) master it replaced is in `previous_master_backup/`. The print set, by color and plastic, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A21_Print_Set_20261227/`. Only the left sponson (02) changed; two parts are new (31, 32). The right sponson and everything else are as in A19.

Jim: "Lets make sure we have the best, most modular layout possible in our sponsons and get one ready"

## Why
The S3 posts, rail clamps and BNO block were molded into the left sponson. Any board change meant a new 9 h print. The right sponson already had its Pi on a lift-out tray.

## What changed
- **02 left sponson:** the floor has only low M3 bosses (28.4 high, 6 above the floor): four at the S3 corners, one at (-47, 80), two under the BNO. Outside, wall openings, cable-tie loops and all other mounts are the same as A19.
- **31 S3 tray (new):** carries the S3. Lies on the five bosses, held by two screws: M3x8 at the front tab, M3x12 through the S3's rear corner nearest the robot center.
- **32 BNO stand (new):** carries the BNO, two M3x8 under the board.
- **I2C rail:** lies on the sponson floor, not screwed. Lips on 31 and 32 hold it down (0.15 gap), 31 stops it at the rear, a pocket in the sponson at the front.
- S3, BNO and rail are exactly where they were in A19, so wire runs and plug room are unchanged.
- Three paper-thin leftovers of the A14 posts are gone.

## Hardware
M3 heat-set inserts: 4 in the sponson (front tab, S3 rear corner by the robot center, two for the BNO stand), 3 in the tray. The other S3 corner bosses in the sponson stay empty.
Screws: 3x M3x6 and 1x M3x12 for the S3, 1x M3x8 tray tab, 2x M3x8 stand. BNO as before: 2x M2x5 with 6 mm washers into M2 inserts. No screws on the rail any more.

## Assembly
Rail on the floor, then the BNO stand from behind so its lip goes over the rail, then the S3 tray.
- S3 out: lid off, two screws, lift 6 mm, tip the front up, out. The S3 stays on its tray.
- BNO stand out: S3 tray first, BNO off, two screws, slide back 24 mm and up.
- Rail out: both parts off.

## Checked in CAD
No overlaps (7,344 pairs, wires and plug room included). Only 02 changed against A19. All three come out as above. A straight driver reaches every screw. Insert walls 2 mm. Rail to S3 2.85 as before; stand to BNO plugs 0.68, stand to rail plugs 0.71.
STLs closed, one piece. Test slices, scratch only, `0.20mm Standard - New Nozzle`, supports off, guard passed: 02 8 h 28 (was 9 h 29), 31 and 32 together 1 h 34.

## Not checked
Nothing is printed. The 0.15 gap over the rail depends on the real rail height (9.25 as measured). The S3 underside was looked at by Jim only at its front end; the tray crosses under the rest of the board 3 mm below it, 1.5 at the rail lips.

## Rebuild
`source/`: `build.py` (freecadcmd; env `A14`, `M` = A19 FCStd, `OUT`), `assemble.py` (freecad under xvfb-run; `NEW`), `checks.py` (`PART=` same, over, move, tools, side by side).
