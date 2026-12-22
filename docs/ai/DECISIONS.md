# Project Decisions

Record accepted design decisions here when they are useful across sessions or
agents.

Use dated entries and include the reason or evidence behind the decision.

Do not record brainstorming or unaccepted proposals as decisions.

## 2026-12-22 — Orange Pi Zero 2W instead of the Raspberry Pi

- Jim: "I think im going to use this board instead - lets update the model for it". Then: "Update the master".
- Settled, Jim: "I want to settle the Opi as the replacement for the C6 and the new onboard compute module."
- Board model: Jim found it online and reports it is free to share.
- S3 serial moves to UART5 (pins 11 and 13), because pins 8 and 10 are the debug console on this board. The rear antenna is used again.

## 2026-12-22 — Power carried over, wiring by hand, 50 % minimum drive

- Jim: the revised power system "is part of the frozen skeletal design and is an unchanged part of the experimental design. Power distribution has been resolved."
- Jim: "Wiring cannot really be done until I have the physical thing in front of me."
- Jim: "We will likely have to peg the new operating minimum at 50%". Planned, not in firmware yet.
- Open: whether to keep a third radio besides the Pi and the S3 (Jim: "arguable and perhaps should be kept").

## 2026-12-21 — V1 is frozen; Experimental drops the C6

- Jim: "Also freeze the current bot forever as completed Gladiator-V1-Skeletal". No further changes to that repository or to `MASTER MODEL/Gladiator_V3.FCStd`.
- Jim: "Lets remove the C6 from experimental, with its functions planned to migrate to the pi." ESP-NOW can move to the S3 as the second control path (Jim).

## 2026-12-21 — A9 is the Experimental master

Jim approved the A9 lift-out power cassette as the working Experimental model and requested black skirts with the black center and grey sponsons. See [the A9 review](../../cad/body-v3/archive/experimental-a1-a13-20261221/experimental-a9-power-cassette-20261221/README.md) for fit items.

## 2026-12-20 - Concept A is the new Experimental master; encoder magnets stay 4 x 2 mm
- Jim: "we have the magnets we have, cant make them bigger. Let's get it designed as our new experimental model so i can open it free cad"
- Encoders are designed for the 4 x 2 mm magnets in hand. Do not propose larger ones again.

## 2026-12-20 - Ground-up body: concept A, with full track skirts

Jim (chat): "Lets go with A", and earlier "id like to go with a full track cover from the side, like normal tanks have."
It becomes the Experimental master only when Jim says so. The power system stays untouched. See
[revision 2](../../cad/body-v3/archive/concept-a-rev2-20261220/README.md).

## 2026-12-11 — Sponson hardware promoted to Experimental master

Jim approved the sponson assembly with keyed deck supports, replaceable ToF carriers and rub blocks, and separate six-way bay disconnects as the Experimental master. The exact reviewed assembly is saved at [Gladiator_Experimental.FCStd](../../MASTER%20MODEL/Experimental/Gladiator_Experimental.FCStd). The [design notes](../../cad/body-v3/archive/sponson-hardware-20261211/README.md) record open physical fit checks.

## 2026-10-15 - deck v3, one insert per rail, real 20 mm driver standoffs

Jim (chat): one heat-set insert on each rail for the deck; build the new deck; re-use the printed motor (driver) mounts and the mast; the driver mounts carry 20 mm standoffs (the CAD wedge model, build_drv_v5.py, uses
STANDOFF = 15, provisional); chamfer any hole that prints on the glass bed. Applied: cad/upper-deck/v3-20261015 (derived from the master deck; peg slots, slotted retention holes at (14|65, 83.5), wire holes, bed-side chamfers),
pegs moved onto the rails (the deck prints top-up), enclosure v2.3 with boards and fins shifted 5 mm along their normals, shoulders widened 4 mm, apertures cut as the swept path, chamfers on bed-side holes in the shell and switch enclosure.
Not decided: wire-hole positions (my placement), real standoff measurement, deck stiffness.

## 2026-10-15 - arch rails and switch enclosure

