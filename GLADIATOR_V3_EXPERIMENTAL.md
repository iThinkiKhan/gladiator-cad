# Gladiator V3 experimental (branch `gladiator-v3-experimental`, 2026-12-01)

Snapshot of everything current on cad-lab, made at Jim's request: "Push it to github as Gladiator V3 experiemental".
DRAFT. Concept parts are not measured and not for print. No print files (G-code) were added in this branch.

**Open:** `cad/body-v3/concept-20261125/Gladiator_V3_Experimental.FCStd` in FreeCAD 1.0
(the macro `Open_V3_Experimental.FCMacro` next to it sets the view). 3D page:
`cad/body-v3/concept-20261125/Gladiator_V3_Experimental_3D_viewer.html` (needs internet for three.js).

What is in it:
- Primary ECAD/MCAD assembly rev6, `electronics/redesign-20261130-charging/`: charging cassette v2 and its wiring
  (BMS, USB-C charger with its port forward, XT30, balance plug), step 13 neck, M2 rotor/split ring, camera case v4.
- Charging cassette v2: `cad/battery-cassette/charge-cassette-v2-20261130/`.
- Body v3 concept (new parts, coloured): sensor hub board, rear pod (speaker, amp, fuse, rear ultrasonic), one
  ultrasonic per end with its beam and a floor-coverage check, encoder envelopes, lift-off connector strip, harness
  routes, cover screws, USB-C plug keep-out. Details: `cad/body-v3/concept-20261125/README.md` sections 8-10.
- Masthead v2 release work in progress (step 12 pan clamp, step 13 neck, power-board review) and the shared docs in
  `docs/ai/`, as they were in the working tree.

Open items:
- drop-sensing layout (one per end for now; it sees 0% of the track zones);
- encoder model (the front motor has 3.5 mm free, the rear 15 mm);
- front sensor bracket fixing;
- BMS thickness.

Photos: EXIF (including GPS) is removed from the phone photos in this branch.
