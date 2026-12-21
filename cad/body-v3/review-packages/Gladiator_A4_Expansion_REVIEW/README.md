# Gladiator A4 expansion and wiring review

The A4 CAD model uses the A3 chassis, mast, skirts and replaceable floor sensor pods. A4 moves both motor drivers to raised front brackets at 70 degrees from horizontal. Their fins face forward and up in the open. The higher front position makes the right motor loom longer. Plan the lead along the right side with a disconnect and service loop near the driver.

## Expansion space

| Position | Clear modeled envelope | Access |
| --- | --- | --- |
| Right rear | 75 x 43 x 21 mm (length, width, height) | Lifts vertically through the open top. The Pi Zero 2 W sits on a mock-up carrier with room reserved along its port edge and at the microSD end. |
| Left front | 56 x 43 x 22 mm | Clear installed volume. The forward portion sits under the raised driver, so a full-size carrier needs a dedicated removal path. |

The A3 drivers occupied both of these areas. The Raspberry Pi outline and hole pattern follow the [official mechanical drawing](https://pip-assets.raspberrypi.com/categories/584-raspberry-pi-zero-2-w/documents/RP-008358-DS-1-raspberry-pi-zero-2-w-mechanical-drawing.pdf). The plug blocks and carrier show packaging space. Verify plugs, GPIO height and the microSD grip on the real board. Use replaceable adapter plates so another board does not require changing a tub.

The right power board can come out with its driver installed. Withdraw the Pi carrier, disconnect the power board, lift it 8 mm, slide 33 mm toward the rear and lift it out. The model cleared this sequence at sampled positions using the board envelope. Confirm with the terminal plugs and wiring installed.

## Harness passages

Each tub has one 24 x 14 mm rounded signal opening and one 24 x 14 mm power opening. The left openings are at Y 92 (signal) and Y 122 (power). The right openings are at Y 48 and Y 91. Slots sit below the keyed joints and preserve the floor and rim. A 19 x 11 mm swept gauge passed all four wall sections. The routes fit a 5 mm signal bundle and a 7 mm power bundle between bays as straight segments. In the FreeCAD tree, toggle the harness and connector gauges to inspect the route.

Route signal and power through separate passages. Verify the largest plug housing, bend radius, abrasion protection, tie points, strain relief and enough slack for a bay disconnect. The model checks the passage and the cross-body span. Individual motor drops and accessory breakouts still need the actual harness.

The drawn cross-body routes occupy part of the battery withdrawal path. Provide a lift-away loom retainer with a service loop or move the span ahead of the battery opening before locking down the harness. Check battery removal with the real harness.

## Release checks

This is a CAD review of the packaging. The A3 print pack remains the print baseline. A4 front bracket attachment details, top covers and their service paths, heat and load testing, actual Pi plugs and loom retention remain to be finalized. The right-side accessory lift and the neck pan sweep passed CAD sampling. See `Geometry_Checks.txt` and `Clearance_Checks.txt` for the model checks.

