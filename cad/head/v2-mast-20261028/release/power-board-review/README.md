# Masthead accessory PDB — final selected photograph layout

Updated 2026-11-06. Source generator: `scripts/model_masthead_power_board.py`; authoritative selected image: `reference/masthead-power-board-20261106/final-selected-configuration.png`. Printed mast/holder geometry is unchanged.

## Confirmed configuration

- **GND 11 sockets**, longer strip, mounted lower/carrier side; **5V 10 sockets**, upper/carrier side.
- **SCL 4 sockets** nearer power outputs; **SDA 4 sockets** nearer board edge. The two short strips are staggered with buffer space, as in the selected photograph. This supersedes 5/5/3/3 counts and the earlier adjacent I2C proposal.
- Straight/perpendicular JST-XH input in its own gap beside the short strips, housing long axis along board length, as in latest selected image. Four-pin feed tied to two two-pin connections; pin order and split location not supplied.
- Sockets inward. PCB unmounted from screen holder for plugging connections, then refitted.
- PCB **1.5 mm**; PCB + female socket + inserted Dupont plug **25 mm total including PCB**. Projection from inner PCB face **23.5 mm**. Jim physically fit-tested actual plugs and reports some room; occupied sockets and complete physical motion test not specified.
- Revised 54.5 x 36 mounting-hole holder remains **not yet printed**. Recessed interior rail labels remain planned pending final placement.

## Provisional photo registration

Board 60 x 40 inherited from release, nominal 2.54 grid. Photo shows 20 letter rows A–T and 14 numbered columns. Centering that grid gives first center u=5.87, v=3.49. This is an assumption, not a new caliper measurement. Board local u runs carrier to screen, v lower to upper at source zero-tilt pose.

| Net | Count | Provisional pin-hole reading | First center u,v mm |
| --- | --- | --- | --- |
| GND | 11 | A4–K4 | 5.87, 11.11 |
| 5V | 10 | A11–J11 | 5.87, 28.89 |
| SCL | 4 | N7–N10 | 38.89, 18.73 |
| SDA | 4 | S8–S11 | 51.59, 21.27 |

Jim has been asked to confirm these pin-hole assignments because socket faces and perspective obscure the actual leads. The confirmed facts are counts, net ordering, spaced/staggered short strips and selected overall configuration. The table must not be treated as a precise as-built measurement until confirmed.

JST reference center approximately u=43.97, v=12.08 matches the selected photo area, replacing the earlier loose recommendation u=39.75. Final area/orientation is chosen; the exact center remains estimated. This is approximately 16 mm from the screen end and 12 mm above the lower board edge.

## Nominal component dimensions

Socket body pitch/width 2.54, individual female height 8.5 and recess dimensions remain nominal. The optional plug extension completes the measured total 25 mm; its split between female and male is not measured. Mounting-hole diameter 2.0 remains assumed. Inner PCB face stays at world X 1, outer face X -0.5; potential full stack reaches X 24.5.

Representative straight B4B-XH-A + XHP-4 envelope 12.4 x 5.75 footprint, 9.8 assembled projection, 2.50 contact pitch from [JST drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf). Actual housing dimensions and lock-facing direction are not measured. This envelope is not a drilling template. Actual connector fit to the nominal 2.54 board lattice still requires the physical part.

Assumed wire-exit probe: 8 mm straight space after the assembled housing, 9.4 x 1.9 cross section. This compares space only; it is not measured wire geometry or a specified bend radius. Complete cable route, service slack and flexible pan/tilt motion remain to be evaluated.

## Checks and interpretation

- Bare female-header bodies and selected inlet body do not overlap nearby modelled head components at the provisional positions. Selected inlet's assumed wire-exit space also clears the checked nearby parts.
- Potential 25 mm plugs at EVERY socket are a SEPARATE optional occupancy study, not a claim about which plugs Jim will install.
- At the provisional pin positions, some potential GND, 5V and SCL plug envelopes intersect the co-moving tilt receiver. `review.json` gives per-socket results. These results depend on unconfirmed photo pin registration and nominal widths/reference receiver geometry. Do not claim that Jim's reported physical fit is disproved, or that all outputs are unusable.
- Sampled new envelopes at tilt -38..+34 in 2-degree steps against pan-level yoke, tilt servo, pivot bolt, pedestal, rotor and retainer: no collisions detected. Co-moving receiver/frame are checked separately at zero tilt. This does not certify the full robot/pan/harness sweep or actual occupied-port clearance.
- Frame interior side-rail faces offer approximately 54 x 9.5 each for later recessed labels, from CAD. Any printable-holder change belongs in the canonical release script's next step, not this electronic reference helper.

## Files

- `Masthead_Accessory_PDB_PROVISIONAL.FCStd`: selected board/header/inlet reference and unchanged head context; no hypothetical Dupont plugs. Wire-exit-space object is a probe.
- `Masthead_PDB_JST_Option_A_in_head.step`: selected board/header/inlet with head context, without plug envelopes or wire probes. Primary review STEP.
- `Masthead_PDB_JST_Option_A.step`: selected populated board plus inlet only.
- `Masthead_Accessory_PDB_board_only.step`, `Masthead_Accessory_PDB_in_head.step`: headers and PCB, without inlet.
- `Masthead_Accessory_PDB_ALL_PORTS_ENVELOPES.FCStd`, `Masthead_PDB_All_Ports_Plug_Envelopes_in_head.step`: optional all-sockets-occupied clearance study; not actual wiring.
- `Board_layout_PROVISIONAL.png`: selected configuration with confirmed counts and provisional grid positions.
- `Stack_and_JST_A_3D.png`: optional worst-case plug envelopes over the board, rotated for viewing.
- `parameters_PROVISIONAL.json`, `review.json`, `file_verification.json`: source assumptions, per-socket/sampled checks and file QA.
- `superseded_comparison/`: previous B/C files, kept for history only; they do not describe this selected board.

These files represent electronics for CAD inspection, not parts to 3D print or PCB fabrication files. No G-code or slicer project included. Electrical pin order and solder buses are not specified by the mechanical model.

## Active redesign update

Jim reports physical tilt-horn collisions at5V/SCL. Do not treat this earlier selected-photo board as final. Compare cut-down-clearance-candidate (5/5/4/4, checked clear in nominal CAD) and outer-columns-q-s-candidate (user proposal, known rail/receiver intersections). Current holder geometry remains unchanged; physical acceptance pending.
