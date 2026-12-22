# Claude Notes

Claude-owned durable observations and handoff notes.

## Master file conventions worth knowing (2026-09-27)

- Many parts that sit on the upper deck are **not** spreadsheet-driven in Z: `AntennaPost`,
  `DriverMountLeft`, `DriverBoardLeft`, `WireSlotTool`, `DrvFootReliefTool` and the `DrvV5_*`
  group. Since 2026-09-27 their `Placement.Base.z` is bound to
  `rail_top_z - upper_drawn_rail_top` (48), so they follow the rails. Same idea for the imported
  head candidate and `MastIndexFlatTool`, via `mast_top_z - head_drawn_mast_top` (120).
- Rail sketches `RailGroove`, `RailFootWells`, `RailTabs`, `RailMountSlots` and the haunch
  vertices of `RailOuterProfile` carry hard-coded geometry. `scripts/apply_first_build_fixes.py`
  rewrites them; changing `rail_soffit_z` etc. alone will not move them.
- Order matters when lifting the deck: move `WireSlotTool` **before** the first recompute, or
  `WireSlotEase` (edge-indexed chamfer) loses its edge links in between.
- The front-foot screw is driven through the open inboard side of the well; the Ø6 shafts from
  the rail top are blocked by the 2 mm raceway floor.

## Print hand-off location (2026-09-30)

`~/Desktop/3D-Printer-Incoming` is a symlink to `~/3D-Printer/Incoming`, and it now holds one
subfolder per project (e.g. `Petey/`). Gladiator files go in `~/3D-Printer/Incoming/Gladiator/`.
Jim cleared the old plates out of the incoming folder and out of `cad/print-ready/` (those
deletions are his, uncommitted; leave them). OctoPrint prints come off the SD card.

## Uncommitted work found in the master (2026-09-27)

`Gladiator_Master.FCStd` had been modified on 2026-09-21 15:49 and never committed: extra head
carrier envelopes (e.g. `GH44_Camera_Carrier`, `ESP32_CAM_Envelope`) in `HeadCandidate_v01`.
It was preserved and went into the 2026-09-27 build-2 commit along with the rail/mast changes.

## ESP32-CAM case v1 for the head carrier (2026-10-13)

Jim swapped the SEN0610 presence sensor for an AI-Thinker ESP32-CAM and supplied reference/esp32-cam/ESP3-CAM.STEP
(board 27 x 40 x 1.0, lens centre 11.4 from the SD end, SD slot on the lens face at the same end; header pins 9 mm behind).
Built cad/head/esp32-cam-case-v4/ (v1-v3 superseded and removed before printing) (tray + lid, README, validation.json, scripts/build_esp32_cam_case_v4.py): replaces the
radar frame (same three M2 pilots), board portrait SD-end up at x 26.5, 5V/GND Dupont jumpers leave by a notch in the
ToF-side wall toward the carrier cable slot. All overlap, access, FOV and 451-pose sweep checks pass; STLs are queued in
~/3D-Printer/Incoming/Gladiator/. **Not printed.** Verify on the real board: PCB thickness (pads/posts assume 1.0), Dupont housing
length (14 mm modelled), lens offset. HANDOFF.md/SHARED.md were being edited by another agent, so they were left alone.
The case front reaches global Y 18.7 and overhangs the carrier top/bottom by up to 6 mm (tray bottom edge is bevelled so
+25 deg tilt clears the yoke base plate). The enclosure concept (Codex 2026-10-13) models the radar frame, not this case.

Jim calipers on the real ESP32-CAM (2026-10-13): PCB 0.8 (STEP 1.0); PCB + ESP32 module at thickest 6.2 (STEP about 4.6);
PCB + microSD holder 4.4 (STEP 3.2). Camera lens height and barrel size NOT yet measured; Jim says they stick out
considerably more than the STEP. Case v1 lid inner face is 9.6 above the PCB back, so v1 must not be printed
until the lens height is known and the case is rebuilt (PCB_T -> 0.8, lid depth from the real lens).

