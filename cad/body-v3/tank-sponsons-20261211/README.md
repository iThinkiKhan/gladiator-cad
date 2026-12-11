# V3 experimental r4 - tank sponsons (2026-12-11, Claude). Concept massing, not for print. Not committed.

Jim, verbatim: "Im thinking it makes more sense to build out over the tracks for extra space, like a typical tank does"

Built on third deck r3 (`../third-deck-rear-sensor-20261210/`), which opens `MASTER MODEL/Experimental` read-only.
Output: `Gladiator_V3_Experimental_Sponsons_r4.FCStd` (group `ThirdDeck_r3`, relabelled r4). Sheet: `V3_Sponsons_r4_sheet.png`.
Build: `xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r4.py` (~38 s), then `python3 label_r4.py`.

## r4 changes (on r3)
- HULL TOP (replaces the main deck):
  - Full width over both tracks, X -50..129 (the track outer faces), Y -6..140. Outer strips run on to Y 146.5, so the
    front cradle pillars land on it.
  - Z 54.5-58.5, one print 179 x 152.5.
  - Cut round the driver wedges, which dip to Z 50.1 outboard.
- SPONSONS L/R: closed bays over each track, Y -6..146.5, 2.4 mm walls.
  - Fender floor at Z 14, 7 mm above the track top (Z 7). Open top: the hull top is the lid.
  - Inside 45.2 x 147.7 x 38.1 mm, 254 cm3 each after the wedge cuts. Prints 50 x 152.5 x 40.5.
- Kept from r3:
  - S3 at its V2 spot; the third deck; the rear ultrasonic (beam still clear).
  - Power board on the hull top over the right track. The left side over its track is free.

## Checks
- Every piece clears the solid parts and fits the bed.
- Only the R9 *trial* driver-feed wires D01-D04 cross the sponson inner walls / hull top.
- Beams as r3: the rear beam crosses R9 trial routes P03, I03 and I04 at the chassis back.

## Option, not modelled
One HC-SR04 in each sponson's rear end, over its own track (`sweep_sponson.py`). The wheel is modelled as a box, so this
is conservative.
- At the hull's back edge (Y -8, Z 44): the rear wheel blocks 16 % of the beam.
- Pushed back to Y -20 (a 14 mm fender nose): beam clear, tilt 22°, **54 % of the floor behind that track**.
  The centre sensor sees 0 % there.
- Jim said one sensor per end for now, so this is a choice for him.

## Open
- Sponson fixing to the chassis/frame (rail-foot M3s or hull-top hanging) is not designed.
- What goes in the bays.
- The hull top now sits under the driver boards: check their venting.
- Mud-guard lips to the full track length (Y -24..164) are not added.
