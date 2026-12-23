# Gladiator A16: rear wire cutout and wire-room check (2026-12-23, Claude)

**Replaced as Experimental master by [A17](../experimental-a17-full-rail-20261223/README.md) later on 2026-12-23. Print from the A17 `stl/`: 02 here is out of date.** Was the master that day (Jim: "Promote A16"). The A15 master it replaced is in `previous_master_backup/`. No A16 part is printed or copied to Incoming.
Everything not listed here is unchanged from [A15](../experimental-a15-bus-in-sponson-20261222/README.md) and [A14](../experimental-a14-one-deck-20261221/README.md).
Open `Gladiator_A16_Rear_Wire_Cutout.FCStd`. Pictures in `pictures/`. This checks that wires fit. It is not a harness plan: the wiring itself waits for the real robot.

## Why
The floor of the rear panel (17) closes the way up from under the deck. Without a cutout the rear wires have to loop around the front of the deck.

| Run | A15 | With the cutout |
|---|---|---|
| Cassette rear lead to switch | 382 mm | 69 mm |
| Cassette rear lead to power board | 335 mm | 128 mm |
| INA226 to I2C rail | 352 mm | 181 mm |
| Right motor to right driver | 339 mm | 231 mm |

## What changed from A15
- **17 Rear panel:** cutout in its floor, X 22 to 54, Y -9.6 to the open front edge. One solid, 0.53 cm3 removed. The outside face is the same. The front edge is open, so wires do not have to be threaded through.
- **Labels only:** the front and rear names of the two right sensor pods, sensors and view cones were swapped. Object names are unchanged (`Pod_Front_R` is the rear one).
- Group 14 holds 23 wire centre lines: red power, orange motor, blue data, green speaker and antenna.

## Print set
All 27 body files are in `stl/`. 17 (rear panel) is new here, 02 (left sponson) is from A15, the other 25 are from A14. The number after x is how many to print. The power cassette is in `../r9-secured-power-cassette-20261209/`.
- Test slice 2026-12-23 with Jim's presets, supports off, scratch only: about 50 h 30 min and 617 g for the body (timed with the A15 rear panel). Spine 9h22, left sponson 8h41, right sponson 7h59, new rear panel 1h33.
- Part 12 (lower driver bracket) has a 31 mm span 2.6 mm above the bed: use support, as for 13.
- Before the big prints: sensor pod against a real VL53L0X board, joint A/B refit after trimming the burr, BNO board size, foot check plate on the robot.

## Room found (1 mm grid, A15 solids, lids closed)
- Left sponson to spine: three openings, bundles up to 9, 13 and 15 mm. Right: four openings, 9, 13, 13 and 9 mm.
- Front, under deck to body: two slots about 5 mm wide between deck and front panel. Pull motor wires through before fitting connectors.
- Encoder wires, both sides: about 2 mm between the encoder mount and the skirt. Thin wires side by side, connectors fitted afterwards.
- All other drawn runs keep at least their bundle size (3 to 5 mm).
- Charge extension: 217 mm to the rear right plate, 132 mm to the front right opening. Both fit a 4 mm cable; its plugs were not checked.

## Assumed or not checked
Which cassette lead goes where, wire gauges, bend radius, connector bodies, the inline fuse holder, and slack for lifting the power unit. The deck edge at the cutout is bare aluminium: sleeve the wires there.

## Rebuild
In one scratch folder: `tess.py` (freecadcmd), `gcc -O2 -shared -fPIC -o vox.so vox.c -lm`, `room.py`, `win.py`, `notch.py`, `route_final.py`, `verify.py`, then `build.py` (freecad under xvfb-run) with `BASE`, `ROOT`, `WORK`, and `export.py` (freecadcmd) with `M`, `R`. `tess.py` has its scratch path written in.
