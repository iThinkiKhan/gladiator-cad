# Gladiator V3 experimental (body v3 concept): tidy wiring, room for new parts (2026-11-25, rev 2026-12-01, Claude)

**Open this:** `Gladiator_V3_Experimental.FCStd` (FreeCAD 1.0). In Jim's RDP session on cad-lab:
`DISPLAY=:10 XAUTHORITY=~/.Xauthority setsid nohup freecad "$PWD/Gladiator_V3_Experimental.FCStd" "$PWD/Open_V3_Experimental.FCMacro" &`
It is the primary assembly rev6 (`electronics/redesign-20261130-charging`) plus the part `BodyV3_Concept` (all new
parts, coloured). Latest changes: section 10. Older outputs (30 Nov) are in `superseded_20261130/`.

**Status: DRAFT concept for Jim to react to.** A concept CAD model now exists (section 8): simple blocks, not printable
parts. No real part, rail, deck, firmware or print file was changed. Positions marked "concept" are placements to discuss, not measured or checked.

Jim, 2026-11-25: "I have additional components to integrate, like a speaker, amp, ultrasonic drop
detection, rotorary encoders etc. I want to be able to neaten the wiring and make space for more
components. Im also considering revising the deck/rail design to assist, or using the current hard mount
points to that effect. I only needed 1 mount point on each side for the cover, last time I had that on."

Inputs:
- ECAD/MCAD model, assembly rev 6 (`electronics/redesign-20261123/Gladiator_Redesign.FCStd`). Part outlines
  were read from it into `cad_rev6_bboxes.json`; hard points come from its `mechanical-interfaces.json`.
- Jim's photos of 25 Nov (`photos/`, also in the NAS gallery `X:\Projects\Gladiator\Photos\`), plus the
  older photos in that gallery.
- S3 pin map: `src/BoardConfig.h` in the PC firmware.

Files:
- `layout_now_vs_proposed.png`: top view, now against proposed. Real CAD positions; proposed items are concept.
- `photos_annotated.jpg`: 25 Nov photos 2 (left side) and 3 (right side) with callouts.
- `build_concept_figures.py`: makes both figures (`python3 build_concept_figures.py`).

## 1. What the photos show

