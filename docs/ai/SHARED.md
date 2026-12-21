# Shared Project State

## Printer safety

See `../safety/PRINTER.md` for authoritative requirements.

This file contains concise project state useful across AI assistants.

## cad-lab Incoming

Jim reserves `~/3D-Printer/Incoming/` for files he is about to print. Keep concept models, previews, and CAD review packages under the Gladiator project. Put models in Incoming when Jim identifies that revision as ready to print or asks for delivery there.

## Sources of truth

Use the repository's engineering documentation and measurements for detailed
technical facts, including:

- ../GLADIATOR_DESIGN.md
- ../components.md
- ../deck-v2.md
- ../upper-structure.md
- ../print-plan.md
- ../../measurements/chassis.md
- ../../measurements/components.md
- ../../measurements/mast-head.md
- ../../measurements/printer-calibration.md

Do not copy large sections of those files here. This is a map and current-state
summary, not a second documentation tree.

## Current shared state

2026-10-09 — **Mast is FRONT**, per Jim. Current frame +Y forward, +X right,
+Z up; origin rear-left. Low X LEFT, high X RIGHT. No geometry or wiring move.
See ../ORIENTATION.md before interpreting older front/rear or left/right notes.
Firmware swaps logical tracks and reverses both polarities; native CAD carries
the same frame. Head master faces +Y at legacy pan180 (a travel endpoint, not
a centered servo home). Historical aliases and print plates stay unchanged.

Agents should add concise, verified current state as work proceeds.

## Current measured head prototype — 2026-10-05

cad/head/v05-sensor-mounts/README.md: reviewed v04 mechanics with corrected tilt screw
roof/passage,42x27.5 ToF and22x30 radar on removable frames. CAD/meshes/plates validated;
canonical v04 Plates1–4 plus sensor Plate5 delivered. Measurement provenance in
measurements/mast-head.md; remaining physical/harness work in HANDOFF.md.


2026-10-22 — Current Round 5 M2 heat-set bore: **2.8 mm**, accepted by Jim from his coupon. Current derivative: `cad/v2/enclosure/round5-calibrated-28-20261022/`. Stronger inset v2 reprint and silk remain; tablets/red shields/crest completed. See current HANDOFF and printer-calibration.md.

2026-10-22 — Current shell/CAD release:mount-checked-release/DELIVERY under calibrated derivative. Hood9h39m04,combined panels7h00m34;two speaker M2 pockets corrected (15 current M2 total),rail clearance follows saved splay;6xM3x20, speakerM2x6 with hood off. Antenna access and22 support-free fastener paths pass. Neo SAFE/SD colour rules retained. See HANDOFF/agent note.

2026-11-03 - **Current head: `cad/head/v2-mast-20261028/release/`**, one script `scripts/build_head_v2_release.py` (steps 1-10: balance/tensioner, pan-lead path, SOLID tube, yoke taper, screen-frame side board; step 7 = v06 frame + 4 M2 pockets for a 40 x 60 board; steps 8-10 (2026-11-04) = 12.75 x 23.8 servo openings in carriage and yoke, yoke ear plate 8 mm). Patch folders (balance-tensioner, pcb-floor, solid-tube, yoke-taper, side-window-pcb) are superseded; the slotted tube is superseded. v1 head disassembled; v2 assembly and fit test in progress. Pan stack is rotor -> Pan_Retainer -> pedestal (the retainer is required: the spindle post stands 3.1 mm over the rotor). Pedestal seat resolved 2026-11-03 (retainer found); pan stack fitted and turns freely. The v1 neck spindle post is broken; the damaged rotor stays for now. The collar sits about 1 mm high on the mast (bolt hole being drilled). Fastener rule for final parts: DECISIONS 2026-11-03. See STATUS.md.

2026-11-06 — Masthead PDB final photo configuration selected: GND11/5V10, SCL4 nearer power and SDA4 nearer edge; straight XH in separate gap. Exact grid registration pending. See STATUS and reference/masthead-power-board-20261106.

2026-11-06 — Jim selected cut-down PDB5/5/4/4 for assembly: B4-F4 GND,B11-F11 5V,N10-Q10 SCL,S8-S11 SDA. Native GUI-ready files in release/power-board-selected. Finished-board fit pending; see STATUS.

2026-11-06 — Wiring plan extends second-deck breadboard SDA/SCL as four rows each with two empty rows between, from Jim's Extend SDA SCL Rows chat. Historical proposal, superseded by the assembly report below. Screen and SEN0628 supplies confirmed5V. Actual SDA/SCL levels unmeasured; no pull-ups added. See ../masthead-pdb-wiring.md.

