# Gladiator wiring redesign, revision 6: charging cassette (30 November 2026, Claude)

Built from `electronics/redesign-20261123` (left unchanged) by adding the under-deck charging cassette.
Jim, 2026-11-30: "use ecad to integrate wiring". Rebuild: `python3 source/rebuild_all.py` (finish_package.py is not
run; it rewrites the shared docs for the 11-23 release).

**Summary:** 31 modules, 45 nets, 151 terminals, 112 conductors.
KiCad ERC: 0 errors, 9 warnings. The warnings are all isolated OPEN_* terminals; the
new one is the charger's USB-C input. All six validation files pass.

**What rev6 adds (see `Charging_Wiring_rev6.png`):**
- U11 AITIAO 4S 40A BMS
- U12 DWEII USB-C charger, with its own port facing forward
- J8 XT30: B- in, P- out
- J9 JST-XH 5P balance plug
- 18 conductors W121-W136, plus the GND bus lead W089

**Net changes:**
- BT1.MINUS moves from GND to CELL_NEG, so the cell negative only goes to the BMS.
- Robot GND is now the BMS P- output: the GND bus is fed from J8.P_MINUS, which replaces the old BT1 return.
- New nets CELL_TAP_1/2/3: balance leads from the holder's cell links.
- The charger is on VBATT_RAW, before the switch. Checked by `rev6_charger_on_pack_side_of_switch`.

**Update 2026-12-06 (cassette v4):** Jim: "lets scrap the charger fin idea. Its no problem to plug the cable in
underneath the chassie". The cassette parts now come from `source-evidence/CHARGE_CASSETTE_V4_20261206.FCStd`
(`cad/battery-cassette/charge-cassette-v4-20261206`): the charger lies flat in a pod beside the BMS box, port forward.
Wiring is unchanged. The notes below describe v3 (5 December) and v2 (30 November).

**Update 2026-12-05 (cassette v3):** the cassette parts now come from
`source-evidence/CHARGE_CASSETTE_V3_20261205.FCStd` (`cad/battery-cassette/charge-cassette-v3-20261205`), sized to
the received BMS (60 x 45 x 3.2, pads on both short ends) and charger (38.5 x 18 x 4.09). Wiring is unchanged.
The 'v2' geometry and 'Not measured' notes just below describe the 30 November release.

**Geometry:**
- Cassette v4 parts are in the model as `Cassette_Tray`, `Cassette_Lid`, `Ref_BMS_U11` and `Ref_Charger_U12`.
  Source: `source-evidence/CHARGE_CASSETTE_V2_20261130.FCStd`, a copy of `cad/battery-cassette/charge-cassette-v2-20261130`.
- J8/J9 sit at proposed datums above the lead windows (Y 98).

**Not measured:** lead lengths and gauges, BMS pad positions, where J8/J9 really go.

---

# Gladiator editable wiring redesign — 23 November 2026

Open **Gladiator_Redesign.FCStd** in FreeCAD. It contains the movable component assembly, 131 recorded electrical terminals, 29 explicitly proposed distribution contacts, and 97 individual conductor/bridge objects. Another 23 graph connections represent internal bus equivalences; these deliberately have no invented wire geometry. All 40 recorded nets are retained, including eight isolated terminals. Radar is not installed; audio is disconnected.

This is a complete **module-level electrical design graph** and an editable harness layout. It is not yet a fully surveyed physical replica. Factory contact coordinates, socket occupancy, individual lead genders and custom lengths remain unknown. Their proposed allocations and nominal envelopes are marked in the document. Mechanical parts are copied reference solids arranged in movable assemblies; the original mechanical generator history remains in the cad-lab repository.

Assembly revision6 adds **169 native mechanical attachment datums**: 58 interfaces with documented roles and111 additional source-CAD bore axes. [Hard-point guide](MECHANICAL_HARDPOINTS.md), [mounting map](Gladiator_Mechanical_Hardpoints.png), and `mechanical-interfaces.json` contain coordinates, bore directions, sizes and evidence. Six rail/hood inserts, deck retention, peg/slot patterns, switch shelf, rail feet, chassis holes and current head bores are exposed. Rail/deck assemblies and their datums move together; the original source solids stay unchanged. The electrical registry remains revision5 because its topology did not change.

## What changed

- Body Dupont stock is 117 mm or 220 mm **including both connectors**. End genders are mixed, so each lead starts with `Unknown` ends. The design assigns 220 mm only across the top/bottom body decks, 117 mm within a body deck. These are proposed per-lead stock allocations, not traced installed lead IDs.
- Mast wires are custom. High-current power/motor leads and coax are separate families. `InstalledMeasuredLength=0` means unknown. A custom wire's calculated design length is a routing candidate, not a measured cut length.
- The left motor connection is at the front (+Y in this assembly). The right motor's custom extended leads route through the power bay to the back. Contact positions, joins and guide coordinates remain unmeasured.
- A rear head pass-through datum records that **wires only** fit through the mounting-plate opening behind the camera/display. Camera/display wire guides use that editable datum. The marker is not a surveyed aperture boundary; connector bodies stay at their component endpoints.
- The stronger step 13 neck and repaired M2 rotor/split ring are fitted, per Jim. Their six corresponding current release shapes replace the old reference parts. The latest camera holder remains without clips.
- The frozen current firmware snapshot records I2C 100 kHz and mast contract revision 14. The CAD construction pose is not a measured servo neutral or cable-safe motion envelope.

