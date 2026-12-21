# Gladiator V3 R8 plate and measured board mounts

R8 moves mounting hole A **0.1414 mm right and 0.1414 mm down** in Jim’s marked underside view, a 0.20 mm diagonal. Plate coordinates move from **(3.000, 5.600)** to **(3.1414, 5.7414)** mm. With the plate in the chassis frame, its center is at **(10.6414, 8.7414)** mm. The 1.05 mm thin coupon and the structural carrier are exported separately. The carrier’s A bore and M3 nut seat follow the revised axis.

## Board measurements and mounting

| Board | Measurements supplied by Jim | CAD change |
| --- | --- | --- |
| Charger | Flat underside. Both mounting holes are Ø2.6 mm with 1 mm from the hole rim to the short PCB edge and nearest side edge. With BAT/GND facing you, the right hole is on the GND side. | Centers are 2.30 mm from the BAT/GND end and 2.30 mm from each nearest side. In the chassis they are (49.80, 104.10) and (63.20, 104.10) mm. Two M2 heat-set bosses take direct board screws. The port-end keeper stays. |
| Servo buck | Flat underside. With IN toward you, the top-right hole is Ø3.0 mm, 4.3 mm from the OUT edge to the nearest rim, and 1.0 mm from the right side. The bottom-left hole is 4.8 mm from the IN edge to the nearest rim and 0.8 mm from the left side. | Centers land at (25.30, 75.50) and (56.20, 91.70) mm in the chassis. Two polymer pins register the holes. The two M2 insert-mounted edge clips retain the PCB while leaving the BMS divider solid. |
| BMS | Flat underside and no PCB mounting holes. | The four-screw insulated tray retains the BMS with dielectric shims at clear PCB edges. |
| INA226 | Terminal tails extend 1.6 mm below the bare PCB. Logic-pin tails extend 1.0 mm below it. | Both protrusions are in the model. A blind logic-pin recess in the carrier leaves a 1.7 mm dielectric roof. |

## Fasteners and service

Use **17 M2 heat-set inserts**, 11 for electronics and six for the one-piece cover. The pilots are Ø2.8 mm for nominal Ø3 × 3 mm inserts. The existing four M3 chassis clamps attach the carrier. The two direct charger screws use small dielectric washers. Their stack assumes a 1.6 mm charger PCB, 0.35 mm washer and M2 × 5 mm pan head. Check the actual PCB, screw and washer stack before tightening. The seven-part assembly uses the revised carrier, isolated tray and cover. Existing INA, USB-port and buck retainers transfer to the new carrier.

Fasten the empty carrier and check K before installing the charger. Set the board retainers and connect the harness with the cover off. The buck locating pins seat in the PCB holes without requiring screws through the BMS divider. The clips still require clear PCB landings. Fit both motors’ lead paths and check for clearance with real connectors and wires before closing the cover.

FreeCAD verified the A bore against R7 and checked 71 modeled interfaces, including the 15 mm lead limits and sampled cover withdrawal. All 17 insert receivers have blind floors. Both native models reopened and all eight meshes are closed. [Validation report](measured-board-mount-validation.json).

Run `build_measured_board_mounts.py` as a FreeCAD macro using the preceding heat-set assembly. `GLADIATOR_MEASURED_SOURCE` and `GLADIATOR_MEASURED_OUTPUT` override the source and output paths.