Jim (chat): nuts secure the rail feet; PETG will be used once a design is final; the portal rails still look like bridge towers, so use a geometric, strong, slim design (he suggested an arch with
mount points); the power switch must not sit in a 'hallway': a separate enclosure with an open rear for wiring that bolts securely to a mount point on the rails or on the body.
Applied as DRAFTS: cad/rails/v4-20261015 (elliptical arch, 8 x 6 mm band, peg-socket deck seat, shell hard points, right-rail switch shelf), cad/switch-enclosure/v1-20261015, enclosure v2.2.
Not decided: deck v3, retention (gravity or one slotted screw per rail), arch proportions, switch pin pitch and rating.

## 2026-10-14 - frame architecture: deck seats in the rails, shell is optional, switch on the frame

Jim (chat, with photos X:/Projects/Gladiator/V1 Complete): the foot screws all align but are hard to reach; the six upper-deck screws almost never line up at once, so the
upper deck should SIT IN the rails like the power board tray sat in its feet; the body is an optional add-on on hard points; charging may remove battery changes;
the power switch must be usable and mounted with or without the shell. The deck, board, mast and head already lift off the rails as one unit.
Applied as a DRAFT: cad/rails/v3-20261014/ (rails with peg sockets, hard points, wire ports, switch arm) and enclosure v2.1 (hood bolted to the rail hard points).
Not decided: deck v3 (pegs, wire holes), retention (gravity only or one slotted screw per rail), rail width, switch pin pitch and rating.

## 2026-10-14 - power switch on the body exterior (SUPERSEDED by the entry above: the switch is now frame-mounted)

Jim (chat): the switch holder is too insecure to operate through a cutout; mount the switch on the exterior of the body instead. Applied in enclosure v2: housing and removable bezel
on the front face of the front-right panel (cad/enclosure/v2-20261013/). Open: switch current rating, pin pitch, inline connector on the leads, ON-up marking.

## 2026-10-14 - antenna mounts: nothing recessed around the nut or flange

Jim (chat): the previous antenna design (master `AntennaPost`: O11 x 4 mm round pocket on the connector side) recesses the connector too much and is too difficult
to turn and tighten; the improvement applies to every antenna mount. Applied to enclosure v2 (rear wall mount) and to a replacement pylon, cad/antenna-pylon/v3-20261014/.
Rule: 2.0 mm land (SMA clamp limit about 2.2), flat on both faces, open flat zone of radius 11 mm around the axis, stiffness from ribs/spokes that start outside the zone.
Not validated on a printed part yet.

## 2026-10-13 - enclosure v2 direction

Jim (chat): the primary aim is to hide the wiring; the heatsinks stay exposed as a styled, efficient feature; let the INA226
poke out and work it into the look (wires will be routed); the S3 status light needs a light pipe or window; fix the antenna mount;
the open top shown in his photo is the working space the body must enclose; build v2. Evidence: the chat, and the concept review in
cad/enclosure/v2-20261013/README.md. Not decided: LED position, final panel attachment hardware after a trial fit, material.

## 2026-10-09 — mast end is FRONT

Jim: "we have been using the mast as REAR, and I want it to be FRONT"; update
notes, CAD, and firmware. Keep CAD coordinates and physical wiring fixed.
Current frame +Y forward, +X right, +Z up, rear-left origin; logical tracks
swap and both reverse polarity. Known chassis yaw rebase is180 degrees, not
a new IMU calibration. Mapping and mechanical limitations: ../ORIENTATION.md.
This decision does not approve new deck machining, mirrored print parts, or
a centered head-travel redesign. Earlier dated directional labels are historical.

## 2026-10-03 — round-3 coupons: screen pocket and sideways nut pocket

Evidence is in `measurements/mast-head.md`, "Round-3 coupon results".

- **Display frame pocket (R3a): Jim, "Screen is a good fit".** Keep the 62.5 x 29 board with 0.3 pocket clearance.
  Window alignment and the M2 corner pilots were not explicitly reported.
- **Sideways M3 nut pockets (R3b): the 1-notch 6.0 AF pocket.** Jim, "the sideways nut block fits 1".
  Matches the NUT_AF = 6.0 already in `build_head_v04.py`; no change.