## Edit the design

1. Expand **01 – Movable mechanical/component assemblies**. Select a `Component_*` part and edit its **Placement** to relocate or rotate a board/device. Move `Mast_Fixed`, `Pan_Assembly` or `Tilt_Assembly` to change a whole assembly. Recompute updates linked contacts and wires.
2. Expand **02 – Editable local mating-tip planning anchors**. A `Port_*` object's **LocalPosition** is its contact's position relative to its component. Most current positions are symbolic fan-outs. Replace these with measured coordinates before judging a physical fit. Record the actual header/socket/hole in **PhysicalContact** and set **ContactVerified** after tracing it. The native Physical Contact Survey sheet links to that contact label. Show individual port markers with Space if useful.
3. Select a `Wxxx` conductor under **03**. **FromPort**, **ToPort** and **Net** define its endpoints. Edit **LengthClass**, end types, connector advances/width and insulation OD in Properties. Connector advances consume part of the overall 117/220 mm stock length.
4. **Waypoints** are editable spline control guides in **RouteFrame** coordinates. They shape the route; they are not guaranteed obstacle-clear passage points. **SlackDirection** chooses the service-loop side. With no guides, the wire uses a circular service loop with tangent connector envelopes. Real connector exit orientation is not yet surveyed; current envelopes follow the generated route.
5. Read **DesignStatus**, **MinimumRouteLength**, **ReachMargin**, **PathLength** and **SampledBendRadius**. A lead that cannot reach turns red and says `TOO SHORT`; the selected stock length stays fixed. Negative reach margin reports the shortfall. `BEND REVIEW` compares sampled curvature with an editable study threshold. It does not certify an actual cable's bend limit.
6. Double-click **Wire mapping – every graph connection**. Its calculated length/status cells link to the live conductor properties. The CSV/JSON exports are snapshots of the delivered layout.

Save normally as a new `.FCStd` when designing a variant. The native document retains your edits. **Do not rebuild over an edited file.** To retain changes through the generator, select the **Gladiator Harness** workbench and use **Export design snapshot**. Save as `design-overrides.json` beside the source package, then rebuild. The snapshot includes assembly/component placements, contact offsets, endpoints, stock classes, end types, dimensions and route guides. Restore is also available in that workbench.

The tiny project runtime in `runtime/GladiatorHarness/` is required for recomputing the FeaturePython wires after reopening. It is installed on cad-lab in FreeCAD's user Mod directory. A new FreeCAD session loads it automatically. In an already-running session, run `Open_Redesign.FCMacro` using Macro → Macros when you are ready. On another computer, copy the `GladiatorHarness` directory into that computer's FreeCAD user `Mod` directory and restart FreeCAD. Saved shape geometry remains viewable without the runtime, but editable behavior requires it.

## Evidence and remaining accuracy

[Questions for Jim](QUESTIONS_FOR_JIM.md) contains the remaining measurements. [User evidence](source-evidence/JIM_ANSWERS_20261123.json) records the new answers; previous evidence remains frozen in the November 11 baseline. `physical-contact-survey.json` lists all 131 recorded terminals with their coordinate qualifications. No factory cavity numbering is invented.

Body/mast colours: green SCL, blue SDA; white/purple UART and driver controls; orange/yellow 5V; grey/brown/black ground. Individual shades within those groups are not traced; display colours are representative. Camera-to-display signal colours retain the recorded local SPI exception, while their power/GND follow the general scheme. A 5V power feed is not evidence of SDA/SCL voltage; those remain unmeasured. Known S3-to-IMU 3V3 and CAM-to-display 3V3 reset wiring remain recorded separately.

Buck takeoff and VBATT monitoring-header tap stay on distinct unresolved nets. The graph does not silently connect either to a guessed side of the fuse/shunt. Fuse/buck ratings, connector current ratings, collisions, exact routing inside the mast and the complete moving cable envelope still require physical information.

## Files and rebuilding

- `Gladiator_Redesign.FCStd`, `Gladiator_Redesign_Wiring.png`: editable assembly and preview.
- `wiring-design.json`, `connections.json`, `wire-mapping.csv` / `.json`, `design-snapshot.json`: design graph, canonical registry, delivered schedule and editable snapshot.
- `Gladiator_Connections.kicad_sch` / `.kicad_pro`, project-local symbols and `netlist.xml`: matching editable module schematic. Logical terminal IDs have no fabricated footprint/pin-order mapping.
- `build-validation.json`, `redesign-validation.json`, `electrical-validation.json`, `erc.json`: geometry, graph/persistence/edit tests and exact KiCad membership checks. Eight isolated-label warnings are intentional open terminals.
- `source-evidence/`: frozen baseline/current head geometry, firmware and user evidence. Original source files are unchanged.
- `source/rebuild_all.py`: run with Python 3 on cad-lab. It installs only this project's runtime, rebuilds the plan/schematic/native model and runs the checks. Normal editing does not require rebuilding.

The design contains 20 proposed short Duponts, 11 proposed long Duponts, 24 custom mast segments, 16 custom power/motor segments, one RF/coax segment and 25 internal bridges. These are design schedule counts, **not a verified installed inventory or purchase list**. No live robot, firmware, slicer or printer operations are part of this package.