Update 2026-10-13: Jim clarified his caliper values are all from the bare PCB back: camera square top 6.75 (it rests on the
SD holder, top 4.4), lens tip 9.4, lens a 7 mm circle. v2 uses them: lid inner 7.3, lid face 9.3, lens through a 9 mm hole,
PCB_T 0.8. Case depth is now 34 mm and the lens tip stays 5.5 ahead of the ToF. All checks pass. Still not printed.
Pins soldered / Dupont length remain assumptions (14 mm housing, 9 mm pins, 5 mm bend).

Update 2026-10-13 (independent review): v3 adds an SD finger recess and review probes (shank vs carrier, jumper path, card sweep, 1-degree
tilt sweep); mesh-level booleans and an overhang analysis agree with the CAD checks. Orca plate ORCA-D (tray + lid, no supports,
1 h 45 m, 20 g) built by scripts/build_esp32_cam_orca_plate.py and queued in ~/3D-Printer/Incoming/Gladiator/ with START_HERE_esp32-cam-case.txt.
Not printed. Dupont length / pins soldered / lens offset still unverified on the real board.

## Enclosure v2 lessons (2026-10-13)

- FreeCAD 1.0 `freecadcmd`: booleans on shapes that carry element maps can SEGFAULT or return Null shapes. Round-trip through BREP
  (`Part.Shape().importBrepFromString(s.exportBrepToString())`) after each boolean. A script that raises is re-run once by the host, so its log appears twice.
  `makeOffsetShape(-0.4)` erosion fails on these shells, so there is no thin-wall probe yet.
- Removal sweeps must run at 1 mm steps. A 3 mm sweep passed a roof tab that actually caught on its recess wall for the first millimetre.
- Anything above the upper-deck edge (lips) collides with the S3 bosses and the breadboard when the hood slides back, so the weight rests on skids on the aluminium deck.
- A lap across the flared flank acts as a wedge and locks the panels. Keep laps on flat roof surfaces and make flank seams plain butts.
- The front panels are threaded onto the driver boards by their heatsink apertures: removal is only along the board normal (45 degrees outboard and up), and the head
  neck's left servo arm limits the left panel to about 23 mm on that line. Revisit with the neck design before changing the apertures.
- Evidence and limits: cad/enclosure/v2-20261013/validation.json and removal-sweeps.json.

Update 2026-10-13 (v4): Jim needs all 16 header pins and found the case too deep. He chose straight pins with side slots (not bent pins).
v4: wire slots in both long walls (two per wall, 0.8 mm strut), bend room 5 -> 3 mm (case about 2 mm shallower, ~32 mm deep), 16 wire probes
clear. Depth is dominated by header pin + Dupont housing (14 mm assumed): bending the pins 90 deg outward would save about 14 mm, offered to Jim,
declined for now. Plate ORCA-D v4 (1 h 40 m, 18.9 g, no supports) in ~/3D-Printer/Incoming/Gladiator/. Not printed.
- SMA/antenna mounts (Jim, 2026-10-14): never sink the connector in a pocket. The old pylon's round O11 x 4 pocket could not hold the flange and left no room for fingers or
  a spanner. Use a 2.0 mm flat land, an open flat zone of r11 on both faces, and ribs that start outside it. In FreeCAD, `Shape.rotate(.., Y axis, ang)` carries +X to
  (cos, 0, -sin): check which way a rotated rib points before trusting it (a section plot caught mine pointing up and clipped away).
- Rails/shell build order matters: build_rails_v3.py reads the Codex concept FCStd (untouched source of the chassis references); build_enclosure_v2.py then reads cad/rails/v3-20261014/ for the rails.
  The sweep caught the switch arm (2.5 mm proud of the rail face) blocking the hood's standoffs at 28 mm; keep anything fixed to the frame flush with the rail outer faces.
- Never `pkill -f` a pattern that appears in your own ssh command line; use `pkill -f "[p]attern"`.

## Arch rails lessons (2026-10-15)

