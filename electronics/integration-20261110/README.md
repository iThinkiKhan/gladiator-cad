# Gladiator electrical + mechanical integration

Revision 4, November 11, 2026, incorporates Jim's photos and body/mast colour scheme. Open **Gladiator_Electrical_Mechanical.FCStd** for the unified native assembly. [Colour key](BODY_MAST_COLOUR_KEY.md), [recorded answers](QUESTIONS_FOR_JIM.md), and [remaining details](REMAINING_QUESTIONS.md) accompany the model.

This adds the recorded electrical connections to a current V2 mechanical assembly. It is a documented reconstruction with explicit open items, not a fully traced as-built harness or fabrication release.

## Open on cad-lab

```sh
~/bin/freecad-ecad ~/projects/gladiator-cad/electronics/integration-20261110/Gladiator_Electrical_Mechanical.FCStd
```

The same package is mirrored at `X:/Projects/Gladiator/ecad-mcad-20261110/`.

In the FreeCAD tree:

- **Connections**: double-click for the 131-terminal wiring spreadsheet, including recorded wire colours and their evidence.
- **05 - Electrical modules**: select a module to see its terminal-to-net map, evidence and linked mechanical model in Properties.
- **06 - Electrical nets**: inspect each net's terminal list and module links. `OPEN_*` nets remain isolated. `5V_REGULATED` now joins the reported power feeds; `VBATT_BUCK_TAP_TBD` and `VBATT_SENSE_HEADER_TAP_TBD` record known VBATT branches whose exact takeoff positions remain unlocated.
- **07 - Cable route GUIDES**: inspect suggested power, I2C, UART, motor control, dedicated servo and local display routes. Each guide lists its nets and modules.
- **03 - Current mount-checked shell**: shell parts are initially hidden for access. Show individual parts to inspect context.
- **08 - Engineering notes**: source hashes, unresolved items and the November 9 saved mast contract.
- **Power Domains**, **Firmware Pins**, **Known Dimensions**, **Component Inventory**, **Evidence Review**, **Harness Schedule**, **Survey Questions**, **Body Mast Colour Key**, **Photo Placement**: nine audit sheets inside Engineering Notes. Survey Questions contains Jim's answers, status and remaining details.
- **09 - PDB net overlays**: four coloured connectivity lines over the selected nominal socket grid. They are electrical annotations, not physical solder or copper geometry.
- **Planned rotor repair**: replacement rotor/split ring/hardware remain hidden because Jim confirms the repair is not fitted. The visible head uses the nominal old rotor and retainer; its actual damage is not modelled.
- **10 - Photo-estimated C6 / IMU placement**: separate zero-thickness board outlines, linked to their electrical modules. Blue outline=C6; purple outline=IMU. These outline colours identify the boards, not wire functions. Positions/heights are explicitly estimated, not measured; the old combined envelope is retained hidden.

The native document is self-contained. Its electrical module/net metadata and copied mechanical solids remain available without KiCad or external Python modules.

## Included electrical artifacts

- `Gladiator_Connections.kicad_pro` / `.kicad_sch`: editable KiCad module schematic, with project-local `Gladiator.kicad_sym` and `sym-lib-table`.
- `connections.json` / `.csv`: structured logical connections and evidence, shared by the schematic and FreeCAD authoring workflow.
- `harness/`: eight WireViz diagrams covering masthead trunk, crossed UART, display SPI/reset, two servo harnesses and two driver-control harnesses. See [drawing index](WIRING_INDEX.md). The drawings show logical terminals; no factory contact order is invented.
- `Gladiator_Schematic.png` and `schematic-svg/`: schematic previews.
- `Gladiator_Connected_Assembly.png`: native assembly preview.
- `Gladiator_UpperDeck_Photo_Layout.png`: top view of photo-estimated C6 (blue) and IMU (purple) outlines beside the S3 reference.
- `Power_Path.png` / `.svg`: reported battery -> switch -> INA -> fuse -> distribution chain, VBATT motor branches, buck-to5V feed, and explicitly unlocated buck/sense-header taps.
- `electrical-validation.json`, `freecad-validation.json`, `erc.json`, `netlist.xml`, `toolchain-status.json`: verification records.
- `source/`: generators, validation and rendering scripts. `source-evidence/`: dated source snapshots, with no credentials or firmware binaries.
- `QUESTIONS_FOR_JIM.md`, `questions.json` and `questions.csv`: 13 prioritized questions, why each matters, and suggested answer formats.
- `power-domains.csv`, `firmware-pins.csv`, `known-dimensions.csv`, `component-inventory.csv`, `evidence-review.csv`, `harness-schedule.csv`: the native audit sheets in portable form.

The schematic symbols represent complete modules and use logical signal names as terminal IDs. They deliberately have no PCB footprints. This is a system wiring schematic, not a design for replacing the hand-soldered perfboard with a manufactured PCB. StepUp is installed and its existing synthetic import/round-trip validation passes; the selected PDB here uses its existing native mechanical model. No new PCB/StepUp round trip is claimed for this assembly.

## What the assembly contains

