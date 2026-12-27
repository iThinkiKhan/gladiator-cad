# Gladiator — Current Status

Last reviewed: 2026-11-11 (Codex; photos/colour integration)
Status: Jim reports v2 mast built and pleased with it; physical fit testing continues; accessory PDB mechanical reference in review
Authority: Project engineering files and Jim's confirmations




## Competition robotics diagnostics review — 2026-12-27 (Codex; proposed branch)

- A21 verified current in the body index; Jim reports printing started. The existing S3/Gladiator Link/Sensor Core design is the starting point. Do not change the current body, V1, or control firmware for this work.
- Research and non-weapon accessory roadmap: [competition robotics review](../COMPETITION_ROBOTICS_REVIEW.md). Offline power and sensor-health JSONL-to-AdvantageScope CSV exporter added with six passing synthetic tests; CLI smoke tests passed. No live robot, Pi, or GUI import validation yet. This is a review branch only.

## Orange Pi Zero 2W bay in the masters; first test prints ready — 2026-12-22 (Claude)

- **Board is now an Orange Pi Zero 2W** (Jim), not a Raspberry Pi. Only the tray (part 30) changed. Serial to the S3 is UART5 on pins 11 and 13, not 8 and 10. It needs the rear antenna. "Update the master" (Jim): done in A14 and both master copies. It is settled as the C6 replacement and the onboard compute module (Jim). Its software is planned, not started.
- Lift-out Pi tray, detailed board model and new mounts in the right sponson, in A14 and both master copies. Details in the [A14 README](../../cad/body-v3/experimental-a14-one-deck-20261221/README.md).
- Test prints (five small pieces, about 1.5 h, hand fit only, no heat-set inserts) are in cad-lab `~/Desktop/3D-Printer-Library/Gladiator/Experimental_done_20261227/Gladiator_A14_Test_Set_20261222/`.
- First fits (Jim): bumper great; sponson joint tight from a corner burr, gap kept, spine sockets beveled 0.4 mm on the bed side; sensor pod not reported yet.
- **Power is resolved.** The rebuilt V1 power system is carried over unchanged. Read [V1 POWER.md](https://github.com/iThinkiKhan/Gladiator-V1-Skeletal/blob/main/docs/POWER.md), not the November question lists in `electronics/`.

## C6 removed from Experimental, V1 frozen, old designs archived — 2026-12-21 (Claude)

- Jim: "Lets remove the C6 from experimental, with its functions planned to migrate to the pi." Done in A14 and both master copies. The Pi work is planned, not started; the list of jobs is in the [A14 README](../../cad/body-v3/experimental-a14-one-deck-20261221/README.md).
- Jim: "Also freeze the current bot forever as completed Gladiator-V1-Skeletal". [v1.0.0](https://github.com/iThinkiKhan/Gladiator-V1-Skeletal/releases/tag/v1.0.0) is published and the repository is read-only. V1 keeps its C6. `MASTER MODEL/Gladiator_V3.FCStd` is that robot: do not change it.
- A1 to A13, the sensor work and the review packages moved to `cad/body-v3/archive/experimental-a1-a13-20261221/`. Print files are now all in the A14 `stl/` folder, plus the R9 cassette.

## VL53L0X drop-off sensors in the Experimental master — 2026-12-21 (Claude)

[README](../../cad/body-v3/archive/experimental-a1-a13-20261221/floor-sensors-vl53l0x-20261221/README.md). Jim ordered DiGiYes VL53L0X boards and asked for them in the model. Four pods redrawn for a 25 x 10.9 mm board and installed in the A10 master in both checkouts. **Now also in A13 and A14, the current master.** The A11 and A12 files still have the old pods. Boards are held by two M2x5 into recessed M2 heat-set inserts (Jim). Board size and 19.3 mm hole spacing are not measured. Not printed.

## A14 one-deck styling pass, promoted to Experimental — 2026-12-21 (Claude)

[README](../../cad/body-v3/experimental-a14-one-deck-20261221/README.md). Jim: "Promote A14". Now the master in both checkouts; A13 is backed up in the A14 folder. Continuous deck look, corner bumpers, recessed end openings, one grille slot, S3 moved so its USB ports are reached from the rear left.
Open: charge extension and cable route, soldered leads on the rear left drop sensor. Nothing printed. Status lights removed the same day (Jim: "Get rid of the light strips").

## A13 deeper rear panel, promoted to Experimental — 2026-12-21 (Claude)

[README](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a13-deep-rear-20261221/README.md). Jim: the I2C hub must stay pluggable, "Id prefer just extending the back". One rear panel, 10 mm deeper, holds breadboard, upright IMU, switch and antenna; the A11 box is dropped. Includes the A12 C6 wall mount. The README lists which folder each print file comes from. Jim: "Promote A13". It is the master in both the v3 worktree and `~/projects/gladiator-cad`; A10 is kept unchanged in its own folder. A13 also carries the VL53L0X sensors (Jim) and the original R9 carrier (Jim: "Restore the carrier"; A1 to A12 have a filled pocket over the INA terminals). The first A13 copy overwrote the A10 sensor master for a few minutes; that master was recovered from its session scratch file and is in the A13 `previous_master_backup/`. Before replacing a master, compare it with the expected file and stop on any difference.

## A10 promoted to Experimental; A12 C6 wall mount proposed — 2026-12-21 (Claude)

Jim: "You can promote A10." It is now `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd` in both the v3 worktree (was A9) and `~/projects/gladiator-cad` (was A1). Old masters: identical copies in the A9 and A1 folders. [A12](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a12-c6-wall-20261221/README.md) puts the C6 on the left sponson wall as Jim suggested; it replaces A10 part 14, which has no room for Dupont plugs.

## A11 rear hub proposal, waiting for Jim — 2026-12-21 (Claude)

[README](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a11-rear-hub-20261221/README.md). Jim did not promote A10 yet and wants the hub kept on the rear panel with the IMU vertical. A11 holds the uncut breadboard in a bolt-on box. An upright IMU needs an S3 firmware mount change before driving.

## A10 print-ready pass — 2026-12-21 (Claude)

[README](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a10-print-ready-20261221/README.md). Proposal on A9: 8.2 mm under and 12.4 mm above the power board, finger lips on the lids, driver brackets redrawn, rear hub removed, C6 (Jim) and IMU (assumed) in the left sponson. Spine rebuilt because every spine from A1 to A9 carries a bad face at the mast cross-bolt; do not cut on those solids. CAD checks passed, nothing sliced or printed. Promoted later the same day.

## A9 promoted to Experimental — 2026-12-21 (Codex)

[CAD concept](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a9-power-cassette-20261221/README.md). The modeled power board moves under the center battery cover. The new hanger positions clear the board and the right-hand mounting area becomes available for another module. Sampled extraction of the cassette and board cleared. Fit the actual disconnects, verify isolation and check installed temperature above the cells before print preparation.

Jim promoted A9 to the working Experimental model and chose black skirts with the black spine and grey sponsons. The assembled master is under `MASTER MODEL/Experimental/`. The [exploded review](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a9-power-cassette-20261221/Gladiator_A9_Experimental_Exploded.FCStd) opens separately for inspection.

## A8 styled deck, unit 02 — 2026-12-21 (Codex)

[CAD review](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a8-styled-deck-20261221/README.md). Applied the supplied A3 Unit 02 exterior cuts to the A7 skirts, battery cover, front fascia and rear panel. Adapted the style bevels to the four A7 sponson covers. Nine styled solids passed containment and hardware clearance. All fourteen deck mounting points remain. A8 is open on cad-lab and stored in the Gladiator project for review.

## A7 closed deck and ribbed front fascia — 2026-12-21 (Codex)

[CAD review](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a7-sponson-deck-20261221/README.md). The independent sponson lids, removable center cover and forward sections make a level deck at Z 67.5 mm. Each side lid has a 40 x 50 mm M3 pattern. Keep the center square and only the forward two fixed mast points. The front fascia has a thin top return, localized rear ribs, and the retained speaker collar and screw seats. CAD concept stays under the project. See Checks.txt for the sampled service movements.

## A6 deck hardpoints — 2026-12-21 (Codex)

[Review notes](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a6-deck-hardpoints-20261221/README.md). The removable A5 cover has a 50 x 50 mm M3 pattern. The fixed deck has two 20 mm M3 pairs beside the mast spaced 30 mm across. The new pads, tool access and 26 cassette withdrawal poses passed with sample accessory envelopes. A6 is open on the cad-lab desktop and packaged in cad/body-v3/review-packages/Gladiator_A6_Deck_Hardpoints_REVIEW. Verify actual insert fit, loads and accessory clearance before release.

## A5 removable center cassette — 2026-12-21 (Codex)

[Review notes](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a5-center-cassette-20261221/README.md). The existing wing-nut lid carries a slotted 68 x 45.6 mm cassette above the cells. The central payload envelope is 65 x 30.2 x 18.5 mm. The tray carries the cross-body bundle spans and lifts off with the cover. Twenty-six sampled withdrawal poses and all four cell removal paths cleared. A5 installed and lifted models are in cad-lab cad/body-v3/review-packages/Gladiator_A5_Center_Cassette_REVIEW. Confirm electronics fit, plug and service-loop positions, working temperature, and fasteners before release.

## A4 expansion and wiring review — 2026-12-21 (Codex)

[Review notes](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a4-expansion-20261221/README.md). Both drivers moved to raised 70-degree front mounts. The right rear has a clear 75 x 43 x 21 mm Pi bay and the left front has a 56 x 43 x 22 mm static reserve. Four rounded wall passages separate signal and power routing. The Pi lift and sampled power-board service path passed in CAD. A4 model opened on the cad-lab desktop and saved in cad/body-v3/review-packages/Gladiator_A4_Expansion_REVIEW. Retain A3 as the print baseline pending A4 hardware and cover design.

## A3 simplified body with existing V2 mast — 2026-12-21 (Codex)

[Build guide and models](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a2-20261220/print-build/A3/Gladiator_A3_Body/START_HERE.md) copied to cad-lab Incoming. Recommend 27 pieces with independent sensor pods, integral power posts and hub guides, and a combined grille and front panel. 23 pieces is a sensor fit trial only. Check physical fit, lead clearance and strength before adoption. No change to the experimental master.

The 27-part exploded assembly is in the A3 package and was opened on the cad-lab desktop. The 11 build layouts passed a fresh mesh and bed check. Print 01 and 02 twice and the other build layouts once. First fit checks are 00 and 00B.

## Optional A2 body with existing V2 mast — 2026-12-20 (Codex)

[Body-only set and socket trial](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a2-20261220/print-build/Gladiator_A2_Body_Only/START_HERE.md) in cad-lab Incoming. Omit 11–15, retain lower cross-bolt and check actual lead fit and play.

## A2 print set with M3 wing nut — 2026-12-20 (Codex)

Jim confirmed M3 wing nuts. [Print guide](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a2-20261220/print-build/Gladiator_A2_Print_20261220/START_HERE.md). Delivered to cad-lab Incoming/Gladiator_A2_Print_20261220. Plate 07 replaces the printed knob with a 3.7 mm slot, M3 × 14 stud, washer and wing nut. Neck guide ends flush with collar. 38 installed parts plus tools and fit checks. Mesh and bed checks passed. Unsliced and not physically tested. A1 and A2 source assemblies preserved.

## A2 service revision for review — 2026-12-20 (Codex)

[A2 assembly and service notes](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a2-20261220/START_HERE.md) derive from the December 20 A1 master. Exposed driver fins, separate two-screw covers, one common clamp and braced tub posts. Both master files remain A1. Verified native saves, meshes, insert seats and sampled service paths. Wiring, heat, mechanical loads and physical fit remain open. Delivered to cad-lab Incoming/Gladiator_A2_Service_20261220.

## NEW EXPERIMENTAL MASTER: body concept A with track skirts - 2026-12-20 (Claude)
- Jim: "Let's get it designed as our new experimental model so i can open it free cad". Installed in both copies of `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd`
  (sha256 4d93756c...). Replaced master (r6, f04a1b93...) backed up in `cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a1-20261220/previous_master_backup/`.
- Source, README, pictures: `cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a1-20261220/`. Design only: nothing printed or sliced. Not committed, not pushed.
- CAD checks pass: overlaps, insert walls, screw access, removal paths, sensor cones, bed size, overhangs. Not checked: strength, weight, heat, wire routes.
- Before printing big parts: 1 mm foot check plate on the deck; hub face to hub face (model 185 mm); idler nut height (model allows 7 mm);
  floor sensor boards and speaker amp not measured.

## Ground-up body: concept A chosen, revision 2 drawn - 2026-12-20 (Claude)

Jim chose A (Broadside: raised spine, two sponsons, full track skirts) from the
[three concepts](../../cad/body-v3/archive/ground-up-concepts-20261220/README.md).
[Revision 2](../../cad/body-v3/archive/concept-a-rev2-20261220/README.md) is built on Jim's measurements (wheel centers 106 mm, deck to
floor 45 mm, deck edge to hub face 53 mm) and on research into real tanks and RC builds. Still a concept: the Experimental
master is untouched, nothing printed, nothing pushed. Open: gap behind the drive wheel, idler nut, real weights, heat test.

## V3 replaceable sponson hardware and bay wiring — 2026-12-11 (Codex)

Jim approved the sponson hardware assembly as the new [Experimental master](../../MASTER%20MODEL/Experimental/Gladiator_Experimental.FCStd). The [build notes and checks](../../cad/body-v3/archive/sponson-hardware-20261211/README.md) trace it back to the keyed sponson study. Four M2-fastened ToF carriers, four replaceable rub blocks, and two six-way bay disconnect stations with in-bay tie anchors. Modeled extraction, optical and jacket clearances passed. The 7 mm static track gap carries forward. Connector clip, breakout dimensions and pigtail travel are physical fit items. Review model and four small STL fit parts delivered to cad-lab Incoming.

## V3 sponson deck support and service study — 2026-12-11 (Codex)

[FreeCAD study](../../cad/body-v3/archive/sponson-service-20261211/README.md) after r6 promotion. Two keyed deck seats per sponson supplement the existing rail and deck screws. The left rear bay has a two-screw lid and the outboard nose corners are tapered. FreeCAD passed modified geometry, hatch extraction and ToF interference checks. The static gap to the approximate tracks remains 7 mm. Physical fit, load response and wiring remain open. Review copy in cad-lab Incoming.

## V3 R8 plate and measured electronics mounts — 2026-12-09 (Codex)

[R8](../../cad/body-v3/archive/r8-measured-board-mounts-20261209/README.md) moves A right/down 0.1414 mm each. The R8 carrier includes the measured charger hole pattern, buck registration pins in its diagonal holes and INA tail relief. Heat-set joints use 17 M2 inserts, 11 electronics and six cover. The four chassis clamps remain M3. A is the only modified coupon hole. FreeCAD passed 71 interference checks; the eight meshes, both native models and all 17 blind receivers verified. Physical fit of PCB landings, nut and screw reach, and the wired assembly remains open.

## V3 R7 heat-set electronics mounts — 2026-12-09 (Codex)

The [hardware fit study](../../cad/body-v3/archive/r7-electronics-mounts-20261209/README.md) secures the INA226 and charger with screw-on keepers, retains the BMS through an insulated tray, and adds two slotted buck clips. The electronics use 11 M2 heat-set inserts. CAD passed 123 clearances and all 11 blind receiver checks. Fit the actual BMS shims and buck clip contact edges with the cover off. The charger is retained by its keepers while dimensions for direct use of its PCB holes are pending.

## V3 R7 power cassette fit study — 2026-12-09 (Codex)

The accepted R7 bottom-plate pattern now anchors the [lower power cassette](../../cad/body-v3/archive/power-cassette-r7-20261209/README.md). Flat charger and INA226, insulated BMS and buck tray, and one removable outer cover. The first structural trial uses a 3.05 mm web with four A/E/F/K clamp seats. K hardware is below the charger and needs fitting first. The 15 mm lead limit and sampled cover-removal checks pass in CAD. Both provisional encoder envelopes overlap the cassette in the whole-robot review. Physical fit, carrier stiffness, encoder layout and the updated wiring registry remain open. See the [R7 agent note](agents/codex-r7-power-cassette-20261209.md).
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

## Charging cassette v4 REJECTED - 2026-12-06 (Jim)

Jim: "the charger is not going to fit between the motor and the side wall, scratch that design".
The flat charger pod at the front-right (X 49-70.6) is dead; v4 is in Incoming/_superseded/ with a REJECTED note.
The model took the front motor inner end at X 44.5 and the right skirt at X 74.5; the real gap is smaller (asked Jim for
the measured gap). ECAD rev6 still points at the v4 parts until a new layout is chosen; wiring is unaffected.

## Charging cassette v4 (no fin) - 2026-12-06 (Claude)

Jim: "lets scrap the charger fin idea. Its no problem to plug the cable in underneath the chassie".
`cad/battery-cassette/charge-cassette-v4-20261206/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v4/`. v3 is in `Incoming/_superseded/`.
Charger lies flat in a pod (X 49-70.6, Y 101.5-143.6, 12.6 deep) beside the BMS box; port forward 4 mm past the deck
front edge. Lid is one plate with two holes for the mast-base screw tips. BMS box and wiring unchanged.
ECAD rev6 rebuilt on v4 (backup before: `~/scratch_claude/cassette_v4/rev6_before_v4.tar.gz`), all validations pass.
Not printed, not test-sliced, not committed. Still unverified: other hardware under the deck at the front-right,
plug size (A6), pad and LED positions, hex nuts (A8), C pilot hole (A7). Body-v3 concept still draws cassette v2.

## Charging cassette v3 built - 2026-12-05 (Claude)

Jim: "Yes, rebuild the cassette with the new BMS and charger sizes".
`cad/battery-cassette/charge-cassette-v3-20261205/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v3/`. v2 is in `Incoming/_superseded/`.
Fin 7.8 (was 9.9), slot 4.6, front plate round the port, BMS on 1.0 ribs with the 4.2/-/+/16.8 end right, closed cups
over the hex nuts. No interference in the model. Not printed, not test-sliced, not committed.
ECAD rev6 rebuilt on the v3 parts, wiring unchanged: all validations pass, ERC 0 errors / 9 warnings
(backup before: `~/scratch_claude/cassette_v3/rev6_before_v3.tar.gz`). The body-v3 concept still draws cassette v2.
Still unverified: pad and LED positions (photo), USB-C plug reach (A6), C pilot hole (A7), hex nuts (A8), lead gauges.

## BMS, charger, encoder readings - 2026-12-05 (Claude)

Recorded in `measurements/outstanding-20261204.md` with photos. HOLD the cassette v2 lid/fin: the charger is 4.09 thick,
not 6.3. BMS pads are on the 45 ends, not the front edge. Motors have no rear shaft, so the AS5600 needs another axle.
One motor photo shows a suppression capacitor leg hanging free.

## Parts received; measurement sheet - 2026-12-04 (Claude)

Jim: "Ive recieved all of the parts I ordered - bms, charger board and rotary encoders."
Open measurements are collected in `measurements/outstanding-20261204.md` (cassette v2 first, then AS5600 encoders).
Two AS5600 share the fixed address 0x36, and it is not yet known whether the motors have a rear shaft.
On the PC, 12 unsafe 3MFs were renamed *.BLOCKED_UNSAFE.
Unsafe print files BLOCKED 2026-12-04 with Jim's OK ("Yes, block both"): *.BLOCKED_UNSAFE added, contents unchanged, nothing deleted.
NAS X:/Projects/Gladiator 180, this repo 203, gladiator-context-v2 113, ~/scratch_claude 222; each folder has UNSAFE_BLOCKED_20261204.txt.
Re-scans show no E-34 left in those folders. The renames are not committed; Git history and GitHub still hold the old names.
Some old slicing scripts still refer to the former names.

## Body v3 concept: wiring tidy + new parts - 2026-11-25 (Claude)

Jim: neaten the wiring, make room for a speaker, amp, ultrasonic drop detection and rotary encoders; deck/rail revision or the existing hard points; "I only needed 1 mount point on each side for the cover, last time I had that on."
DRAFT concept only (no CAD, firmware or print change): `cad/body-v3/archive/concept-20261125/` (README, top-view now/proposed figure from assembly rev6, annotated 25 Nov photos).
Proposal: keep rails + deck v4.1; one keyed cable per device and one lift-off connector strip; S3 expander stays the signal hub; a soldered 40x60 sensor hub replaces the C6/IMU breadboard; speaker+amp on the existing left-rail bracket draft; fuse clip on the right rear inserts; cover on one hood point per side. The S3 has 10 free GPIO (1,6,14,15,18,21,38,39,40,47) for 10-11 needed.
Waiting on Jim: which hood point the cover used, part models (amp, ultrasonic, encoders, speaker), hub vs carrier board, keep deck v4.1 or go to deck v5. The 25 Nov photos and all older photos are in the NAS gallery X:/Projects/Gladiator/Photos/index.html.

Update (same day): concept CAD model built on rev6 (`Gladiator_Body_v3_Concept.FCStd`, renders, labelled views, a self-contained 3D viewer page). The CAD check moved the speaker, amp and fuse off the rail hood inserts into a rear pod behind the chassis (the current hood's wall and bosses fill the rail outer faces); the pod hangs on the rail rear-foot M3s. The hub is 37 x 60 (40 does not fit between the S3 expander and the hood wall). Front drop sensors on a bar ahead of the wheels. All concept blocks clear rev6 and the current shell (log in `concept_build.log`). Still waiting on Jim's 4 questions.

Update 2026-12-04 (later): Jim does not like the third-deck design; new direction = design the rails/deck, driver mounts + half deck, sensor pods and hub mounts as ONE body, then split into printable pieces with mating joints; wiring planned from the ground up; shell ignored for now; mast keyed in the body. Massing study in cad/body-v3/archive/concept-20261125/one_body_massing_20261204/ (README section 12). Not committed.

Update 2026-12-04: unified V3 concept (Jim asked to unify the experiments). Gladiator_V3_Experimental.FCStd now has a THIRD DECK on the driver-board top standoffs (over the boards), cut round the neck lug as the neck anti-twist (neck fixed to mast, Jim), and the front ultrasonic on its front edge (156 mm, 12 deg, 3.7 % of each track zone; Jim: range acceptable). Lower-deck front bracket removed. README section 11; 1 Dec outputs in superseded_20261201/. Not committed.

Update 2026-12-01: Gladiator V3 experimental = the body-v3 concept rebuilt on the PRIMARY rev6 (electronics/redesign-20261130-charging: cassette v2, step 13 neck, camera v4), saved as cad/body-v3/archive/concept-20261125/Gladiator_V3_Experimental.FCStd and pushed to GitHub branch gladiator-v3-experimental (Jim asked). One ultrasonic per end kept for now (Jim: "stick with one per side for now"). Pod USB-C port removed (cassette v2 port faces forward; plug path is a keep-out). Encoders: longest that clears is front 3.5 mm (charger fin), rear 15.0 mm. Front sensor bracket M3 fixing still unsolved. README section 10.

Update 2026-11-30: concept CAD revised for Jim's "one ultrasonic at both the front and rear ... angle it to catch the floor in front of both tracks". Modelled: each angled HC-SR04 sees 0% of the floor ahead of either track (beam spot about 2.5 cm, between the tracks); 4 options drawn in `coverage_plan_front.png` (fixed / servo-swept / 8x8 ToF / two per end), Jim to choose. Charging cassette v1 + motors now in the concept model; rear pod refixed (left rail-foot M3 + one new M3 at (57,5.5)); USB-C charge port on the pod; encoder envelopes at the motors' inner ends (rear motor has 7.5 mm to the cassette bay). Encoder model still needed. README section 9.

## Electrical/mechanical redesign - 2026-11-23

Assembly revision6 / electrical registry5: 27 source modules / 40 nets / 131 canonical terminals, 29 proposed distribution contacts, 72 external conductors + 25 internal bridges, 23 logical internal bus equivalences. Component/assembly placement and contact offsets drive native wire recomputation. 117/220mm stock includes connectors;220 only top/bottom deck, mixed genders unassigned; mast custom. Source geometry, logical graph, KiCad netlist, saved-file reopening and component/mast/stock edit tests pass. Added169 native mounting coordinate systems:58 interfaces with documented roles and111 source-CAD bore axes. Six hood inserts use the current installed rail transforms and match the Oct22 bore/access audit. Rail/deck/chassis datums, peg/slot patterns, switch shelf and head bores are now directly reusable. Current-source geometry audit and rail-datum movement checks pass. See MECHANICAL_HARDPOINTS.md in the package. Jim confirms stronger neck and repaired rotor/ring FITTED, left motor front, right custom extensions rear through power bay, rear head opening wires only. See docs/ELECTRICAL_INTEGRATION.md. Proposed physical allocations remain explicit. No robot/printer commands.

## Electrical/mechanical integration — 2026-11-10

Revision4: 27 module records / 40 nets / 131 logical terminals; 13 unmeasured route guides, four nominal PDB net overlays, 9 audit spreadsheets, eight WireViz drawings, power-path drawing and13 questions with Jim's answers. Native reload/solid/source-volume checks and exact KiCad netlist comparison pass. ERC0errors / 8intentionally open-terminal warnings. Updated2026-11-11: body/mast colour scheme confirmed, camera-to-screen signals excepted while power/GND included. C6/IMU photos received; individual outlines have explicitly estimated poses, no measured height/contacts.5V power-only clarification resolved; SDA/SCL unmeasured. See docs/ELECTRICAL_INTEGRATION.md. No live hardware commands.

## Neck reprint - release step 13 - 2026-11-13 (Claude)

Jim: the v2 neck broke during the rotor change; it flexes, the spindle looks likely to break, and it does not seat fully on the mast. Step 13 gives two truss ribs under the pad, collar OD 30, a 0.6 mm ring widening the post plate (clear of the bearing face; spindle and rotor fit untouched), bore 10.3 with a lead-in, two key pads, a slotted bolt hole; all interfaces unchanged.
Print `01_Neck_Main_Stiff.stl` from `~/3D-Printer/Incoming/Gladiator_Neck_Stiff_20261113/` (replaces 01_Neck_Main_PanLead). CAD checks pass; rough FE says belt-line loss 10.4 -> 1.2 mm at 50 N (relative only). At the November13 report it was not printed/fitted; Jim confirmed the stronger neck and repaired rotor/ring FITTED on November23.
Jim 2026-11-13, asked where it broke and which way it flexed: "Pad arm snapped", "towards the mast" (the pad arm bends toward the post/tube, as read). Rough FE: old peak stress at the riser base beside the lead slot (u 21, Z 149), about 8-10x lower in the new neck, peak now u 26-30, Z 147-148 at the lead slot/groove notch (12 MPa at a 50 N belt pull, 7 MPa for a 20 N prying load, relative only). Open: whether the new collar drops fully onto the tube and the bolt passes the slot (the tube hole Jim drilled is not measured).

## Project

DFRobot Black Gladiator robotic platform with
ESP32-based control, custom CAD, masthead sensors,
camera, and printed structural components.

## Latest physical-build report — 2026-11-05

Jim: "I have built the v2 mast and am very pleased with it." He is testing fits on the actual build.
This confirms a new overall assembly report; individual previous fit issues are not marked resolved without their results.

Accessory PDB selection accepted by Jim 2026-11-06: cut-down5/5/4/4 layout.
GND B4-F4 and5V B11-F11 (five sockets each); SCL N10-Q10; SDA S8-S11; straight XH in right-hand gap.
Current native CAD: cad/head/v2-mast-20261028/release/power-board-selected/Gladiator_Masthead_PDB_CutDown.FCStd.
Board-only and optional plugged-stack native views in same folder. Earlier photo/outer-column candidates superseded.
Jim has done the best loose-part physical fit testing he can; next step is building/soldering the board, then final physical comparison.
All18 nominal25mm stacks cleared checked CAD/sample tilt; actual finished-board/wire/harness fit NOT yet verified.
PCB1.5 and total plugged stack25 measured; grid datum/body widths/JST envelope remain nominal. Revised holder holes unprinted.
Native view labels/grid rings are references, not physical cuts. No printed head geometry, G-code or electrical pin order changed.

## Current Design

- Mast is FRONT (+Y); +X is right, +Z is up.
- Current masthead: `cad/head/v2-mast-20261028/release/`, built by ONE script,
  `scripts/build_head_v2_release.py` (steps 1-10). The patch folders are superseded.
  Future head changes are new steps in that script, not new folders.
- Mast tube is SOLID (Jim 2026-11-01): rear lay-in slot removed, wire windows at Z 24-36 and Z 90-102.
  The slotted tube is superseded.
- Head lock: one M3 x 35 bolt + wingnut through collar and mast. Tensioner: M3 x 20.
- Side board: Jim's 40 x 60 perfboard on the screen frame; 08_Screen_Frame_v06_Pockets_40x60 is the
  v06 frame reprinted with 4 M2 heat-set pockets (release step 7).
- Side board pockets (Jim 2026-11-04, on the printed step 7 frame): "the heat set holes are about 1.5mm too far apart. Bring each in by .75", along the 60 mm length.
  Release step 11: 56.0 -> 54.5 mm apart along the board, 36.0 across unchanged. Print file
  `08_Screen_Frame_v06_Pockets_54.5x36.stl` in `~/3D-Printer/Incoming/Gladiator_ScreenFrame_Pockets54.5_20261104/`.
- Camera case is not part of the masthead v2 print set; drafts in `cad/head/camera-service-v3/v4`.
- Servo body openings (Jim 2026-11-04): pan servo carriage (step 8) and tilt yoke ear plate (step 9) are
  12.75 x 23.8 (were 12.0 x 22.8). Tilt yoke ear plate 8 mm thick (step 10, was 3 mm). Print set:
  `~/3D-Printer/Incoming/Gladiator_Masthead_v2_ServoOpenings_20261104/PLATE_E_Carriage_Yoke_Strong.3mf`.

## Masthead V2 as built (Jim, 2026-11-03)

- The v1 head is disassembled. Parts on hand for reuse, in Jim's words: "the rotor, spindle,
  c clip, carrier board, ToF holder", plus "the new v2 cam case".
  Which camera case revision that is (camera-service-v2 tray/cover or v4) is not confirmed.
- Re-use list in the release (do not reprint): Pan_Rotor, Pan_Retainer, GH44_Dual_Carrier,
  ToF_Sensor_Frame. All four are on hand (retainer recovered, rotor damaged; see below).
- In every CAD version (v04, v05, v2) the spindle post is part of Neck_Main; there is no separate
  spindle part. Jim (2026-11-03): the separate "spindle" is the v1 neck's post, broken clean off.
  It is not re-used; the v2 Neck_Main carries its own post (20.05, circlip groove).
- Pan_Retainer recovered (Jim 2026-11-03): it was stuck to the underside of the v1 pedestal and was
  the missing piece under the new pedestal.
- Pan_Rotor is damaged (Jim 2026-11-03): one of its four M2 holes is compromised; Jim believes it is
  still usable. The holes are 2.35 self-tap pilots at r 18.8, about 1.45 mm of wall to the bearing seat
  and 1.5 mm to the outside, so a heat-set insert (2.8 bore) does not fit there. Options: run on three
  screws, CA-glue and re-drive the stripped hole, or reprint the unchanged v05 Pan_Rotor STL.

## Masthead V2 fit results (Jim, 2026-11-03)

- New rotor assembly fitted on the v2 neck: circlip fits; the pedestal turns freely and is secure.
- Rotor: the damaged v1 Pan_Rotor stays in for now on 3 good screws + the damaged one (Jim: "pretty secure").
  Jim will reprint the rotor later; the reprint should take M2 heat-set inserts (see DECISIONS 2026-11-03).
  The current rotor has no room for them (2.35 pilots at r 18.8, about 1.45 mm wall to the bearing seat,
  1.5 mm to the outside), so the screw circle or rotor diameter must change.
- Pulley: Jim, "The pulley is fine." No change wanted.
- **Collar on the mast stops about 1 mm short of home.** Jim sees an indent from the mast alignment
  flat/key, and the M3 head-lock bolt does not quite pass (collar and tube holes offset by about 1 mm).
  Jim will drill the hole rather than force the collar ("short of taking a hammer to the mast").
  CAD check (Claude): the printed STLs match the CAD. The tube flat runs world Z 111-150 and the collar
  key Z 115-147, so the key cannot bottom out on the end of the flat. The tube top seats against the
  neck's bore ceiling (the spindle base, Z 150), which prints as an unsupported 4 mm overhang ring inside
  the collar (collar on the bed, no support in the bore), so a sagged ceiling or the long 0.10 mm-gap key
  (34 mm long vs 16 mm in v1) rubbing the flat are the likely causes. Not measured. Next print of
  Neck_Main or the tube: give the bore ceiling a 45 deg chamfer or a 1 mm relief, and/or ease the key.
- **Servo horn pockets (pan pulley and tilt receiver): better than v1 but the horn still does not go fully home.**
  Jim: the round hub on top of the horn tapers down into the arms "into a type of a flat pyramid", so it meets
  the pocket before the arms bottom out. Fix (Jim 2026-11-03): taper out the edge of the circular hub recess
  on the interior, servo-facing side, extending the circular pocket along the arms. The roof and the centre
  hole stay exactly as they are: the horn screw must still clamp the part through the roof. Jim is sanding the
  printed pulley and receiver this way. CAD (horn_solid() and the hub recess: a straight 7.1 hub 1.0 above
  flat 2.0 arms, 7.65 x 1.6 recess under a 1.2 roof) gets the same taper at the next revision; the taper
  size is not measured.
- **The hole facing the rear of the tilt servo is the tilt pivot, not a servo screw.** Jim asked whether the
  arm with a hole facing the rear of the installed tilt servo was meant for a screw to hold the servo. CAD:
  behind the servo body (rear at x 14.7) are the GH44_Tilt_Receiver pivot arm (x 24-27, 3.6 hole) and the
  Tilt_Yoke pivot tower (x 28-33). An M3 x 12 bolt goes in from outside the tower, through an M3 nut captive in
  the hex pocket on the tower's inner face; its shank is the axle the receiver turns on, and its tip stops
  about 7 mm short of the servo. The servo is held only by its two ear screws.
- **Servo ear screws get M2 heat-set inserts eventually** (Jim 2026-11-03): Tilt_Yoke ear plate and
  Pan_Servo_Carriage, both now M2 self-tap pilots (2.35). At their next revision, under the fastener rule.

- **Pan servo carriage: the SG90 body only just went in** (Jim 2026-11-04: "I can get this one in. lets go 3/4mm
  wider and at least 1mm longer"). Release step 8: opening 12.0 x 22.8 -> 12.75 x 23.8, centred on the body.
  Read as 0.75 mm (three quarters). The ear pilots keep their place: 0.5 mm wall to the opening (was 1.0).
- **Tilt yoke broke putting the tilt servo in** (Jim 2026-11-04: "The yoke needs to be made bigger too, i just broke
  the yoke trying to get the tilt servo in" ... "Only one of the arms for the servo holding enclosure survived, the
  rest snapped off"). The servo hangs on the 3 mm ear plate alone; the four bars round its opening (sides 3.6 x 3)
  print upright and bend across the layers. Step 9: same 12.75 x 23.8 opening. Step 10: ear plate 8 mm thick (5 mm
  added on the servo-body side; ear face unchanged), 45 deg underside, pilots through; the new material is trimmed
  where the receiver and carrier swing (front edge, tilt -28..-40), so the printed receiver still fits. Front
  edge keeps two small 3 mm notches; everywhere else round the opening is 8 mm. Full build + motion sweep pass.
  Not printed yet.

## Open issues (2026-11-03)

- **RESOLVED 2026-11-03: pedestal did not sit level on the rotor.** Cause: the Pan_Retainer was missing
  (stuck to the v1 pedestal, which made the v1 pocket look 5 mm deep). The pedestal pocket is identical
  in v04, v05 and v2 (r 6.5-13, 2.0 deep). Stack: rotor -> Pan_Retainer (3 mm ring, 29 mm bore) ->
  pedestal, on the same 4 M2 screws; the spindle post top is 3.1 mm above the rotor top, so the retainer
  is required (1.9 mm clearance with it, about 1.1 mm interference without). Jim confirmed the retainer
  was the missing piece; full stack seat and pan rotation not yet reported.
- **Pan_Rotor: one of four M2 holes damaged.** Jim's choice: keep it on 3 good screws for now, reprint later.
- **Collar about 1 mm high on the mast; head-lock bolt hole being drilled by Jim** (see fit results).
- 06_Pan_Drive_Pulley STL is exported upside down by `build_head_v2_release.py` pose() (horn plate up,
  manifest says "horn plate on the bed"); the release checks compare size and volume only. Jim: the printed
  pulley is fine, no change wanted. Fix the pose only if the script is touched for another step.
- `~/3D-Printer/Incoming/Gladiator_Masthead_v2_20261031/START_HERE.txt` still lists the v06 screen frame
  as re-used; step 7 replaced it with the 08 pocket frame. (Its 04 and 07 are now flagged as replaced by plate E.)
- `Part.makeCompound` segfaults on cad-lab as of 2026-11-04 (even 4 plain cylinders; cause not found, no package
  changed). Step 6 now uses `Part.Compound` (same result). Use `Part.Compound` in new scripts.
- The committed release validation (before 2026-11-04) came from a `--quick` build (no motion sweep); the
  2026-11-04 build is a full one.

## Waiting on Jim

- Finish assembling and fit-testing Masthead V2; record physical results (pedestal seat, collar on tube,
  belt tension at C 38-48, wingnut clamp, wire feed through the solid tube).
- After drilling the head-lock hole: report how the collar clamps and whether the head sits square.
- Reprint the rotor + split ring: release step 12 rev 2 (M2 nuts in the rotor, pedestal unchanged); print and fit. Belt tension work on hold until the rotor is in (Jim 2026-11-09).
- Print the step 13 neck (`01_Neck_Main_Stiff`), dry-fit it on the tube (it should drop fully home with the key pads on the flat), report where the old one broke and whether the pad still flexes.
- Optional, for the CAD: how far the hub recess had to be sanded out along the arms.
- Print plate E (carriage + stronger yoke) and report the servo fit in both and whether the yoke holds.
- Next head revision (release step 11 or later, not started): hub recess tapered out along the arms (roof and
  screw hole unchanged), M2 heat-sets for the servo ears (no room now: 0.5 mm wall to the wider openings, so
  that needs a different ear fixing or a measured servo), collar bore-ceiling relief / eased key, heat-set rotor.
- Print and evaluate camera case v4 and its three clip variants when ready.
- Camera flash LED firmware (CAM masthead-1.3.0 / C6 gateway-2.4.10) built on the PC, not flashed.

## Printer Safety

Printer: Ender-3 Neo with Pro hotend and
Sprite direct-drive extruder. Authoritative rules: `docs/safety/PRINTER.md`.

Jim slices delivered models using his own presets.
Do not use legacy generated G-code.
Hand-offs go to cad-lab `~/3D-Printer/Incoming/<Project>_<Batch>_<date>/` (one folder per batch).

## Sources

- docs/ORIENTATION.md
- docs/GLADIATOR_DESIGN.md
- cad/head/v2-mast-20261028/release/README.md and MANIFEST.json
- docs/ai/DECISIONS.md
- docs/ai/HISTORY.md
- measurements/printer-calibration.md

## Agent Instructions

Read this file first for project status.
Consult engineering documentation for technical details.
Verify live hardware state before claiming operation.
Update this file after meaningful project changes.

## Masthead wiring - current user report, 2026-11-06

Jim reports masthead board finished, primary PDB masthead JST hookup finished, and top-deck SDA/SCL buses assembled. Cable completion/tests not reported. Actual selected JST order: with connector facing down, LEFT->RIGHT5V/GND/SCL/SDA.5V yellow; red reserved VBATT; SCL green; SDA blue. GND black remains prior plan, not explicitly reconfirmed. This supersedes earlier proposed order/colours; orientation not mapped to CAD or a particular mating face. Breadboard buffer is ONE empty row because C6 blocks another. See docs/masthead-pdb-wiring.md. Screen/laser supplies5V confirmed; actual SDA/SCL levels still unmeasured. No physical CAD or firmware change.


## Pan rotor to pedestal clamp - release step 12 rev 2 (Claude, 2026-11-09)

Jim: "My rotor is not retaining well to the pedestal." On the first (M3, merged ring) version: "No, lets retain the ring as its own piece. It is easier to print replacements. Id also like to be able to replace this rotor and ring independently, without dissabmpling the pedestal and mast head."
Now: pedestal unchanged; ring = Pan_Retainer split in 2 halves; rotor (outside unchanged) with M2 nut side slots; 4 x M2 x 20.
Print 09_Pan_Rotor_M2Nuts and 10_Pan_Retainer_Half_print2 (x2) from ~/3D-Printer/Incoming/Gladiator_PanClamp_M2_20261109/.
Full release build passed. NOT printed; nut fit, clamp feel and the M2 head height against the 1.0 mm pulley gap untested.

Belt tension (Jim: "This should provide improved pan servo belt tension. I would like you to look next at how we can better hold that tension in general, its all in the servo/horn connction and on the pan servo carrige. I think we have addressed the issues with constant tension on the pedestal, but we need to mainaint constant tension even will moving over rough terrain.")
Review only, nothing built (belt_tension_review.png). Losses: unlocked tensioner screw; its tip on bare PLA; servo ears flex on
self-tap screws in a 3 mm plate; pulley cantilevered 10.8 mm over the SG90 boss; carriage held by friction only. Options:
A jam nut + steel washer (no reprint); B spring in the tensioner lug for constant force, screw = preload + anti-jump stop
(carriage reprint); C M2 heat-sets for the servo ears; D bearing over the pulley on a carriage bridge; E MG90S servo.
ON HOLD (Jim 2026-11-09): "servo ears arent flexing - its pulling the larger puller ring toward the smaller one, mostly by the servo horn. Lets put that on hold until we get the new rotor in place - it should go a ways toward fixing too and no other stiffening will matter until this one is stiff."
So: what Jim sees is the 60T servo pulley pulled toward the 40T pedestal ring, mostly flexing at the servo horn; the ear-flex item (3) is wrong. No belt work until the rev 2 rotor is printed and fitted.
Jim 2026-11-09, asked whether to keep the split ring or go back to one piece: "Keep it split".
Jim 2026-11-09 (printing the rev 2 rotor, photo of the belt): "What if we incorporated a third gear into the space between them, as show in the photo? That would let that gear take the belt tension force and let the servo horn turn it?"
Claude (CAD, C 44): gap between the 40T ring (OD r 12.48) and the 60T pulley (r 18.84) at belt height is 12.7 mm; anything inside the loop leaves the belt pull on the servo pulley. Same idea that fits: the pulley on its own axle from a bridge over its top, horn drives it through pins with play. Pedestal top plate + yoke sweep r <= 34.2 from the pan axis, pulley centre at 44, so a column of about r 8 over the pulley centre is clear; camera parts reach r 74 from Z ~216 at tilt 0 (tilt sweep not checked). Pulley top Z 195.1, pedestal plate bottom 196.5. Nothing modelled.
Jim 2026-11-15: "ive just added the rotor and the new neck. I just need to wire it up. I still think we need a solution here - what is the best engineering move considering my resources?"
Claude recommendation (nothing modelled): take the belt pull off the SG90 entirely. Reprint the 60T pulley with a bearing (or greased bushing) seat in the top of its cup, and add a removable bridge that rides on the two existing carriage clamp screws (x +-11 beside the servo, outboard of the ears), rises beside the servo and reaches over the pulley to a fixed spigot in that seat. The horn then only turns the pulley; no carriage or neck reprint. CAD clearances (pan -20..180, tilt -38..34): over the pulley the bridge must stay above Z 195.5 and below about Z 203 (tilting parts reach Z 204), and out of r < 35.5 from the pan axis above Z 196.5 (pedestal top plate and yoke). Leg spots at the clamp screws: tilting parts no lower than Z ~220. Waiting on Jim: which spare bearing he has (608 / 625 / 6804?) or a printed bushing.
Waiting on Jim: print/fit step 12 rev 2.


## FreeCAD master snapshots - 2026-12-10

Jim designated MASTER MODEL/ for current native snapshots. Gladiator_V3.FCStd defines V3 as the
fitted chassis and step-13 mast with a redesigned power system built around the R9 underbelly
cassette from the 2026-12-10 print handoff. The shell and trial cassette cover can be toggled in FreeCAD. The 27 R9
wire trials are retained for routing review. The unversioned Experimental/Gladiator_Experimental.FCStd carries
the one-body R2 layout with the same R9 geometry. The R2 cradle was rebuilt from the original
left and right mounts and uprights with its placement and envelope preserved. Both files reopened
and passed chassis/cassette, pan and tilt movement checks. Experimental geometry and installed R9
wiring still need physical fit work.