- Put the inner faces of a rail pair on one plane (X18 left, X61 right) so the part prints flat on that face and the arch needs no supports; bosses and pads stay on the other side.
- The arch must not cross a socket or insert bore: keep peg sockets on the band centreline (X14) with 2.2 mm side walls, and give inserts a boss rather than cutting the band.
- Rough frame estimates need numpy: it exists on cad-lab (python3) but not in the Windows Python used locally.
- When one script reads another's FCStd (rails -> switch box -> shell), run them in that order; the shell script reads cad/rails/v4-20261015/ and cad/switch-enclosure/v1-20261015/.
- Front-panel anchors: anything fixed to a front panel and reaching the rails crosses the space under the deck and the driver wedge, so it traps the panel on its forced 45 degree pull-out. Anchor the front panels
  to the hood (roof tabs) and keep rail hard points on the hood side, or redesign the apertures first. Always re-run verify_enclosure_v2.py after adding a boss.
- To keep pads from overhanging air, fill the pad box and subtract the space under the arch (the 'void'); that gives a fan above the extrados without ever intruding under the arch.

## Aperture sweeps and glass-bed lessons (2026-10-15)

- A heatsink/board aperture cut as a plain offset of the board outline only works while no shell material lies in the board's path as the panel is pulled along its normal. If a board pierces a roof or shoulder at an angle,
  cut the aperture as the outline swept along -n for the whole pull (build_enclosure_v2.py `sweep`). Moving the boards 5 mm out (20 mm standoffs) exposed this; the sweep found it at 2 mm.
- Parts that print top-up with their underside on the glass cannot carry pegs underneath: put the pegs on the mating part and give the plate through slots with chamfered underside openings.
- The deck v3 is a Boolean edit of the master deck BREP (fill, slot, chamfer): no PartDesign recompute needed, the master is untouched.

## Masthead v2 checks worth repeating (2026-11-03)

- Print hand-offs now go in one folder per batch, `~/3D-Printer/Incoming/<Project>_<Batch>_<date>/`. The
  `Incoming/Gladiator/` folder named in the 2026-09-30 note above no longer exists.
- The release build's equivalence check (`vs_v2_stl`) compares bounding-box size and volume only; a 180 degree flip passes it.
  When checking print orientation, compare up- and down-facing flat z levels against the stated orientation
  (that is how the upside-down 06_Pan_Drive_Pulley was found).
- Pan stack, unchanged v04 -> v2: rotor (Z 121-144) -> Pan_Retainer (144-147) -> pedestal base (147-150); spindle post top
  147.1 with the circlip at 144.2-145.4; pedestal underside pocket r13 x 2.0. There is no separate spindle part in any version.

## Screen frame side-board pockets, release step 11 (2026-11-04)

- Jim's note "the heat set holes are about 1.5mm too far apart. Bring each in by .75" first read as the camera case v4 inserts; he corrected it to the screen
  frame pockets for the side (power distro) board, then chose "Along the 60 mm length". Step 11 rebuilds the frame
  from F06 with the pockets moved; asserts the pockets are fully in v06 plastic and the old ones are filled.
- Full release build passed (motion sweep included). Old STL moved to release/superseded_step7_pockets_56/ and, in
  Incoming, to Gladiator_Masthead_v2_20261031/superseded_20261104_pockets56/. Not printed yet.


## Pan stack clamp, release step 12 (2026-11-09)

- Room around the rotor (v2 release, world Z): neck arm r 22.5 at Z 151-163 in the 195-255 deg sector (servo side), pad r 25.5
  at Z 163-166, carriage r 26.0 at C 38 up to Z 167.7, SG90 ears r 27.2 above Z 168. Drive pulley bottom Z 181, 1 mm over the
  pedestal base; its near edge is at r = C - 20.34 from the pan axis, so anything on the base top sweeping r > 17.7 hits it at C 38.
