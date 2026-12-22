# Gladiator A13: deeper rear panel (2026-12-21, Claude)

Former Experimental master, replaced by A14 on 2026-12-21. Built on A12, with the VL53L0X drop-off sensors from the A10 master. Nothing printed, sliced or copied to Incoming.
Open `Gladiator_A13_Deep_Rear.FCStd`. `Plug_Room` (hidden) shows the measured Dupont plug height.

Jim: "The i2c hub needs to stay pluggable - not sure how to get around that. Id prefer just extending the back though - theres lots of space, and we dont need much"

## What changed
- The rear panel is one part, 10 mm deeper, and replaces the A11 hub box. The sponsons still reach 13 mm further back.
- The whole breadboard sits inside it with Dupont plugs and the upright IMU. 16 of 17 rows take plugs. Two M2x5 with 6 mm washers hold it.
- Switch and antenna sit in the same panel: from A10, switch 9 mm right, 14.5 mm up; antenna 7 mm left; both 10 mm back.
- Held by four M2 from outside: two M2x8 on top into the spine beam, two M2x5 low (long hex key, about 11 mm deep holes).
- Panel top is at Z 49.5: 15 mm of finger room under the center lid lip, about 10 mm over the two screw tabs.
- Spine: old hub pockets and the two unused top panel holes filled, two new M2 insert holes.

## Print set (A10 STLs plus these replacements)
| Part | Use the file from |
|---|---|
| 01 Spine, 17 Rear panel, 22 Sensor pod VL53L0X x4 | A13 |
| 02 Left sponson, 14 C6 wall holder | A12 |
| everything else, except 15 C6 clamp (dropped) and the old 22 pod (replaced) | A10 |

The A11 hub box (23) and A11 parts are not used. The rear panel prints on its back, no support.

## Checked in CAD
No overlaps (about 6,500 pairs). Panel pulls straight back with the board plugged in. Power unit lifts past it: plug tips are 7 mm from the tray
and 9.9 mm from the battery holder. All four panel screws reachable. Clear of the rear sensor view cones. STLs watertight and matching CAD volume.

## VL53L0X drop-off sensors
Jim: "incoporate the new sponsor sensors from a10, though". Same pods, boards, screws and inserts as the A10 sensor master, applied with
`../floor-sensors-vl53l0x-20261221/source/apply.py`. No clashes with pods, boards, plugs or beams; all four pods come out with the plugs on.
Open items (board size and hole spacing not measured, print one pod first) are in that folder.
Rebuilding with `source/assemble.py` gives the old pods: run `apply.py` again afterwards.

`previous_master_backup/` holds the A10 sensor master and A13 before the sensors.

## R9 carrier restored
Jim: "Restore the carrier". The masters from 2026-12-10 through the first A13 held a "repaired" R9 carrier with the pocket over the INA terminals filled in.
A13 now has the original (`source/restore_carrier.py`). All 62 `R9_` parts match the R9 file. Print the carrier from
`../../../r9-secured-power-cassette-20261209/01_R9_Carrier.stl`, which was always correct. A1 to A12 files still have the filled one.
Rebuilding with `source/assemble.py` brings it back: run `restore_carrier.py` again afterwards.

## Open
- The switch and antenna come off with the panel: leave slack in the battery switch wires and the antenna lead. The lead is longer than the A10 route by about 10 mm.
- Real wire bends. Breadboard hole positions are the standard pattern, not measured.
- S3 firmware needs the new upright IMU direction before driving (`src/BoardConfig.h`); see the A11 README.
