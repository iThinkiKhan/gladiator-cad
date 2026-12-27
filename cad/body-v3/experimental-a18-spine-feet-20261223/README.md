# Gladiator A18: spine feet (2026-12-23, Claude)

**Replaced as Experimental master by [A19](../experimental-a19-sensor-pods-20261224/README.md) on 2026-12-24.** Do not print 22 from here. It was the master from 2026-12-23 (Jim: "Promote A18"). The A17 master it replaced is in `previous_master_backup/`. No A18 part is printed yet. The print set, sorted by color, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A20_Print_Set_20261226/`.
Only the spine (part 01) and its deck screws changed. Everything else is as in [A17](../experimental-a17-full-rail-20261223/README.md).
Open `Gladiator_A18_Spine_Feet.FCStd`. Picture: `pictures/feet_before_after.png`.

Jim: "Why do we need a foot check, we have the previous rail dimensions?" and "Make A18".

## What changed
- **Left rear bolt (power cassette bolt A):** the slot is now also 1.5 mm longer front to back. The bolt can sit anywhere from Y 8.4 to 10.5 (was 8.4 to 9.0) and X 9.1 to 12.1 (as before). Wider pad, room for a 9 mm washer.
- **Right rear bolt:** 2.6 mm further forward, Y 12 (was 9.4), so it is clear of the rear end of the deck slot. Jim noted on 2026-09-27 that the right slot seems to start further forward than drawn.
- **Two M2 screws beside the mast:** short sideways slots. The screw can sit anywhere in X 16.9 to 19.9 (mirrored right) and Y 110.6 to 112.0. That covers the pilots as Jim corrected them (17.8 / 61.2), the first drawing (19 / 60) and hole J of the R7 plate (60.05, 111.85). Seat 1.2 mm lower, so an M2x6 goes through the whole 2 mm deck.
- **Boss under the mast: unchanged, 14.0 mm.** `measurements/printer-calibration.md`: "14.0 wins. Turns easily, little to no jiggle in the aluminium" deck hole. It prints at about 13.8.
- The foot check plate is dropped from the model.

## Screws
| Where | Screw | Washer |
|---|---|---|
| Left rear | M3x14 into the cassette nut | M3, 9 mm outside, 0.8 thick |
| Right rear, both front | M3x12 and nut | M3, 7 mm |
| Beside the mast, 2 | M2x6 | M2, 6 mm |

The 9 mm washer does not fit down the driver hole. Slide it in from the middle of the spine, before the power tray goes in.

## Checked in CAD
- One solid, no change outside the four spots. Sponson joint gap the same (0.14 at the closest). No new overlaps; the overlaps with the drawn deck and motor boxes were in A17 too, because those are approximate.
- Shank, washer, head and a straight driver fit over the whole range of all six screws. Every washer has plastic under it on both sides of its slot.
- The right rear nut is 9 mm from the motor axle. The left front nut is 7 mm from the same motor turned around.
- INA226 wire run: 2.2 mm from the spine (was 2.5).
- STL closed, one piece. Test slice with Jim's presets, supports off, scratch only: 9 h 26 min, 111 g, guard passed. A17 was 9 h 22 min.

## Print
All 26 body files are in `stl/`. 01 (spine) is new, the other 25 are the A17 files. The foot check plate (00) is dropped, so the spine and sponsons no longer wait for it. Before the four sensor pods (22): one real VL53L0X board in test piece E. Supports on for 12 and 13.

## Not proven on the robot
Slot ends and pilot positions come from notes and earlier fits, not from a new measurement.

## Rebuild
`source/`: `spine.py`, `checks.py` (`PART=1` to `4`, run side by side, under 30 s each), `export.py` (freecadcmd), `assemble.py` (freecad under xvfb-run), `sec.py` and `draw.py` (picture).
