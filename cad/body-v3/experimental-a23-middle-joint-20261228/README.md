# Gladiator A23: looser middle spine tab (28 Dec 2026)

**Experimental master 2026-12-28 to 12-30**, replaced by [A24](../experimental-a24-finger-fit-20261230/README.md). Do not print 02 or 03 from here: the left one was too tight by hand. The [A21](../experimental-a21-bno-stand-20261227/README.md) master it replaced is in `previous_master_backup/`. The print set, by color and plastic and as ready plates, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A23_Print_Set_20261228/`. `stl/` holds every body part. Contains the [A22](../experimental-a22-lid-supports-20261227/README.md) lid mount fix.

Only the two sponsons (02, 03) differ from A21. See `pictures/MIDDLE_JOINT.png`.

## Why
Jim, 28 Dec, right sponson into the printed spine: "Both the front and rear piece went in pretty well, i had to modify and force the middle. I did eventually get it seated, but it is going to be hard to get out again."

All three joints are identical in the model and in the sliced walls, so the cause is not proven. Likely: three snug tabs that must all line up at once, or a burr on that one joint.

## Changes, middle tab only (Y 70.5)
- Slanted sides 0.25 mm in and back 0.2 mm in: gaps go from 0.17 and 0.2 mm to 0.42 and 0.4 mm. The front and rear tabs locate the sponson; the middle one is held by its screw.
- Screw counterbore 6.6 to 6.2 mm, so 0.7 mm of plastic stays behind the screw head.
- The 45 degree seat, screw position and outside of the sponson are as before. The spine is unchanged.

## Checked
- Test slices, supports off, 5 mm brim: left 8 h 47, 103 g; right 8 h 28, 101 g; both pass the start-code guard; nothing starts in mid-air; the sliced middle tab is 0.26 mm slimmer per side.
- 470 objects, none invalid; only the two sponsons differ from A22. No overlaps (879 pairs). S3 tray, BNO stand and rail still come out free. STLs closed, one piece each.

Left sponson printed 29 Dec: too tight to put on or remove with fingers (Jim, 30 Dec).

**Right sponson as built (Jim, 28 Dec 2026):** pressure fit in the spine, no inserts or screws in its three joints. Jim: "Its fine with a pressure fit. It will eventually work itself loose, and ill deal with it then. Otherwise, I can heat gun it out". When it comes out, put the three M3 inserts in the right spine sockets before refitting.

## Build
`source/build.py` (env `M` = A22 FCStd, `OUT`), `assemble.py` (`NEW`), `checks.py` (`OLD`, `PART`).