2026-11-06 — Current as-reported wiring: connector facing down, left-to-right5V/GND/SCL/SDA;5V yellow, SCL green, SDA blue, red reserved VBATT. Masthead board and primary PDB hookup finished; top-deck buses assembled with ONE empty buffer row (C6 obstruction). Cable/tests not reported complete. Previous pin-order/colour/two-row-gap drawings superseded. See ../masthead-pdb-wiring.md.

2026-11-10 — Unified electrical/mechanical native review and KiCad/WireViz package: `electronics/integration-20261110/`. Engineering pointer: `docs/ELECTRICAL_INTEGRATION.md`. 24 modules / 49 nets / 120 terminals; unresolved supply/contact/cable details remain explicit. Original mechanical sources preserved.

2026-11-10 — Electrical integration revision2: Revision2: 25 module records / 53 nets / 124 logical terminals; 13 unmeasured route guides, four nominal PDB net overlays, seven audit spreadsheets, eight WireViz drawings and13 prioritized questions. Native reload/solid/source-volume checks and exact KiCad netlist comparison pass. ERC0errors / 25intentionally open-terminal warnings. Questions and current reference in `docs/ELECTRICAL_INTEGRATION.md`.

2026-11-10 — Electrical integration revision3 / Jim answers: Revision3: 27 module records / 40 nets / 131 logical terminals; 13 unmeasured route guides, four nominal PDB net overlays, seven audit spreadsheets, eight WireViz drawings, power-path drawing and13 questions with Jim's answers. Native reload/solid/source-volume checks and exact KiCad netlist comparison pass. ERC0errors / 8intentionally open-terminal warnings. Series chain switch/INA/fuse/distro confirmed;VBATT motors + buck5V. Rotor unrepaired; proposed repair hidden; latest case without clips. Reverse repaired; audio disconnected; LiDAR working; C6-only antenna. Current reference: `docs/ELECTRICAL_INTEGRATION.md`.

2026-11-11 — Electrical integration revision4: body/mast colour groups confirmed; camera-to-display signals excluded, power/GND included. C6/IMU photos received; separate zero-thickness outlines use estimated poses. Exact TX/RX colour allocation, contacts, height and cable dimensions remain unknown. See docs/ELECTRICAL_INTEGRATION.md.

2026-11-23 - Revision5: 27 source modules / 40 nets / 131 canonical terminals, 29 proposed distribution contacts, 72 external conductors + 25 internal bridges, 23 logical internal bus equivalences. Component/assembly placement and contact offsets drive native wire recomputation. 117/220mm stock includes connectors;220 only top/bottom deck, mixed genders unassigned; mast custom. Source geometry, logical graph, KiCad netlist, saved-file reopening and component/mast/stock edit tests pass. Current reference: docs/ELECTRICAL_INTEGRATION.md. Jim confirms neck/rotor fitted; motor and rear-head pass-through routing corrections included. Contact survey/custom lengths still open.

2026-11-23 - Assembly revision6 / electrical registry5: 27 source modules / 40 nets / 131 canonical terminals, 29 proposed distribution contacts, 72 external conductors + 25 internal bridges, 23 logical internal bus equivalences. Component/assembly placement and contact offsets drive native wire recomputation. 117/220mm stock includes connectors;220 only top/bottom deck, mixed genders unassigned; mast custom. Source geometry, logical graph, KiCad netlist, saved-file reopening and component/mast/stock edit tests pass. Added169 native mounting coordinate systems:58 interfaces with documented roles and111 source-CAD bore axes. Six hood inserts use the current installed rail transforms and match the Oct22 bore/access audit. Rail/deck/chassis datums, peg/slot patterns, switch shelf and head bores are now directly reusable. Current-source geometry audit and rail-datum movement checks pass. See MECHANICAL_HARDPOINTS.md in the package. Current reference: docs/ELECTRICAL_INTEGRATION.md. Jim confirms neck/rotor fitted; motor and rear-head pass-through routing corrections included. Contact survey/custom lengths still open.

2026-11-30 - Claude: charging cassette v2 (cad/battery-cassette/charge-cassette-v2-20261130; Incoming/Gladiator_Charge_Cassette_v2) and ECAD rev6 electronics/redesign-20261130-charging (U11 BMS, U12 USB-C charger, J8 XT30, J9 balance; BT1 minus -> CELL_NEG, robot GND = BMS P-). redesign-20261123 left unchanged. BMS thickness assumed 5 mm.
