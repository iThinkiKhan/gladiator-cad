# R7 electronics mounting with M2 heat-set inserts

The [R8 measured mounting revision](../r8-measured-board-mounts-20261209/README.md) uses Jim's PCB measurements and the revised chassis hole A.

This fit study develops the [R7 power cassette](../power-cassette-r7-20261209/README.md) for mechanical assembly and wiring. The [FreeCAD file](Gladiator_V3_R7_Electronics_Mounts.FCStd) opens with the cover hidden and the M2 mounting hardware visible. See [assembly and hardware notes](START_HERE.txt) for the installation order.

| Board | How it mounts | Inserts |
| --- | --- | --- |
| INA226 | A screwed, keyed keeper holds the PCB flat, with terminals inward and the header facing rear. | 1 in carrier |
| USB-C charger | Two screwed keepers retain the forward-facing board. Fit dielectric shims at clear PCB margins to stop rocking and sliding. The direct mount at the BAT/GND-end holes needs their center measurements. | 4 in carrier |
| BMS | Four screws clamp the insulated tray to the carrier. With the BMS seated on its pads, the tray holds it in place through dielectric shims at clear edges. | 4 in carrier |
| Servo buck | Two slotted clips fasten to the underside of the tray and capture opposing PCB edges. Each clip travels 2 mm left or right to reach a bare edge. The solid divider stays between the buck and BMS. | 2 in tray |

Use M2 × 3 mm OD × 3 mm long inserts in the 2.8 mm pilots. The existing carrier receivers are approximately 4.3 mm deep, and the two buck receivers have 3.6 mm blind bores. The screw model uses 5 mm flatheads on the carrier joints and 5 mm pan heads on the buck clips. Confirm actual screw engagement and seating before tightening. The A/E/F/K M3 chassis attachment still uses the accepted R7 pattern.

The mounted PCB envelopes are nominal at the contact edges. In FreeCAD the **Buck clip landing windows** group shows the only two designated overlap strips. Seat each clip on actual bare PCB before tightening and leave the trimmer accessible. Confirm the BMS shim thickness on the wired board. With the cover off, check USB insertion, INA terminal driver and I²C jumper access, and the charger and BMS solder connections before laying out the harness. [Power routing and electrical handoff](../power-cassette-r7-20261209/README.md#power-and-wiring).

The [FreeCAD check report](electronics-mount-validation.json) records 123 modeled clearances and 11 blind insert receivers with solid floors. The checks include screw and driver access, both 15 mm motor-lead zones, both limits of clip travel, and sampled cover withdrawal. The eight STLs reopened as closed meshes.

Run `build_electronics_mounts.py` as a FreeCAD macro with the prior R7 cassette as input. `GLADIATOR_ELECTRONICS_SOURCE` and `GLADIATOR_ELECTRONICS_OUTPUT` override the source file and output folder.