The current V2 mast replaces historical V1 head geometry. The nominal old rotor/retainer is visible because Jim confirms the repair has not been fitted; the new split-retainer/M2-nut parts remain hidden as planned repairs. The selected 60 x 40 x 1.5 mm PDB and 5/5/4/4 banks replace its blank board placeholder. Chassis/driver/track/battery/INA/switch/speaker references and corrected shell come from the mount-checked Round 5 native assembly; the upper deck is the fit-confirmed v4.1 native solid. Historical shell head/decorations are not transplanted onto the V2 head.

Imported solids retain their source volumes. The latest v4 camera tray/cover is positioned by a recorded rigid transform that matches every rounded0.0001mm vertex and the volume of its107-solid CAM reference to the existing assembly CAM reference. No camera clips or plug-stops are installed. Other imported solids keep source coordinates. C6 and body IMU now have individual zero-thickness outlines with photo-estimated placement: C6 USB rearward; IMU forward/outboard with header inward. C6 nominal17.8x21mm is from [Seeed](https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/); IMU15x26mm and breadboard35.5x46.3x9.3mm are prior project measurements. XYZ/height and contact locations remain unmeasured. Motors, radar, fuse, monitoring header, buck and antenna have logical entries where no separately surveyed current solid is established.

November 9 build photos are archived with provenance; Jim confirms no changes to that photographed build. They show the masthead board/harness and INA header order GND/SCL/SDA/VCC in a component-side, header-left view. Apparent wire colours are brown/green/blue/orange; appearance does not trace hidden wire destinations. Jim confirms no audio is connected, LiDAR works, the reverse fault is repaired, and C6 is the only board with an external antenna. The optional speaker envelope stays hidden.

Jim now confirms the present switch/INA/fuse/distribution series chain, VBATT motor branches, a buck path to5V, and5V power feeds. The schematic connects those functional paths, adds F1 fuse and J7 monitoring-header entries, and records ferrules adapted to jumper leads for monitoring VBATT/GND. Exact buck takeoff, sense-header location, fuse/buck ratings and physical contacts remain unassigned. Dedicated servo leads use the5V power domain. General everything-at5V wording is not interpreted as a change to known CAM3V3/reset or proof of I2C signal levels. The internal camera/LED/RF/USB inventory does not invent FPC cavity numbering.

Frame: +X right, +Y toward the mast/front, +Z up, origin at the rear-left lower-deck corner. The head retains the V2 release's construction pose. It is **not** a measured neutral position or a conversion of saved PWM values into angles.

## Physical details still needed

See [remaining details](REMAINING_QUESTIONS.md): buck/fuse ratings and tap positions; physical contacts/socket occupancy; cable dimensions, exact white/purple signal allocation and radar installation. C6/IMU photos have been received; only metric pose/contact refinement remains. Jim clarified5V means power feeds only; SDA/SCL remain unmeasured. Rotor motion questions are deferred until repair. Known power sequence, wire groups, C6 antenna ownership, audio disconnected state, LiDAR operation, repaired reverse fault and clip-free latest holder do not need to be answered again.

Route lines are schematic centerline guides with module-level anchors. They are not actual contacts, sized cables, cut lengths, tested motion envelopes or collision-cleared harnesses. Power routes do not establish current ratings or regulation. Ground-black was retained from the earlier plan and is not independently reconfirmed.

## Validation

The FreeCAD file was saved, closed and reopened. Copied mechanical/reference shapes retain their source volumes. Solid validity, 27 module records, 131 terminals, guide geometry, nine audit/answer sheets and embedded registry checks pass. C6/IMU module links target the separate outlines, which are verified to have no fabrication solids. Camera registration is verified against identical reference geometry. Proposed repairs stay hidden and no camera clips are present. Source CAD hashes remain unchanged.

KiCad exported the schematic and netlist. All **40 nets** match the registry exactly. ERC reports **0 errors and 8 warnings**, retained isolated labels for the bench jumper, unassigned switch contact, disconnected audio and unresolved radar terminals. Targeted checks cover the series power chain,5V feeds, distinct unlocated taps, display DC2/RES3V3, UART, motor enables and no VBATT on the masthead connector. Passive symbols cannot verify internal circuitry, electrical ratings or physical acceptance.

No live robot commands, firmware changes, printer files, slicing or G-code were involved. The original CAD files and other in-progress work were preserved.

## Rebuild on cad-lab

From `/home/buralien/projects/gladiator-cad/electronics/integration-20261110/`:

```sh
python3 source/rebuild_all.py
```

The recorded module definitions live in `source/build_electrical.py`; it generates the registry, schematic and CSV. `source/build_audit.py` owns the questionnaire, audit tables and additional harness definitions; `source/build_freecad.py` consumes those datasets. Edit the definitions to regenerate both sides together. Manual edits in KiCad or the FreeCAD spreadsheet are not automatically synchronized back into the generator; preserve those changes before rebuilding, including answers entered into Survey Questions. Existing mechanical sources are read only. The initial package is backed up on cad-lab under `~/backups/gladiator-ecad-before-refinement-*`.

KiCad file syntax reference: [official schematic format](https://dev-docs.kicad.org/en/file-formats/sexpr-schematic/).
