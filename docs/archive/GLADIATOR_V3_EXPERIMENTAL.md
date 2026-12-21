# Gladiator V3 experimental (branch `gladiator-v3-experimental`, updated 2026-12-04)

Snapshot of everything current on cad-lab, made at Jim's request: "Push it to github as Gladiator V3 experiemental".
Updated 4 Dec with the unified V3 concept (Jim: "begin to unify all of our experimental concepts into one v3 concept").
DRAFT. Concept parts are not measured and not for print. No print files (G-code) were added in this branch.

**Open:** `cad/body-v3/archive/concept-20261125/Gladiator_V3_Experimental.FCStd` in FreeCAD 1.0
(the macro `Open_V3_Experimental.FCMacro` next to it sets the view). 3D page:
`cad/body-v3/archive/concept-20261125/Gladiator_V3_Experimental_3D_viewer.html` (needs internet for three.js).

What is in it:
- Primary ECAD/MCAD assembly rev6, `electronics/redesign-20261130-charging/`: charging cassette v2 and its wiring
  (BMS, USB-C charger with its port forward, XT30, balance plug), step 13 neck, M2 rotor/split ring, camera case v4.
- Charging cassette v2: `cad/battery-cassette/charge-cassette-v2-20261130/`.
- Body v3 concept (new parts, coloured): THIRD DECK on the driver-board top standoffs (over the boards), cut round the
  neck lug so it keys the neck against twisting; front ultrasonic on the third deck (156 mm up, 12 deg); sensor hub
  board, rear pod (speaker, amp, fuse, rear ultrasonic), encoder envelopes, lift-off connector strip, harness routes,
  cover screws, USB-C plug keep-out. Details: `cad/body-v3/archive/concept-20261125/README.md` sections 8-11.
- Exploration sketches from 4 Dec: `topdeck_sensor_sketch_20261204/`, `rise_sensor_sketch_20261204/`,
  `third_deck_sketch_20261204/`. The 1 Dec outputs are in `superseded_20261201/`.
- Masthead v2 release work in progress (step 12 pan clamp, step 13 neck, power-board review) and the shared docs in
  `docs/ai/`, as they were in the working tree on 1 Dec.

Open items:
- driver board hole positions and real standoff lengths for the third deck (assumed);
- neck/camera clearance at other pan/tilt angles;
- rear drop sensing (rear pod on hold; 0 % of the rear track zones);
- encoder model (the front motor has 3.5 mm free, the rear 15 mm);
- BMS thickness.

Photos: EXIF (including GPS) is removed from the phone photos in this branch.