- The yoke floor covers the 225/315 screw heads (not 45/135); a 2.5 key passes through the yoke's old r18.8 hole / opening.
- `shape.common(cylinder.cut(cylinder))` band slices segfaulted cad-lab FreeCAD late in the release build (after many booleans);
  the same call in a fresh probe works. Keep such reports in separate probe scripts.

- Step 12 rev 2 (2026-11-09): Jim wants the pedestal (yoke bolted to it) never replaced for rotor/ring work. The post is hollow
  (r 6) and the head wires run up it, so rotor and one-piece ring encircle them; the ring is split so it can leave sideways.
- The M2 heads at r 18.8 on the pedestal base sit in the 1.0 mm gap under the drive pulley horn plate (r 20.34): any head over
  1.0 mm tall hits it below C 41.5. This was true of the original screws too; nobody had modelled them.
- Above the drive pulley nothing moving was found within 60 mm by a quick probe (pan -20..180, tilt 0); not trusted yet (the
  pedestal top plate should have shown): re-check before designing option D.



## Neck reprint, release step 13 (2026-11-13)

- The neck's collar is split (2 mm, world -Y, Z 112-142) and has a bolt head on the -X lug (Z 118-127), wingnut on +X: any rib or boss that roots on the collar below Z 142 must not bridge the split (touch one lip only) or hit the bolt head. The arm direction (225 deg) puts the two ribs right on those two zones; the notches are in step 13.
- Rib depth at the collar is what buys stiffness: root at Z 119 gave 1.2 mm belt loss at 50 N, root at Z 131 gave 5.3 mm, old neck 10.4 mm (voxel FE, rigid tube).
- A distance check between the neck and the tube is 0 by design (the tube top touches the 1 mm ceiling plate at Z 150): measure it on the part below Z 149.9 (key gap 0.10 is the closest approach).
- Quoting shell: write long Python/FreeCAD patches to a local file and scp them; single quotes inside an ssh '...' heredoc break.
- The post root (1 mm bridged plate over the bore, bearing seat at Z 151 above it, tube top at Z 150 below it) cannot be thickened without moving the stack or shortening the tube: say so instead of promising a stronger spindle.
- Quick build (`--quick`) takes about 5 min up to step 13; the full build adds the motion sweep.

- 2026-11-14 Jim: "Change the rule to allow painting supports, and paint them. It gives us more control, and you are more precise than I". Rule changed in global CLAUDE.md and docs/safety/PRINTER.md (painted supports allowed in an agent 3MF; it must still carry only his presets and pass the guard).
  Delivered ~/3D-Printer/Incoming/Gladiator_Neck_Stiff_20261113/01_Neck_Main_Stiff_PAINTED_SUPPORTS.3mf; scripts/neck13_painted/ has the recipe.
- Lessons: (1) the flattened CLI presets from 1 Nov were stale (brim 5 vs his 15, elefant foot 0.3/3/85% vs his 0/1/100%): diff the test slice's config block against his own GUI G-code before delivering a 3MF.
  (2) Blocker PAINT alone did not stop tree(auto) supports from filling a collar bore when the per-object settings were lost; a support_blocker PART (cylinder) did. Use both.
  (3) Jim's own neckv2.gcode showed the cause of his blob: auto tree supports 37 mm tall inside the collar bore (Do not support bridges is off in his preset).
  (4) A 3MF with a second part needs distinct object ids (inner id 2, outer 3) or Orca's CLI segfaults silently.
- 2026-11-14 (later): Jim's neck slices kept pulling up. The only settings difference from the neck that printed fine (plateA.2.gcode, Nov 1, neck + pedestal) was first layer: elephant foot 0.3 / 3 layers / 85% and brim gap 0.2 (print) versus 0 / 1 / 100% and 0.1 (slices that pulled up). I had changed them to the latter while matching his GUI slice: wrong target. Always diff against the G-code of the print that WORKED, and tell him to open the 3MF as a project so the values travel. Cause of the lifting is not proven.

## Body v3 concept - 2026-11-25