- **GH44 receiver register: cut through the plate, not a recess.** R3c printed the 1.6 deep recess about 1 mm shallow
  facing the bed (Jim, eyeball; cause unconfirmed, roof sag suspected). Jim chose the through-window from four options.
  Carrier key and outline unchanged. Jim declined a confirming coupon ("we dont need to spend plastic on that"), so the
  through-window is unproven until PLATE3 prints; the check is the same drop-in of the blank carrier key.

## 2026-10-01 — head v0.4 design inputs settled by the round-2 coupons

Evidence is in `measurements/mast-head.md`, "Round-2 coupon results" and "follow-up answers".

- **Neck collar key: the 1-notch version, 0.10 clearance to the mast flat.** Jim: "Just go with
  one." Re-tested by feel after he first reported the opposite, and it matches the printed solids.
- **M3 captive-nut pockets: 6.0 across flats modelled.** H5, "perfectly".
- **Pulley spacing: a tension slot about 2.5 mm long centred near 39.7.** The belt was tightest
  about midway up a 37.5-42.0 slot (an eyeball position).
- **Drive: 60T on the servo, 40T on the head**, and the 2-notch groove, from the 09-22 work.
- **Pan servo drawn from the real numbers**: spline top 32, case boss top 28.5, ear underside 17.5,
  body 22.7. The old 13.2 and 8.3 are not used.