1. **About 25 single Dupont jumpers loop 30-60 mm above the deck** (photo 2 #2, photo 3 #8). The S3 expander
   sits at the rear left and both driver control headers are at the front, up on the 45 degree wedges, so
   every control wire climbs and arcs. Most are 117 or 220 mm stock used for shorter hops; the spare
   length stands up as loops.
2. **C6 and the BNO08x sit on a loose mini breadboard** with two caps (photo 3 #1-3). Breadboard and
   single-pin Dupont contacts are the weak point: the 21 Nov IMU resets were a bad ground wire.
3. **Power leads hang outside the body**: the inline fuse holder and a JST lead dangle off the left side
   (photo 2 #3, #7).
4. **The deck is full.** Front 50 mm: mast and both drivers. Rear 90 mm: S3 + expander (48 x 74) on the left,
   breadboard (36 x 46) on the right. Below the deck: the open 4-cell 18650 holder and the power board tray.
   Rule from `docs/components.md`: nothing may be fixed over the battery unless it lifts away with the deck.
5. **All six rail hood inserts (three per side) sit unused with the shell off** (photo 3 #5), and the two
   legacy antenna-pylon inserts on the deck (X60/X76, Y10) are free.

## 2. What stays (verified, do not disturb)

- Arch rails v4 as installed, and deck v4.1 (Jim, 2026-10-16: perfect fit). Pegs, slots, retention inserts
  and the mast bore that locates the deck stay as they are.
- The upper unit (deck, S3, drivers, mast, head) lifts off the rails as one piece. Keep that.
- Mast at the front (+Y). The robot tips toward the mast end, so new weight goes low or at the rear.
- M2 heat-set pockets (2.8 x 4.0) or captured nuts on every service joint; first prints in PLA.

## 3. Proposal

### A. One cable per device, and one unplug plane

- Replace single jumpers with **one multi-pin cable per device**, cut to length, in a keyed housing
  (2.54 Dupont multi-pin housings or JST-XH): left driver, right driver, mast trunk, sensor hub, amp,
  each drop sensor, each encoder. Keep the colour code already in use (green SCL, blue SDA, white/purple
  UART and driver control, orange/yellow 5V, grey/brown/black ground).
- **Lift-off plane:** everything that crosses from the chassis to the upper unit (motor power, battery
  feed, encoders, drop sensors) meets at **one connector strip** at the rear, so the upper unit comes off
  by unplugging a few connectors instead of tracing jumpers.
- Route: driver harnesses along the left and right deck edges to the wedges; the mast trunk goes down
  through the D10 deck holes and forward under the deck to the mast's lower wire window (Z 24-36).

### B. Keep the S3 expander as the signal hub; solder a sensor hub board

- The expander already breaks the S3 pins out to 3-pin G/V/S headers, which suit the new sensors and
  encoders. It stays where it is.
- Replace the mini breadboard with a **soldered 40 x 60 perfboard "sensor hub"** (Jim already uses this size
  on the head, pocket pattern 54.5 x 36): XIAO C6 and BNO08x in female headers, the IMU caps, and a soldered
  I2C + 5V/GND bus with one locking connector per branch. Concept place: X 42-82, Y 8-68 on standoffs, held
  by the two free legacy antenna inserts at Y10 plus new pockets (it covers the right D10 hole, which can stay
  open under the board for wires).

### C. New parts (concept positions; models unknown)

| Part | Concept place | Fixing | Notes |
|---|---|---|---|
| Speaker + amp + fuse | **Rear pod** behind the chassis, inside the hood's rear section (see section 8) | Pod arms on the two rail rear-foot M3s (8.7,10) and (70.3,10), under the chassis in place of the nuts | Changed after the CAD check: the hood wall and its insert bosses fill the rail outer face, so nothing fits there with the shell on. |
| Drop sensors | 2 front corners ahead of the tracks, 1 rear | Front bracket on existing chassis front slits / rail-foot M3; rear on the rear slots | Positions must be measured (anchors are not surveyed). See section 5. |
| Rotary encoders | At the motors: left motor front, right motor rear | Depends on type | If Hall quadrature on the motors, the leads follow the motor leads to the lift-off strip. |

### D. Hood hard points

Jim needed only one point per side for the cover. **Concept:** cover on the middle pair (Y59, Z45); the rear pairs
are spare. (The first draft put the speaker and fuse on the rear pairs; the CAD check showed the current hood's wall
and bosses sit right there, so they moved to the rear pod.) Which point the cover actually
used is not known yet (question 1).

### E. Rails and deck

- **Recommended: keep the rails and deck v4.1.** Everything above bolts to existing inserts and slots, so
  nothing proven has to be reprinted, and the deck does not have to come off the mast.
- Only if the bolt-on route runs out of room: **deck v5** = the v4.1 underside unchanged (pegs, slots,
  retention, mast bore) with a new top: hub pockets, harness channels with tie bars, a lift-off connector
  shelf, more pass-throughs. That means stripping the upper unit to swap the deck.
- Rails: no change is proposed. The foot screws are hard to reach and the rails fit as installed.

## 4. S3 GPIO budget (N16R8, from `src/BoardConfig.h`)

Used: 2, 4, 5, 7, 8, 9, 10, 11, 12, 13, 16, 17, 41, 42, 48 (LED); 19/20 USB; 43/44 UART0 for flashing;
33-37 octal PSRAM; 0, 3, 45, 46 strapping.
**Free: 1, 6, 14, 15, 18, 21, 38, 39, 40, 47 (10 pins).** Not checked: which of these the expander breaks out.

| New function | Pins | Notes |
|---|---:|---|
| I2S amp (BCLK, LRCLK, DIN) | 3 | Only if the amp is I2S. |
| 2 encoders, quadrature (A, B each) | 4 | S3 pulse counter (PCNT) hardware. |
| Drop sensors: shared TRIG + 1 ECHO each | 3 for 2 sensors, 4 for 3 | HC-SR04 ECHO is 5 V: divider, or use a 3.3 V part. |
| **Total** | **10-11** | 10 free. |

That is tight. To free a pin: wire the right driver's two enables together like the left (frees GPIO 11;
`RIGHT_SEPARATE_ENABLES` in firmware), or use I2C drop sensors, or put audio on another board.

## 5. Engineering notes

- **Power:** an amp at 3 W draws 0.6-0.8 A peaks from 5 V, on top of two SG90s, three ESP32s and the camera.
  The buck's model and rating are still unrecorded (QUESTIONS_FOR_JIM.md #4), and the past link drops were
  power. Give the amp its own feed from the buck output with a bulk cap, and know the buck rating first.
- **Ultrasonic drop sensing:** on hard smooth floors an angled beam reflects away and reads as "no floor"
  (false drop). Mount the sensors near vertical, far enough ahead of the tracks to stop in time. HC-SR04 has
  a blind zone of about 2-3 cm, so the sensor needs height above the floor. A drop stop must brake at once:
  the forward-release ramp added in S3 v18 (about 0.5 s) must not apply to it.
- **Coverage:** one centred front sensor misses an edge met at an angle; two front corners cover both tracks.
- **Rear sensor:** the rear drop sensor sits outside the current hood outline, so the shell needs a pocket
  or a cutout there.

## 6. Suggested order

1. **Answers to the questions below** (no hardware).
2. **Phase 1, no printing:** solder the sensor hub, make per-device harnesses, add the lift-off strip.
   Biggest tidy-up for the least risk.
3. **Phase 2, small prints:** hub standoffs/carrier, speaker + amp bracket (existing draft), fuse clip,
   harness tie bars, all on existing inserts.
4. **Phase 3:** drop sensor brackets and encoders, after measuring the front/rear anchors and choosing parts.
   Then firmware for the new pins.

## 7. Questions for Jim

1. **Cover:** which hood insert did the cover use on each side (front-most, middle, rear)?
2. **Part models:** amp, ultrasonic sensor (5 V HC-SR04 or a 3.3 V version; how many), encoders (on the
   motors, or a separate kind), and is the speaker the same 28 x 31 x 15 one?
3. **Wiring route:** keep the expander as the hub and solder a 40 x 60 sensor hub (recommended), or one larger
   carrier board for everything? Which perfboard sizes do you have now?
4. **Deck/rails:** keep rails + deck v4.1 and bolt on (recommended), or go to a deck v5 with the same underside?

## 8. CAD concept model (2026-11-25, later the same day)

Jim asked to see CAD of the proposal. `build_body_v3_concept.py` (run with
`xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_body_v3_concept.py`) opens assembly rev6 read-only, adds
simple concept solids in an `App::Part` "BodyV3_Concept", checks them against every visible rev6 part and the
current shell, renders views and saves `Gladiator_Body_v3_Concept.FCStd` (rev6 is not modified).

| # | Concept part | Where | Check |
|---|---|---|---|
| 1 | Sensor hub, 37 x 60 board (a 40 x 60 perfboard trimmed by 3 mm), XIAO C6 + BNO08x in headers, 5 JST-XH | Deck rear right, X46.5-83.5, Y8-68, on 8 mm standoffs at the free antenna inserts (60,10)/(76,10) + 2 new pockets at Y64 | Clear. A full 40 mm board does not fit: the S3 expander ends at X45.5 and the hood wall is at X85.6. |
| 2 | Rear pod: tray + wall, one print | Behind the chassis, Y-31..-1, X5.7-73.3; arms under the belly to the rail rear-foot M3s | Clear of rev6 and inside the current hood. The speaker cone faces the hood's rear wall (4 mm gap): it needs a grille there, or turn the speaker to fire down. |
| 2a | Speaker 28 x 31 x 15 | On the pod wall, cone rearward | Clear |
| 3 | Amp, MAX98357A size ASSUMED (18 x 20) | Front face of the pod wall | Clear |
| 4 | Inline fuse holder | On the pod tray, in front of the wall | Clear; gets the fuse off the outside of the body |
| 5 | Rear drop sensor, HC-SR04 size | Pod tray, PCB at Z8, cans down | Faces about 32 mm off the floor (HC-SR04 minimum is about 20 mm) |
| 6 | Front drop sensors x2, HC-SR04 size | Bar Y166-186 ahead of the front wheels (wheels end at Y164), over each track; arms under the belly from the front slits | Clear; outside the shell. Adds about 22 mm to the robot's length. Faces about 34 mm off the floor. |
| 7 | Encoders | Markers only at the left-front and right-rear motor ends | Type and place unknown |
| 8 | Lift-off connector strip, 6 x JST-XH | Under the deck rear, X19-60, Y2-18, Z37-46, hangs from the deck | Clear of the INA226 and tray |
| 9 | Harnesses | Schematic tubes only | Not checked |
| 10/11 | Cover screws on the middle inserts; rear inserts spare | Rails | - |

Outputs:
- `renders/` (plain) and `renders/labelled/` (numbered callouts, made by `annotate.py` from `renders/shots.json`);
  `now_vs_concept_rear_left.png` compares rev6 with every modelled jumper against the concept.
- `Body_v3_concept_3D_viewer.html`: one self-contained page (model embedded, three.js from a CDN, so it needs
  internet). Toggles for the shell, the rev6 jumpers, the head and an x-ray mode. Made by `mesh_export.py`
  (freecadcmd, global placements) + `make_viewer.py`.
- `BodyV3_Concept_parts.step`: the concept solids only, in the robot frame.
- `concept_build.log`: collision and shell-overlap results.
NAS copy: `X:/Projects/Gladiator/body-v3-concept-20261125/` (viewer page, README) and `cad-concept/` (labelled
renders, FCStd, STEP).

## 9. Revision 2026-11-30: one ultrasonic per end, charging cassette, encoders at the motors

Jim, 2026-11-30: "I want to use one ultrasonic at both the front and rear. We should be able to angle it to catch the
floor in front of both tracks. We have also designed a cassette for the bottom and the new charging circuit. Charging
circuits and the encoders have been purchased."

Changes to the concept model (same build script, rerun):
- **Charging cassette v1** (`cad/battery-cassette/charge-cassette-v1-20261130/`) and its two reference motors are copied
  into the model unchanged: front-left motor X4.5-44.5, Y103.5-136.5; rear-right motor X34.5-74.5, Y4.5-37.5; both hang
  33 mm under the chassis. Every concept part is now checked against them.
- **Drop sensing: ONE HC-SR04-size ultrasonic per end**, tilted 30 degrees, drawn with a +-15 degree beam cone and its
  floor spot. Front: on a bracket ahead of the shell (face 42 mm above the floor). Rear: on the pod tongue (34 mm).
  Red floor patches = 30 mm of floor ahead of each track.
  **Result: each beam sees 0% of either track's patch.** The spot is 21-26 mm wide and lands between the tracks
  (front X26.5-52.5; tracks are X-50..0 and 79..129). Reasons, in order:
  1. The beam is narrow: at this height the spot is about 2.5 cm across.
  2. To reach the track patches from the centre it must aim 55-60 degrees off vertical; smooth hard floors reflect
     the sound away at that angle (no echo, read as a drop).
  3. An ultrasonic reports only the nearest echo, so floor under one track hides a drop under the other.
  `coverage_plan_front.png` compares 4 ways (front shown, rear is the mirror):
  A one fixed ultrasonic (0%); B one ultrasonic on a small servo, mounted high, 3 aims (100%, but about 38 degrees off
  vertical at the tracks: carpet fine, smooth floors doubtful; one PWM pin shared front+rear); C one 8x8 ToF per end
  (VL53L7CX class, I2C, about 25% of each patch from the centre); D two fixed ultrasonics per end pointing down (100%,
  4 sensors, 5 GPIO). **Jim to choose.** A 10-minute bench test of B on his floors would settle it.
- The 25 Nov front bar is gone: the front motor and the cassette now fill the belly it ran along.
- **Rear pod fixing changed:** the rear motor blocks the old right arm. The pod now hangs on the LEFT rail rear-foot M3
  (8.7,10; the pod arm takes the nut's place) plus **one new M3 hole at (57, 5.5)** behind the rear motor (can
  1.7 mm below the arm). Nuts captured in the arms.
- **USB-C charge port** (the cassette's panel-mount female) on the pod, rear-left, low; its cable runs from the cassette
  bay's rear slot (about 15 cm).
- **Encoders** (purchased, model not yet recorded): envelopes at each motor's INNER end (the free end; the gearbox end
  is on the skirt). Front motor: 30 mm free. **Rear motor: only 7.5 mm to the cassette's rear-left bay (X27)**, so an
  encoder longer than about 6.5 mm there means narrowing the bay (cassette v2).
- Front ultrasonic bracket fixing is NOT solved: screw heads on top of the right outer slit at Y109-115 hit the mast
  base and the right rail foot (concept_build.log). Only matters if a front-centre sensor is kept.
- Everything else still clears rev6, the cassette, the motors and the current shell (concept_build.log).

Outputs refreshed: `renders/labelled/` (now includes `concept_bottom_labelled.png`), `coverage_plan_front.png`
(`coverage_plan.py`), the 3D viewer page (beams and red patches as toggles). The 25 Nov renders are kept in
`renders_20261125/`.

## 10. Revision 2026-12-01: Gladiator V3 experimental (cassette v2, primary rev6)

Jim, 2026-12-01: "i havent decided on that yet, stick with one per side for now. We have designed and integrated a v2
cassette. Bring the model up to current and pull it up for me in freecad on my rdp session using cli tools. Add in all
the newest features. Push it to github as Gladiator V3 experiemental"

- **Base is now the primary rev6 build** `electronics/redesign-20261130-charging/Gladiator_Redesign.FCStd`: charging
  cassette v2 + its wiring (U11 BMS, U12 charger, J8, J9), the step 13 neck, the M2 rotor/split ring and camera case v4.
  rev6's own grey cassette copies are hidden in the saved file; the coloured `Cassette_*` copies come from
  `cad/battery-cassette/charge-cassette-v2-20261130/Charge_Cassette_v2.FCStd` with its two reference motors.
- **Drop sensing unchanged: one ultrasonic per end** (Jim's choice for now). Still 0% of each track zone (section 9);
  options A-D in `coverage_plan_front.png` stay open.
- **USB-C:** the pod's panel port and its cable are gone. Cassette v2's charger port faces forward at the deck front
  (Y 140.8). `Keepout_USB_C_plug_path` (orange, see-through) marks the plug's path forward to Y 200; every concept part
  is checked against it. The front sensor bracket's cross piece passes 0.6 mm above it. The plug and cable sit in the
  front ultrasonic's beam while charging (robot parked, so harmless).
- **Front ultrasonic bracket arm** moved to X 59-65 to clear the charger fin (X 48.4-58.3). Its M3 fixing is still NOT
  solved (screw heads hit the mast base and the right rail foot; `concept_build.log`).
- **Encoders:** the build now searches the longest envelope (24 mm disc + board across the can) that clears at each
  motor's inner end: **front 3.5 mm** (the charger fin is in the way), **rear 15.0 mm** (then the cassette tray).
  So a front encoder longer than 3.5 mm needs the fin moved or the encoder on the gearbox end. Encoder model needed.
  The front encoder lead is drawn under the fin to the right outer slit.
- Rear pod kept as the concept for the speaker, amp, fuse and rear ultrasonic (now without the USB-C tab). Note: on
  2026-12-01 Jim told the cassette session to "hold off on the rear pod".
- Collisions: everything clear of rev6, cassette v2, the motors, the plug path and the current shell, except the front
  bracket M3 heads (as before).

Outputs: `Gladiator_V3_Experimental.FCStd`, `Gladiator_V3_Experimental_new_parts.step`,
`Gladiator_V3_Experimental_3D_viewer.html`, `Open_V3_Experimental.FCMacro`, `renders/` + `renders/labelled/`.

## 11. Revision 2026-12-04: unified V3 concept (third deck)

Jim, 4 Dec, after three quick sketches (`topdeck_sensor_sketch_20261204/`, `rise_sensor_sketch_20261204/`,
`third_deck_sketch_20261204/`): "I think that sensor range can be acceptable ... The neck is fixed to the mast. Lets plan
on going over the top of the driver boards with the mounts, rather than between the board and the standoff ... Lets try
to take a wholistic approach here, and begin to unify all of our experimental concepts into one v3 concept."

What changed in `Gladiator_V3_Experimental.FCStd` (the 1 Dec outputs are in `superseded_20261201/`):
- **Third deck** (`ThirdDeck_Plate`): plate Z114-118, about 52 cm2 of top face, just above the driver-board tops (Z110),
  notched round the driver fins. It is held OVER THE TOP of each driver board by that board's top standoff pair: a new
  10 mm M3 male-female standoff threads onto the existing standoff's male end through the board
  (`ThirdDeck_Standoffs_M3x10_over_board`). The board hole positions (3.5 mm in from the top edge and the ends) are
  ASSUMED. Seat bosses sit square to the 45 deg standoff axes.
- **Neck anti-twist:** the plate is cut round the neck column and its foot lug, so the lug keys the neck (fixed to the
  mast) to both driver mounts. This replaces the mast-base bolt Jim could not use.
- **Front ultrasonic** moved from the lower-deck bracket to the third deck's front edge: face 156 mm above the floor,
  tilted 12 deg, on an M3 pivot. Spot X -3 to 82: 3.7 % of each track zone (0 % before). The lower-deck bracket and its
  unsolved M3 fixing are gone. Its lead runs back over the plate and down the right side to the hub.
- Rear: unchanged (pod, 30 deg, 0 % of the track zones). The rear pod is still on hold (Jim to the cassette session).
- Clash check: every new part clear; no shell overlap.

Load path (why the standoffs are not taking it all as bending):
- Weight (plate + sensor + parts, tens of grams): each seat is square to its 45 deg standoff, and the plate ties the
  left and right pairs together, so vertical load goes along the standoffs (compression) like an A-frame. The plate
  must be stiff across X for this to hold.
- Pan twist: reacted by the neck lug into the plate and out to four standoffs about 50 mm from the neck: a few newtons
  each, as side load. Nylon is weakest here; brass standoffs in these four places would be stiffer.
- Bumps and tip-overs are the real peaks, not the static weight.

Not checked: neck/camera at other pan/tilt angles, the driver board hole positions, standoff lengths on the real robot,
rear end, shell changes needed for the third deck, wiring of parts placed on the deck.

## 12. 2026-12-04: one-body massing study (new direction)

Jim, after the third-deck concept: "Im not liking this design. Im starting to think maybe we need to design all of our
pieces as one body, rather than all these seperate pieces. We can think of it like printing the whole thing all at once,
and then break it down into mating interfaces for easy access and assembly."

His answers to the scoping questions (4 Dec):
- Absorb into the one body: rails + upper deck, driver mounts + third deck, pod/sensor/hub mounts. "disregard the
  shell/outer skin for now. Lets try to design our sensor pods and an additional deck or half deck as one unified
  design. We can pick and choose what we want to keep from V2."
- Mast: key it in the body (replaces the mast-base bolt).
- Access: "improving wire organization with an eye towards it from the ground up is a big part of this design and all
  the ecad work weve been doing. We dont need runners for everything, but we should be smart about where we are placing
  our components. This redesign gives us a lot freedom. S3 and power board do not need to be removed, just have clear
  access for their wiring and access for maintainence and alterations. Driver boards should stay in a good position to
  vent their heat." Battery cells must come out on their own.
- First step: massing study.

Massing study: `one_body_massing_20261204/` (`massing_v3.py`, `OneBody_Massing.FCStd`, sheet
`OneBody_Massing_Study.png`). Blocks only:
1. Frame (replaces both rails + the printed mast base, low mast socket), 2. wide main deck (wings over the tracks carry
S3 left, power board + INA226 right), 3. battery hatch (nothing on it), 4. driver cradles (v5 wedges kept + 4 pillars),
5. half deck at Z114 split at the mast (cut round the neck lug = high mast lock; front sensor + hub), 6. rear tower
(speaker, amp, fuse, switch box, rear sensor on top), 7. wire spine (gutters along the hatch, cross duct behind the
cradles, drop to the mast window, power riser).
Checks: every piece fits 220 x 220 x 250; pieces clear the kept parts; both beams clear every new piece (front crosses
the USB-C plug path only while charging). Coverage: front 3.6 %, rear 1.7 % of each track zone.
Open: mast low wire window faces forward (turn it?); hub cut-down vs 37 x 60; frame as 1 or 2 prints; joint details;
rail-foot M3 positions taken from the old rails, not re-measured. The V3 experimental model (section 11) is unchanged.

### 12.1 Massing r2 (same day)

Jim: "Get rid of the hatch, its okay to remove the top to access the cells. Im also not thrilled about the big rear pod,
lets try to make better use of that space"

`one_body_massing_20261204_r2/` (script `one_body_massing_20261204/massing_v3_r2.py`, sheet `OneBody_Massing_Study_r2.png`):
- No hatch: the main deck is solid (175 x 160); the whole top (deck + cradles + half deck) lifts off the frame for the
  cells, with one lift-off connector strip under the deck.
- No big rear pod: speaker, amp and fuse hang under the deck in the empty bay behind the battery; the speaker fires
  through a grille in the frame's rear wall. The rear ultrasonic is on a slim stalk + arm (kept out of the beam), and
  the v2 switch box sits on the frame's rear face.
- The sensor hub goes back to full 37 x 60 on the deck centre (IMU near the centre of gravity).
- Checks as before: all pieces fit the bed, clear the kept parts, both beams clear every new piece. Coverage unchanged
  (front 3.6 %, rear 1.7 %).