- `cad/body-v3/archive/concept-20261125/`: the figures are built from `cad_rev6_bboxes.json`, read out of the rev6 FCStd by `read_cad_bboxes.FCMacro.py` (freecadcmd; about 1 min to open the 9 MB file). Hard points come from `electronics/redesign-20261123/mechanical-interfaces.json`.
- Telling sides apart in Jim's photos: in the CAD the S3 expander is at X -2..45 (LEFT, rear) and the C6/IMU breadboard at X 46..82 (RIGHT, rear). The left motor connection is at the front, so the grey sprocket shows at the front on the left side.
- Free legacy antenna-pylon deck inserts: (60,10) and (76,10). D10 deck wire holes: (23,44) and (56,44).
- NAS photo gallery: `X:/Projects/Gladiator/Photos/` (copies; the old photo folders are untouched; manifest.json lists sources and SHA-256).

- Body v3 concept CAD (2026-11-25): `build_body_v3_concept.py` runs under `xvfb-run -a -s "-screen 0 2200x1600x24" freecad`.
  Rev6 shell parts (Rear_Hood etc.) are HIDDEN inside hidden App::Parts: unhiding the parents also shows the rev6
  wire group, so the script renders ghost copies instead. FreeCAD `getPointOnScreen` has its origin bottom-left.
  `ImportGui.export(...glb)` wrote local placements in metres (unusable); `mesh_export.py` tessellates global
  shapes instead (pass `tessellate(tol, True)` or cached fine meshes are reused). Rev6 front wheels end at Y164,
  the rear-hood inner wall is at X85.6 / Y-29.6, the rail hood-insert faces are covered by the hood's bosses.

- Body v3 concept rev 2026-11-30: the cassette FCStd (charge-cassette-v1) uses the same frame as rev6 (X0-79, Y0-140,
  chassis underside Z0), so its shapes copy straight in. Motors: front-left X4.5-44.5 Y103.5-136.5, rear-right
  X34.5-74.5 Y4.5-37.5, cans Z-33..0. Floor for drop-sensor geometry: Z-36 (rev6 track bottom). Bash heredocs turned
  "\\n" inside Python strings into real newlines twice; use the Write/Edit tools for Python with escapes.

2026-11-30 - Claude: charging cassette v2 (cad/battery-cassette/charge-cassette-v2-20261130; Incoming/Gladiator_Charge_Cassette_v2) and ECAD rev6 electronics/redesign-20261130-charging (U11 BMS, U12 USB-C charger, J8 XT30, J9 balance; BT1 minus -> CELL_NEG, robot GND = BMS P-). redesign-20261123 left unchanged. BMS thickness assumed 5 mm.

2026-12-01 - Claude: Gladiator V3 experimental. Concept build now opens redesign-20261130-charging (rev6 primary) and skips
  rev6's own cassette copies (labels "Charging cassette v2", "BMS envelope", "USB-C charger 39x18"). GitHub branch
  gladiator-v3-experimental was made from a TEMPORARY index (GIT_INDEX_FILE) over the main checkout's working tree, so the
  masthead-v2 checkout, its index and other agents' edits were not touched. 8 phone photos (reference/masthead-power-board,
  electronics/integration source-evidence photos) carry home GPS in EXIF: the branch has APP1-stripped copies; the files
  on disk still have GPS. Open in Jim's RDP: DISPLAY=:10 (xrdp); FreeCAD on :100 is xpra.

## Parts received; measurement sheet - 2026-12-04 (Claude)

Jim: "Ive recieved all of the parts I ordered - bms, charger board and rotary encoders."
Open measurements are collected in `measurements/outstanding-20261204.md` (cassette v2 first, then AS5600 encoders).
Two AS5600 share the fixed address 0x36, and it is not yet known whether the motors have a rear shaft.
On the PC, 12 unsafe 3MFs were renamed *.BLOCKED_UNSAFE.
Unsafe print files BLOCKED 2026-12-04 with Jim's OK ("Yes, block both"): *.BLOCKED_UNSAFE added, contents unchanged, nothing deleted.
NAS X:/Projects/Gladiator 180, this repo 203, gladiator-context-v2 113, ~/scratch_claude 222; each folder has UNSAFE_BLOCKED_20261204.txt.
Re-scans show no E-34 left in those folders. The renames are not committed; Git history and GitHub still hold the old names.
Some old slicing scripts still refer to the former names.


