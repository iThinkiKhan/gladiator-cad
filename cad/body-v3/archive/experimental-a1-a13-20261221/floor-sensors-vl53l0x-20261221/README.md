# VL53L0X drop-off sensors (2026-12-21, Claude)

Jim: "Ive ordered VL53L0X ToF for the drop off sensors. Please add them in to the experimental model"

Installed in the Experimental master (A10) in both checkouts. The A10 master as it was is in `previous_master_backup/`.
Then Jim: "We should hold the boards in with recessed heat set inserts". Done; the short-lived click-fit version is also in `previous_master_backup/`.
Changed objects: four `Pod_*`, four `ToF_*`, plus 8 screws and 8 inserts (`S_`/`I_Drop_sensor_*`). Print `stl/22_Sensor_Pod_VL53L0X_x4.stl`; it replaces A10 part 22. Not sliced or printed.

**A11 and A12 still hold the old pods.** Run `source/apply.py` on them before promoting either one.

## Board
DiGiYes GY-VL53L0XV2, ASIN B0CQNT9C9T, 4 pack. Listing size 0.43 x 0.98 in = 10.9 x 24.9 mm.
**Assumed, not measured:** 1.6 mm thick, lens centered, 6-pin header along one long edge, two 3 mm holes 19.3 mm apart (generic GY-530 figure).
**The pod now depends on the hole spacing.** M2 screws in 3 mm holes accept 18.3 to 20.3 mm. If the real board differs, change `HOLE` in `source/pod.py`.

## Pod
Same outside, screws (2 x M2x5) and 22 degree beam angle as before, so the sponsons do not change.
- Old pod: 11 mm back opening, made for a 13 mm board. This board would fall through it.
- New pod: open pocket 25.6 x 11.3 mm. Board drops in from the back and is held by two M2x5 into M2 heat-set inserts.
- Inserts sit 0.5 mm below the board seat, bore 2.8 x 4.5 mm deep. Full 1.2 mm wall around each, 1 mm or more of plastic below.
- Lens may be up to 1 mm off center.

## Assembly
Solder the header with pins on the side away from the sensor. Header edge goes up, away from the floor. Press the inserts in from the back, 0.5 mm below the seat, before the board goes in. Drop the board in, fit two M2x5, then the plugs.
Per robot, for the boards: 8 M2 inserts and 8 M2x5. The pod-to-sponson screws are unchanged.
To remove a pod with plugs on: pull 10 mm, tilt about 6 degrees, ease it down 3 to 6 mm, then out.

## Checked in CAD
No overlaps with pod, board, Dupont plugs (14 mm + 4 mm wire) or beam in A10, A11 and A12. With the header edge down, the right front plugs would hit the Pi.
Beam clears the pod with the lens 1 mm off center. Thinnest wall section 0.96 mm (old pod 0.78); sharp feather edges remain where the window meets the recess.
STL watertight, one piece, matches CAD volume. Lens is about 86 mm from the floor along the beam.

## Open
- Measure a real board, print ONE pod and try it before printing four.
- All VL53L0X boards start at I2C address 0x29. Each needs its own XSHUT wire so firmware can give it a new address at power-up. No firmware or pins done.
- Beam cone drawn is 27 degrees; the published field of view is 25.
