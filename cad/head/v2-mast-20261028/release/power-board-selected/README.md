# Selected cut-down masthead PDB — native FreeCAD models

Jim selected this layout on 2026-11-06 and plans to build the board next. He has done the best physical test he can with loose unsoldered parts; final soldered-board fit is still to be checked.

| Bank | Sockets | Selected holes |
| --- | --- | --- |
| GND | 5 | B4-F4 |
| 5V | 5 | B11-F11 |
| SCL | 4 | N10-Q10 |
| SDA | 4 | S8-S11 |

Shorten the header strips to five sockets per power bank and place them at these ranges. SCL lies along the board length, SDA across it. Straight four-pin JST-XH remains in the right-hand gap. Board outline remains60x40; PCB thickness1.5 and PCB+female+Dupont25 total measured by Jim. This selection supersedes the earlier11/10 and outer-column experiments.

## Open in FreeCAD

- **Gladiator_Masthead_PDB_CutDown.FCStd**: selected board in the existing frame, with receiver/horn interface, yoke and tilt-servo reference. Context is transparent; other nearby parts remain in the tree, hidden to keep the view readable.
- **Gladiator_Masthead_PDB_BoardOnly.FCStd**: board, all socket banks, JST and nominal grid references for close inspection. Net labels and colored outlines help identify banks; actual header bodies remain black.
- **Gladiator_Masthead_PDB_PlugClearance.FCStd**: optional potential full25mm plugged stacks in translucent blue. This is a clearance study, not a claim that all ports will be populated.

Use the tree visibility controls to show/hide context, grid markers, labels or potential plugs. Labels and grid rings are view references only, not engraved/printed features or actual drilled perf-holes. Source physical component shapes are unchanged from the checked cut-down candidate. No printer/holder geometry altered.

Native FreeCAD preview images: FreeCAD_Assembly.png, FreeCAD_Board_3D.png, FreeCAD_Board_Face.png and FreeCAD_Plug_Clearance.png. Board_layout_PROVISIONAL.png is the selected placement plan (filename retained for compatibility; selection status is in the image and JSON).

## Accuracy and remaining checks

Verified CAD used nominal2.54 socket pitch/width and a centered A-T/01-14 grid datum. Individual female height8.5 remains nominal; the total25mm stack is measured. Exact JST center and catalog housing dimensions remain estimates. Grid rings use nominal0.9 diameter only as visual markers; they are not a drill specification. Mounting-hole diameter2 remains inherited/assumed;54.5x36 pitch is from the current release, with revised holder still unprinted.

All18 nominal plug stacks and the inlet/assumed wire exit clear checked geometry at zero tilt and sampled tilt -38..34 in2-degree steps against the checked pan-level hardware. This does not prove actual solder joints, flexible wires, service slack, full robot/pan sweep or all installed dimensional tolerances. Compare the finished board to the native model and check through travel before final installation.

This is a mechanical reference for purchased/hand-built electronics, not a printable part or PCB fabrication file. Electrical buses, input pin order and solder wiring are not specified by the model. No G-code or slicer project included.

## Regeneration

1. `python3 scripts/model_masthead_power_board.py` now reads this selected parameters.json by default.
2. `xvfb-run -a python3 scripts/prepare_selected_masthead_pdb_freecad.py` creates the GUI-ready native files and previews without touching the user's open FreeCAD documents.

## Wiring planning

Draft wiring and opposed mating-face diagram in wiring/WIRING_PLAN.md and wiring/JST_and_Bus_Wiring_PROPOSED.png. Custom board-view positions carrier->screen proposed5V/GND/SDA/SCL; not factory cavity-number labels. Pending actual cable colours, screen supply and sensor I2C voltage; no physical CAD geometry changed.

Second-deck expansion: `wiring/Second_Deck_I2C_Bus_PROPOSED.png` shows relative4+2empty+4 breadboard rows. Both screen and laser supplies confirmed5V; no cable made. Loom colours proposed, actual bus voltage pending. See wiring/WIRING_PLAN.md.

Current wiring update: Jim reports completed boards/top-deck buses; actual order in his connector-facing-down view5V/GND/SCL/SDA, yellow5V/greenSCL/blueSDA, redVBATT. ONE empty breadboard buffer row due C6. Earlier proposed order/colours and two-row gap are superseded. Wiring PNG filenames retain PROPOSED for compatibility; current images use the user report. Native CAD does not establish physical contact numbering.
