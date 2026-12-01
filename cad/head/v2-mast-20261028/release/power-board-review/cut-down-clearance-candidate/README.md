# Cut-down PDB clearance candidate — 2026-11-06

PROPOSAL for physical review, not the as-built board and not yet accepted/cut/soldered. Jim's latest trial photo is reference/masthead-power-board-20261106/20261106_102344-rearrangement.jpg. He reports previous 5V and SCL positions collide with the tilt horn, and is considering trimming power strips and improving identification. Orientation: GND nearer ground; JST on right / screen end.

## Candidate

| Net | Sockets | Proposed grid holes |
| --- | --- | --- |
| GND | 5 | B4–F4 |
| 5V | 5 | B11–F11 |
| SCL | 4 | N10–Q10, turned along board length |
| SDA | 4 | S8–S11, retained |

This reduces power-rail capacity from the previously counted 11/10 to five each. It keeps the shortened power banks on the carrier side, away from the two signal banks on the right; it is an alternative to copying the loose-parts photo exactly. SCL is turned and moved away from the receiver. JST remains in its right-hand gap at an estimated center u43.97,v12.08; actual housing dimensions, locking-face orientation and wires still need fitting.

A-T/01-14 grid assumed nominal 2.54 and centered on inherited 60x40 outline; origin u5.87,v3.49 remains unmeasured. PCB1.5 and total PCB+socket+Dupont25 are Jim measurements, so plugs project23.5 inward from PCB inner face. Socket widths and individual height split remain nominal.

## Verified in CAD

All 18 nominal full-depth plug positions clear co-moving frame/receiver at zero tilt. No new-envelope collision against checked pan-level yoke, servo, pivot, pedestal, rotor or retainer at tilt -38..34 in 2-degree steps. Inlet body and assumed 8 mm wire exit space clear checked nearby geometry. Native and STEP exports reopen valid with matching volume within tolerance. Source head/holder geometry unchanged.

Red shading in diagram is the mesh-projected hardware intrusion at the measured stack depth; projection is a placement aid. Candidate results use exact BRep intersections, reported in review.json. This is not a full robot/pan/flexible-wire clearance certification or physical fit approval. Leave service slack and check installed plugs and wires through travel before soldering final positions.

## Identification / insulation

Heat-shrink is useful for solder-tail/bus insulation and wire identification (TE reference: https://www.te.com/en/products/heat-shrink-tubing.html). It does not key identical single-pin Dupont plugs against the wrong net. Use matching text labels and colored marks/sleeves on wire tails, especially red for 5V; keep socket mouths uncovered. Wrapping bodies adds bulk, so inspect physical clearance if used. Recessed labels on next holder remain planned; no printable holder changes here.

## Files

Masthead_PDB_JST_Option_A_in_head.step and PROVISIONAL.FCStd show candidate headers/PCB/inlet with head context, without hypothetical male plugs. ALL_PORTS_ENVELOPES.FCStd and All_Ports_Plug_Envelopes_in_head.step show optional potential full occupancy. Board_layout_PROVISIONAL.png is the annotated placement diagram. Stack_and_JST_A_3D.png visualizes potential measured-depth plugs. parameters_PROVISIONAL.json regenerates this variant using the shared helper script. review.json and file_verification.json document scope/results.

Electronic reference only, not parts to 3D print or PCB fabrication files. No G-code/slicer project. Electrical pin order and solder bus layout are not finalized by this mechanical model.