- **Settled later the same day by the final coupon plate (Jim):** spindle post **20.05** (H3b, "two
  notch post wins"); M2 thread-forming pilot **2.35** (H4b, "right in the middle between 1 and 2");
  horn pocket clearance **0.15**, the snug one (H6, "one notch horn pocket").

## 2026-09-30 — the printed v2 mast tube is the mast

Jim: "the taller v2 tube. We are not buying a tube, drop that." The v2 tube (top Z 130, from
`cad/build2-20260927/`) is on the robot. The earlier suggestion to buy a Ø20/Ø12 aluminium or
carbon tube is withdrawn from `docs/print-plan.md` and `docs/GLADIATOR_DESIGN.md`. The head
designs to this tube. Its index flat was checked against both the master and the printed STL:
0.9 deep, 8.0 wide, on the rear, running 15 down from the top.

## 2026-10-21 — Round 5 styling, original structural CAD preserved

Jim selected curved scuta and a lightning-bolt aquila from the styling guide, requested firmly mounted insets and a more detailed eagle, and authorized adaptations needed to make the CAD work. The implementation must remain a separate version and preserve the original CAD and existing structural/fit interfaces. Review implementation: cad/v2/enclosure/round5-20261021/. New insert calibration and physical accessory testing are not accepted results.

## 2026-10-22 — SD card and Jim's SAFE/material presets

Jim confirmed these prints will run from SD card and explicitly requested his EnderNeo SAFE settings and the separate silk filament settings. Use full inherited presets, preserving the SAFE start-code checker; apply necessary layer/support/orientation changes per plate. The incoming M2 inserts have not been measured yet; no bore or retention result is accepted by this decision.


## 2026-10-22 - Round 5 calibrated M2 bores and print status

Jim accepted the coupon 2.8 mm M2 heat-set bore and requested all affected CAD/prints updated. Decorative tablets and red shields/crest are printed; silk remains, and the white insets need reprinting using the stronger v2 (plate 04B). Keep Neo SAFE and separate silk profiles, SD/LCD colour pauses. LED window remains open; cover is optional. No additional LCD diagnostic is required by Jim. Production derivative: cad/v2/enclosure/round5-calibrated-28-20261022/. Earlier structural geometry and insert sizes remain preserved.


## 2026-10-22 - Keep both front panels together; preserve structure

Jim: print both front panels at once, save time without compromising structure, with all day tomorrow available for shells. Single-panel variant is optional. Implemented only a panel support-layout change; all model geometry and structural extrusion settings retained. Current combined shell package is in the calibrated derivative shell-time-optimized/.

## 2026-10-30 - Mast wiring inside a closed tube

Jim selected: "Keep wires inside a stiff tube; feed leads through with a pull cord." Develop the closed-tube alternative to the full-length lay-in slot. Isolated CAD review at cad/head/v2-mast-20261028/closed-tube-review-20261030/. This decision does not accept the optional internal bolt guard, a connector clearance, physical strength, or a print release.

## 2026-10-30 - Retain the slotted mast tube for now (supersedes earlier closed-tube choice)

Jim: "Lets keep the slotted tube for now." The original v2 slotted tube remains current. The closed-tube candidate is only a retained alternative. Continue reviewing other head improvements; no new head geometry or print release accepted by this instruction.

## 2026-10-30 - Head review scope: tilt balance and tensioner only

Jim: "Lets do 1 and 2, leave the rest currently." Implement the compact tilt-balance revision and correct tensioner screw reach. Retain the slotted tube and leave yoke passage, pan indexing, stop/reinforcement proposals and firmware currently unchanged. Implementation and verification are recorded in cad/head/v2-mast-20261028/balance-tensioner-20261030/. No physical result or print release is implied.

## 2026-10-31 - PRINTER HARD LIMITS (2026-10-31)
Decision (Jim): no G-code may contain a retract over 2.0 mm anywhere, move off the 220 x 220 bed, or use
a bed shape over 220. Enforced by `~/bin/check-ender3-start.py` v2. Cause: the inherited 34 mm end
retract destroyed the direct-drive hotend. `EnderNeo SAFE` end G-code + bed fixed the same day.

## 2026-11-01 - Mast tube solid (supersedes 2026-10-30 "retain the slotted tube")

Jim: remove the rear lay-in slot and make the v2 tube solid; keep the bottom wire window (Z 24-36, +Y) and add a matching
top window (Z 90-102, +Y, inside the body under the top panel). Wires feed through the bore. Applied as release step 3
(`cad/head/v2-mast-20261028/release/`, 02_Mast_Tube_v2_Solid.stl). The slotted tube is superseded. Not physically validated.

## 2026-11-01 - Masthead v2 has a single release build

Jim asked for one source: `scripts/build_head_v2_release.py` builds the current head in `cad/head/v2-mast-20261028/release/`
by applying, in order, balance/tensioner, pan-lead path, solid tube, yoke taper (and later the screen-frame steps). The patch
folders are superseded. Future changes go in as new numbered steps in that script, never a new folder. All print STLs get
0.5 mm bed chamfers.

## 2026-11-01 - Tilt yoke tapers

Jim: the yoke plates sat on 5 x 6 / 3 x 6 mm of their columns with flat ledges that needed support. 45 degree tapers under
every ledge (joints 30 -> 89 mm2 and 18 -> 59 mm2), no supports. Tilt range unchanged in CAD (-40..+36). Release step 4.

## 2026-11-02 - Side board: 40 x 60 perfboard on the v06 screen frame

Jim found a 40 x 60 perfboard that fits the v06 frame unchanged (centred, flat on the -X rail face, solder side out, factory
corner holes 2.0 mm in). Inserts pressed into the frame without pockets filled with plastic, so the frame is reprinted with
4 M2 heat-set pockets (2.8 x 4.5): 08_Screen_Frame_v06_Pockets_40x60.stl, release step 7. Supersedes the v07 posts (step 5)
and the v08 cut 30 x 61 board (step 6). Reaching the tilt horn screw needs the board off or a 6 mm hole on the tilt axis.

## 2026-11-03 - Fasteners in final parts: heat-set inserts and captured nuts, so parts can be taken apart

Jim (after the v1 rotor's M2 self-tap hole was damaged on disassembly): "I want to make these and pretty much everywhere
else able to take heat sets, in the future. Even if the hole is deeper. The point is to be able to assemble and disassemble
the final pieces." And: "I also particularly like the inset nut capture we have been using, that is a great way to use metal
on metal clamping force on these prints."
Rule for new and reprinted final parts:
- Every screw that is undone for service goes into a metal thread: an M2 heat-set insert (2.8 bore, depth insert + 0.5,
  4.5 for the current inserts, pocketed in CAD, never pressed into plain plastic) or a captured hex nut in an inset pocket
  (M3: 6.0 AF, 2.6 deep, the tested pocket). No self-tap pilots in printed plastic for service joints.
- Make room for them: add a boss, thicken the wall, move the screw circle or deepen the hole rather than drop the insert.
- Prefer captured-nut pockets where a clamp or through-bolt takes load (metal on metal clamping).
First known part to change: Pan_Rotor (current pilots 2.35 at r 18.8 have about 1.5 mm walls, too thin for a 2.8 bore).
Existing printed parts stay as they are until reprinted.
Same day, Jim: the servo ear screws (Tilt_Yoke ear plate and Pan_Servo_Carriage, now M2 self-tap pilots) get M2 heat-set
inserts at their next revision.

## 2026-11-03 - Horn hub recess: taper it out along the arms, keep the clamping roof

Jim: the horn's round hub tapers down into the arms like a flat pyramid, so the horn does not go fully into the pocket. Fix:
taper out the edges of the circular hub recess on the interior, servo-facing side, extending the circular pocket along the
arms. "We need to retain the ability to clamp with the servo horn screw": the roof and the centre hole are not changed, and
the recess is NOT opened into a through hole. Jim sands the printed Pan_Drive_Pulley and GH44_Tilt_Receiver this way; the CAD
follows at the next revision (both use the same horn plate drive).

## 2026-11-04 - Servo body openings 12.75 x 23.8; tilt yoke ear plate 8 mm

Jim: the pan servo "only just" went into the carriage ("3/4mm wider and at least 1mm longer"), and the tilt yoke snapped
putting the tilt servo in ("Only one of the arms for the servo holding enclosure survived"). SG90 body openings in printed
parts are now 12.75 x 23.8 (was 12.0 x 22.8, the old "tested opening"). A servo-holding plate printed upright is at least
8 mm thick where room allows; 3 mm bars round a servo opening are not enough. Applied as release steps 8-10.

## 2026-11-04 - Side board pockets 54.5 mm apart along the board

Jim, on the printed step 7 frame ("the heat sets to hold the new mast power distro board"): "the heat set holes are about 1.5mm too far apart. Bring each in by .75".
Asked which spacing; Jim: "Along the 60 mm length". Each pocket moves 0.75 mm toward the middle of the board:
56.0 -> 54.5 mm apart along the frame, 36.0 across unchanged, pockets still 2.8 x 4.5. Release step 11,
08_Screen_Frame_v06_Pockets_54.5x36.stl (replaces ..._40x60). Implies the board holes are about 2.75 mm in from its short edges.


## 2026-11-06 - Masthead accessory PDB connector orientation and input

Jim: female sockets face inward through the screen frame opening. Latest correction: "both horizontal, sorry" —
GND5 bottom/carrier and 5V5 top/carrier; this supersedes previous vertical 5V wording. SDA3 and SCL3 stay vertical
near the screen. Input selected as JST-XH 4-pin tied to two 2-pin connections, with position not yet chosen.
Exact connector variant, pin order and split location are not established. Jim proposes recessed labels on the next
holder's interior faces. The revised hole holder has not yet been printed; no mounting-fit success is inferred.


## 2026-11-06 - Masthead PDB plug-in service method

Jim plans to unmount the PCB from the screen holder to plug in its connections, then remount.
Input placement need not provide mounted insertion/finger access. This does not waive installed plug or wire clearance,
service slack, electrical connection verification or motion testing. JST input location remains undecided.


## 2026-11-06 - Masthead PDB input entry direction

Jim confirmed the four-pin JST-XH connector is straight, mating perpendicular to the PCB. Existing straight reference orientation matches. This does not select a final board location or establish exact supplied housing dimensions.


## 2026-11-06 - Final photographed masthead PDB configuration

Jim: "this is the config ill use" (latest clipboard image). GND is the longer 11-socket strip; upper 5V strip has 10.
SCL four-socket strip is closer to power outputs, SDA four-socket strip closer to board edge, with buffer space.
Straight JST-XH placement/orientation follows this final image, which supersedes earlier comparison photographs and 5/5/3/3 counts.
Exact pin-hole rows/columns and connector center have not been confirmed as measurements. See reference/masthead-power-board-20261106.


## 2026-11-06 - Cut-down PDB selected for board build

Jim: "the cut down layout is our best bet" and "Ill follow the cutout plan". Select GND B4-F4 (5),5V B11-F11 (5),SCL N10-Q10 (4),SDA S8-S11 (4), with straight JST-XH in right-hand gap. This supersedes the earlier full-length/outer-column placement experiments. He has tested loose parts as far as practical and will build the board next; do not infer that soldered-board or full-wire motion fit has passed.

## 2026-11-06 - Working screen/laser supplies and second-deck bus grouping

Jim confirms no four-pin cable has been made, and both the installed ST7789 screen module and SEN0628 receive5V. This records existing hardware, not verified SDA/SCL logic levels. His Extend SDA SCL Rows chat specifies four rows each for SDA/SCL with two empty rows between on the same breadboard half. Actual row numbering/occupancy is not supplied; proposed loom colours and contact labels remain a plan.

## 2026-11-06 - Actual JST order, colours and one-row bus buffer

Jim: "with the connector facing down, left to right, is 5v, gnd, scl, sda".5V yellow, red VBATT, SCL green, SDA blue. This supersedes the earlier proposed order/colours. Do not map this handling view onto a CAD axis or manufacturer numbering without evidence. Top-deck buses assembled with one buffer row because C6 blocks access to another. Masthead board and primary PDB hookup reported finished; cable completion/electrical tests unreported.


## 2026-11-09 - Pan stack clamp: M3 screws into captured nuts, ring merged into the pedestal (release step 12)

Jim: "My rotor is not retaining well to the pedestal. We need to redesign the rotor, ring, pedestal connection to be more robust
and reprint them". Design (Claude, under the 2026-11-03 fastener rule), not yet confirmed by Jim:
- 4 x M3 x 10 socket head from above, counterbored flush (6.2 x 3.2) in the pedestal base, into 4 M3 nuts in sideways slots
  (6.0 AF x 2.6, the tested pocket) in a new rotor flange (r 24.5 above Z 163.3; lower body r 21.5 and both 32.35 seats unchanged).
  Bolt circle r 20.75 at 45/135/225/315 (was M2 self-tap at r 18.8).
- The Pan_Retainer ring is merged into the pedestal: base Z 174-180 (6 mm), underside = old ring (14.5 bore on the bearing outer
  race) + old r13 pocket. Reason: the drive pulley is 1 mm above the base top, so heads must be counterbored, and a 3 mm base
  cannot take a 3 mm head. The old ring must not be fitted with the new parts.
- Rotor growth is limited by the neck arm (r 22.5, Z 151-163) and the servo pad / carriage (r 25.5 / 26.0 to Z 168): the flange
  only exists above Z 163.3 (45 deg cone), max r 24.5.


## 2026-11-09 - Pan stack clamp rev 2: ring stays its own piece, pedestal unchanged (supersedes the entry above)

Jim, on the M3 version (ring merged into a new pedestal): "No, lets retain the ring as its own piece. It is easier to print replacements. Id also like to be able to replace this rotor and ring independently, without dissabmpling the pedestal and mast head."
Claude's reading: the pedestal (with the yoke bolted to it) must not need replacing, and the rotor and ring are the parts to
reprint. Design (Claude), not yet printed:
- Pedestal unchanged; its r 18.8 holes re-used. Ring = the Pan_Retainer shape split into 2 identical halves (0.3 gap), so it
  slides out sideways with the head on the post (rotor and ring both encircle the wires that run up the post).
- 4 x M2 x 20 pan head into M2 nuts in side slots in the rotor (4.5 AF x 3.0, Z 162.8-165.8, below the upper bearing seat where the
  wall is 6.5 mm), through 2.6 holes. Rotor outside unchanged. The M3 version (commit 211a6c3) is withdrawn.
- Known limit, unchanged from before: M2 heads (1.6 tall) sit in the 1.0 mm gap under the drive pulley and clear it only at
  C >= 41.5.
- Jim 2026-11-09, asked whether to keep the split ring or go back to one piece: "Keep it split".
