# Gladiator A22: lid screw mounts grow out of the wall (27 Dec 2026)

**Never the master. Built on by [A23](../experimental-a23-middle-joint-20261228/README.md), which became the master on 2026-12-28. Do not print 02 or 03 from here.**

Only the two sponsons (02, 03) changed from A21. See `pictures/LID_SUPPORT_FIX.png`.

## Why
A layer-by-layer check of the test slices, before the left sponson was printed, found two problems in the lid screw mounts. Both date from before A21 and are in both sponsons.
1. The slopes under three outer mounts per side stood 0.9 to 1.15 mm off the wall. They started in mid-air and hung free for 3 to 9 mm of height.
2. The round ends of the mounts stuck out 5 to 6 mm with a flat underside.

## Changes
- The gaps are filled to the wall.
- The slope under each mount runs on to its tip, 42 degrees from level.
- On the left, two mounts close a little more of the vent slots behind them.
- Nothing was removed. Outside size, screw positions, insert bores, openings and all other parts are as in A21.

## Checked
- Test slices with Jim's `0.20mm Standard - New Nozzle`, supports off: nothing starts in mid-air. Left 8 h 52, 103 g; right 8 h 34, 102 g; both pass the start-code guard.
- 470 objects, none invalid; only the two sponsons differ from A21.
- No overlaps (879 pairs, wires and plug space included). S3 tray, BNO stand and rail still come out free.
- STLs closed, one piece each.

Still flat, as before: the bridge over each end opening, the ledges above the bumper seats, the tops of the wire openings.
Not printed yet.

## Build
`source/build.py` (env `M` = A21 FCStd, `OUT`), `assemble.py` (`NEW`), `checks.py` (`OLD`, `PART`).