2026-12-04 - Claude: unified V3 concept = build_body_v3_concept.py section 3b (third deck). Sketch folders from the
  same day are exploration only. Footprint widths from freecadcmd BoundBox are loose on curved shapes; trust GUI-run or
  analytic numbers.

2026-12-09 - Claude: V3 deck mounting plate R7 (cad/body-v3/archive/deck-mounting-plate-r7-20261209) = fit coupon R6 + J 0.5 mm
  left; Jim: "this will be our new mounting plate". Still 1.05 mm; real thickness, insert bosses and ribs open, waiting on
  which boards mount on it. Handed over to another agent: read HANDOFF.md in that folder.
## BMS, charger, encoder readings - 2026-12-05 (Claude)

Recorded in `measurements/outstanding-20261204.md` with photos. HOLD the cassette v2 lid/fin: the charger is 4.09 thick,
not 6.3. BMS pads are on the 45 ends, not the front edge. Motors have no rear shaft, so the AS5600 needs another axle.
One motor photo shows a suppression capacitor leg hanging free.

## Charging cassette v3 built - 2026-12-05 (Claude)

Jim: "Yes, rebuild the cassette with the new BMS and charger sizes".
`cad/battery-cassette/charge-cassette-v3-20261205/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v3/`. v2 is in `Incoming/_superseded/`.
Fin 7.8 (was 9.9), slot 4.6, front plate round the port, BMS on 1.0 ribs with the 4.2/-/+/16.8 end right, closed cups
over the hex nuts. No interference in the model. Not printed, not test-sliced, not committed.
ECAD rev6 rebuilt on the v3 parts, wiring unchanged: all validations pass, ERC 0 errors / 9 warnings
(backup before: `~/scratch_claude/cassette_v3/rev6_before_v3.tar.gz`). The body-v3 concept still draws cassette v2.
Still unverified: pad and LED positions (photo), USB-C plug reach (A6), C pilot hole (A7), hex nuts (A8), lead gauges.

## SAFETY: Ender-3 guard repaired on cad-lab for Orca 2.5.1 - 2026-12-06 (Claude, Jim: "Yes, repair it")

OrcaSlicer 2.5.1 packed its system profiles into `system/*.opc` (2026-11-19) and re-installs them from the flatpak at
every start (tested in a scratch datadir: a patched pack is overwritten on the next launch). From 19 Nov the heal and the
3MF auto-fix failed; the stock `MyMarlin 0.4 nozzle` holds E-34.0 again and CANNOT be repaired by file edit.
Repaired 2026-12-06 (backup of the old scripts: `~/orca_preset_backups/20261206-guard-before-repair/`):
- `jimflat.py` falls back to the flatpak's shipped JSON profiles for the stock parents: 3MF auto-fix works again
  (tested end to end on an old unsafe project and a fake E-34 G-code in a test folder, since removed).
- `gcode_guard.py --heal` no longer tries to write the pack; it logs one WARN per change instead of an ERROR every 15 s:
  the stock profile holds E-34, and Jim's machine preset `EnderNeo` is NOT safe (it inherits stock). `EnderNeo SAFE` and
  `EnderNeo SAFE - Normal Z Hop` are safe.
- Unchanged: `check-ender3-start.py` (hash d6ae7e42...), its limits, G-code blocking, the timer, the PC NAS guard.
Still open: stock `MyMarlin 0.4 nozzle` and `EnderNeo` stay unsafe if picked in the GUI (G-code is still blocked after).
Not touched without Jim's OK: his `EnderNeo` preset. The global CLAUDE.md line "restores Orca's stock MyMarlin profile"
is no longer true on 2.5.x.

