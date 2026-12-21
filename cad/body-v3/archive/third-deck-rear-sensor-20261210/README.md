# V3 experimental - third deck r3 (2026-12-10, Claude). Concept massing, not for print. Not committed.

Jim, verbatim: "Im not liking the look of our experimental model right now. Lets get the s3 back on the main deck. Drop
that wing. Lets commit more fully to the third deck - link up those two third deck pieces we have. Better yet, consider
how far we would have to extend the deck rearward from the mast to mount the ultrasonic sensor at an angle, covering our
the area in front of our rear tracks"

Source: `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd`, opened read-only. Jim's rule: that folder holds one
file, and he says when to update it. Output: `Gladiator_V3_Experimental_ThirdDeck_r3.FCStd` (group `ThirdDeck_r3`).
Sheet: `V3_ThirdDeck_r3_sheet.png`. Build: `xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r3.py` (~35 s), then
`python3 label_r3.py`. Sensor sweeps: `sweep.py`, `sweep2.py`, `sweep3.py` (numpy, ~8 s).

## Changes
- S3 back on the main deck at its V2 / deck v4.1 spot: X -2.4..45.6, Y 3..77, Z 64.5..92.8. Sensor hub back beside it
  (X 46.5..83.5, the 25 Nov spot).
- Main deck: the left (S3) wing and the rear stalk tongue are removed. The right wing is kept for the power board; open question.
- Third deck: one deck, Z 114-118, from the front sensor (Y 150) to the main deck's back edge (Y -6).
  - Two prints, split at the mast line so the deck still goes on round the neck with the head fitted.
  - The prints are linked by a half-lap each side of the neck, Y 101-125, with 2 x M3 into heat-sets each side.
  - S3 service window over its connectors (X 4-38, Y 12-66).
  - Rear pillars on the main deck's back corners.
- Rear ultrasonic: in a pocket in the deck's rear end. Face centre (39.5, 0, 108), 6 mm under the plate, tilted 26.8°
  rearward from straight down. The P6 stalk is gone.
- The r2 wire spine is hidden: its left gutter ran under the S3's spot. Re-route it with the wiring model.

## Answer: how far back the deck must reach
An HC-SR04 reports the nearest echo in its cone, so the beam's near edge on the floor sets when a drop is seen.
Target: near edge at Y -30, which is 25 mm behind the rear-wheel floor contact (~Y -5) and 6 mm behind the rear wheel.
- With the sensor face under the deck at Z 108, the beam clears the S3 and the main-deck edge only from sensor Y <= 6.
  The deck end then has to be at Y <= 0: **113 mm behind the mast centre at minimum**.
- **Chosen: deck end at Y -6** (flush with the main deck's back edge), **119 mm behind the mast**, tilt 26.8°.
- Rear floor spot: Y -29.9 to -128.8. It covers 53.6 % of the strip between the tracks behind the robot and 0 % behind
  each track. One centred sensor cannot reach behind the tracks themselves: they are 40-90 mm off-centre, and the spot is
  about 85 mm wide.
- Front unchanged: 3.6 % of each track zone.

## Checks (build.log)
- New pieces clear all solid parts.
- Remaining touches are R9 *trial* wire routes only: D03/D04 through the main deck, I01 at the left rear pillar.
- The rear beam crosses R9 trial routes P03, I03 and I04, which climb the back of the chassis.
  Those routes must come up inside the frame instead.
- The front beam crosses the USB-C plug path, but only while charging (as before).
- All pieces fit the 220 x 220 x 250 bed.
- The S3 top sits 21.2 mm under the third deck.
