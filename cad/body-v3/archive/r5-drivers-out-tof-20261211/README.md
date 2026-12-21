# V3 experimental r5 (2026-12-11, Claude). Concept massing, not for print. Not committed.

Jim, verbatim (2026-12-11):
- "Im thinking it makes more sense to build out over the tracks for extra space, like a typical tank does" (r4)
- "I think the motor mounts would move out too. We are better off with two sensors each side, and maybe not ultrasonics"
  - Asked which mounts: "Driver board cradles". Sensor: "VL53L1X ToF".
- "drop the third deck too, we have plenty of space now"
- Mast twist lock, asked after the third deck went: "Low socket only"
- "it can be inserted before the sides are mounted. im thinking the sides will be supported by hard points in the deck
  and on the rails.I am thinking I can actually reach it with current rail geometry"

Opens `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd` read-only. Output `Gladiator_V3_Experimental_r5.FCStd`
(group `R5`); sheet `V3_r5_sheet.png`. Build: `xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r5.py` (~36 s),
then `python3 label_r5.py`. ToF placement sweep: `sweep_tof.py` (<1 s).

## Layout
- HULL TOP: plain full-width plate, X -50..129, Y -6..146.5, Z 54.5-58.5 (179 x 152.5, one print), with a mast hole.
  It is the lid of both sponsons.
- SPONSONS L/R over the tracks:
  - Fender floor at Z 14 (7 mm over the track top), 2.4 mm walls.
  - Sloped fender noses run to Y -24 / 164, inside the track ends at -27 / 167.
  - 188 long, fits the bed. The bay under the hull top is 262.6 cm3 each; the noses stay closed.
- THIRD DECK: removed, together with the rear pillars, the lap joint and both ultrasonics.
- BTS7960 drivers (measured: board 49.5 x 51, heatsink 28, components 13):
  - Moved out over the tracks at Y 92-143. Flat, fins UP in open air, components down.
  - Mounted on the rear face only (Jim 2026-09-20): two end brackets each, with 8.5 arms on the 9.5 strips beside the
    heatsink. PCB underside at Z 74.5, 3 mm over the components.
  - Open sides for air; screw terminals toward the hull centre.
  - The old 45° wedge cradles and pillars are gone.
- S3 at its V2 spot, open from above. Power board on the hull top over the right track. The hull top's left rear is free.
- 4 x VL53L1X, one per track per end:
  - Face at (track centre X -25 / 104, Y -21 / 161, Z 40), 3 mm inside each nose end behind a conical window, tilted
    20.3° outward from straight down. FoV 27° full.
  - Floor spots: near edge 25 mm beyond each end wheel's floor contact (Y -29.8 / 169.9).
  - Each covers 50.7 % of its track's 50 x 30 floor zone. No beam hits anything.
  - The board is a 25 x 13 placeholder with a right-angle plug: the module is TBD.

## Checks (build.log)
- New pieces clear all solid parts and each other.
- Only R9 *trial* wire routes cross the hull top / sponson walls: driver feeds D01-D04 and S04/S05.
- All prints fit 220 x 220 x 250.

## Mast twist lock (low socket only) and sponson hard points
- M3 x 25 CROSS-BOLT along X through the frame's low mast socket and the mast tube's existing 3.6 cross-hole (Y 113, Z 13).
  Mast unchanged. Head in a 6.6 pocket left of the socket, nut in a 6.8 pocket on the right.
- 8 mm tool holes through both frame legs on the bolt line (`P1_Frame_r5_bolt_access`). The V2 rails leave the line
  open: a 7 mm tool rod grazes each rail by 12 mm3 (about 1 mm). Jim expects to reach it; check on the real rails.
- Fitted before the sponsons go on. Picture: `V3_r5_mast_bolt.png`.
- Sponson hard points: 4 bosses per sponson under the hull top (M3 down through the hull top, heat-sets in the bosses)
  and 2 tabs per sponson on the frame side faces at Z 28-40 (M3 sideways, heat-sets). Massing only, not detailed.

## Open
- Sponson hard points are blocks only: insert bores, wall thickness and which rail faces they land on are not detailed.
- Bolt access vs the real rails (1 mm graze in the model).
- VL53L1X module choice and I2C plan: all four share address 0x29, so use 4 XSHUT pins (S3 has 10 free) or a TCA9548A.
  VL53L1X is weaker on black or shiny floors and in strong sunlight.
- Driver wiring to the motors: the left motor is front, the right motor is rear. Route it through the sponson bays.
- The pan/tilt head was not swept against the drivers (fin tops at Z 104; head parts are above Z 150).