## Charging cassette v4 (no fin) - 2026-12-06 (Claude)

Jim: "lets scrap the charger fin idea. Its no problem to plug the cable in underneath the chassie".
`cad/battery-cassette/charge-cassette-v4-20261206/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v4/`. v3 is in `Incoming/_superseded/`.
Charger lies flat in a pod (X 49-70.6, Y 101.5-143.6, 12.6 deep) beside the BMS box; port forward 4 mm past the deck
front edge. Lid is one plate with two holes for the mast-base screw tips. BMS box and wiring unchanged.
ECAD rev6 rebuilt on v4 (backup before: `~/scratch_claude/cassette_v4/rev6_before_v4.tar.gz`), all validations pass.
Not printed, not test-sliced, not committed. Still unverified: other hardware under the deck at the front-right,
plug size (A6), pad and LED positions, hex nuts (A8), C pilot hole (A7). Body-v3 concept still draws cassette v2.

## Charging cassette v4 REJECTED - 2026-12-06 (Jim)

Jim: "the charger is not going to fit between the motor and the side wall, scratch that design".
The flat charger pod at the front-right (X 49-70.6) is dead; v4 is in Incoming/_superseded/ with a REJECTED note.
The model took the front motor inner end at X 44.5 and the right skirt at X 74.5; the real gap is smaller (asked Jim for
the measured gap). ECAD rev6 still points at the v4 parts until a new layout is chosen; wiring is unaffected.

## Experimental A1 master: things the next agent should know (2026-12-20)
- One parts list drives everything: `cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a1-20261220/source/asm.py`. Change `body.py`, then build, check, check2, final. Each runs in seconds to a minute.
- Right side parts are the left parts turned 180 degrees about (39.5, 70.5). Keep sponson, skirt, lids and encoder parts symmetric that way.
- Boolean cuts: pass tools as a list, not one compound. Overlapping tools in a compound silently dropped plastic behind inserts.
- BTS7960 can only be held on the heatsink side, and its heatsink is as long as the board (49.5). The speaker is 15 deep.
- Spine feet are slotted, because V2's rails sat about 2 mm off the CAD. Rear left foot = cassette bolt A at (10.6, 8.7).
- Reference shapes live in `~/scratch_claude/ground_up/brep` (exported from the old master; export scripts are in `source/`).

## Ground-up concepts: things the next agent should know (2026-12-20)

- The Experimental master's `Wheel_Approx` wheels are wrong (38 mm, 150 mm apart). Measured by Jim 2026-12-20: wheel centers
  106 mm, deck underside to floor 45 mm, deck edge to hub face 53 mm. With motor axes at Z -16.5 that makes the track's outer
  radius 28.5 mm. `concept-a-rev2-20261220/gulib.py` holds these values.
- In r6 the frame arch is about 2 mm above the cells; with sponsons on, the outer two cells cannot come out. The concepts
  raise the rails 10 mm and the arch to Z 44.
- 10 mm is the largest pedestal tool hole that clears the pan belt (12 mm cuts into it).
- Scripts rebuild each concept in about 20 s; see the README in `cad/body-v3/archive/ground-up-concepts-20261220/`.

## Spine solids A1 to A9 are damaged (2026-12-21)

A1 put the mast socket block top (Z 9) exactly tangent to the 8 mm cross-bolt pockets. The solid says "valid", but
cuts on it can return empty or tiny solids that also say valid, watertight and uncrossed. Always compare volume.
Use `spine()` in `cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a10-print-ready-20261221/source/spine_clean.py` instead.

## A14 one-deck styling pass (2026-12-21)

`cad/body-v3/experimental-a14-one-deck-20261221/` (README has the style rules). Built on A13. Experimental master since 2026-12-21 (Jim: "Promote A14"). FreeCAD 1.0 `mirror()` on a shape with a placement lands in the wrong spot; use `bake()` in its `build.py`.
A sponson solid can hide a sealed air pocket: check `countComponents()` of the mesh, not only `isValid()`.
