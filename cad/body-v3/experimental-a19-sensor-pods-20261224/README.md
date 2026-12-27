# Gladiator A19: sensor pods for the real board (2026-12-24, Claude)

**Replaced as Experimental master by [A20](../experimental-a20-lift-out-left-20261226/README.md) on 2026-12-26. Do not print 02 from here.** Was the master from 2026-12-24 (Jim: "The new pod fits, add it to the master."). The A18 master it replaced is in `previous_master_backup/`. The print set, sorted by color, is in cad-lab `~/3D-Printer/Incoming/Gladiator_A20_Print_Set_20261226/`.
Only the four drop-off sensor pods (part 22), their boards and screws, and the left rear sensor wires changed. Everything else is as in [A18](../experimental-a18-spine-feet-20261223/README.md).

**Black PETG (Jim, 2026-12-26: "split out some black pieces to be made in PETG"):** 06 power tray, 12 and 13 driver brackets, 24 corner bumpers, 30 Pi tray. All other parts PLA. Same STLs; holes are PLA-tuned, so 24 and 30 are printed first as the PETG fit check.

## Why
Jim tried a real VL53L0X in the old pod: "not sure about this sensor fit". The chip is not in the middle of the board, so it sat 2.1 mm off center in the window.

## The board, from Jim's photo, scaled from its 2.54 mm pin pitch
24.7 overall, body 15.4 x 10.3, two rounded ears, holes 19.6 apart on the centerline, chip 2.1 off the centerline away from the pins, pin row 3.65 off the other way. Thickness not measured; 1.0 to 1.6 works.

## Pod
- Board seat moved 2.1 mm. Outside shape, pod screws and beam are unchanged, so the sponsons do not change.
- Pin labels toward the wide side of the plate. Chip faces the window.
- Two M2 inserts per pod, 0.5 mm below the seat, bore 2.8 x 4.0 deep, then two M2x5.
- One printed and fitted by Jim, 2026-12-24. `stl/22` is the same file as that test print. Picture: `pictures/SENSOR_POD_R2.png`.

## Left rear sensor: soldered wires, no pin header
A straight header and its plugs take the space of the S3 USB plugs. This was so since A14. Picture: `pictures/REAR_LEFT_WIRING.png`.
- Five wires, 1.3 mm or less outside, about 200 mm long: VIN, GND, SCL, SDA, XSHUT. GPIO1 not used. Plugs at the far ends only.
- Side by side as a flat ribbon: from the back of the board, across it between the two screws, under the USB plugs to the outer wall, up beside the plugs, forward over the S3 between its plug rows, to the rail. Tape them down on the board.
- Solder ends on the chip side: 1.4 mm or less.
- To remove the pod, unplug the far ends first and pull the wires out with it.
- Closest: USB plug space 1.57 mm (two plugs up to 11.6 x 6.6), S3 1.65, pod 1.7, sponson 3.1.

## Checked in CAD
- Against A18: nothing else changed in shape, place, color or visibility. The one wire run was replaced by five wires.
- All four corners: no overlaps except the inserts pressed into the plastic. A 35 degree view from the chip is clear of the pod and the robot (the sensor sees 25).
- Pod comes out with the plugs on (checked at the left front with the header on).
- STL closed, one piece. Test slice with Jim's presets, scratch only: 32 min and 6 g for one, 1 h 57 and 22 g for four, guard passed.

## Open
- Wiring is CAD only. Try a USB plug once the left rear sensor is wired.
- XSHUT pins on the S3, and where VIN and GND connect, are not chosen. The I2C rail carries SDA and SCL only. All four boards start at address 0x29, so each needs its own XSHUT.

## Rebuild
`source/`: `pod.py` (pod and board), `route.py` (search for a wire path), `wires.py` (wires and gaps), `assemble.py` (freecad under xvfb-run), `checks.py` (`PART=` same, stl, Front_L, Front_R, Rear_L, Rear_R, side by side), `removal.py`.
