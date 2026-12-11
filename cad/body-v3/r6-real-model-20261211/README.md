# V3 experimental r6: real model, candidate for MASTER MODEL/Experimental (2026-12-11, Claude). Not committed.

Jim, verbatim (2026-12-11):
- "Im thinking it makes more sense to build out over the tracks for extra space, like a typical tank does"
- "I think the motor mounts would move out too. We are better off with two sensors each side, and maybe not ultrasonics"
  - Mounts = the driver-board cradles; sensor = VL53L1X ToF.
- "drop the third deck too, we have plenty of space now"
- Mast twist: "Low socket only"
- "it can be inserted before the sides are mounted. im thinking the sides will be supported by hard points in the deck
  and on the rails.I am thinking I can actually reach it with current rail geometry"
- Side tabs: "Bolt into rails"
- "I like this experimental design better. Lets build it into a real model, and get ready for it take the place of the
  current experimental master model"

## Files
- `Gladiator_Experimental_r6_candidate.FCStd`: the candidate.
  - It is a copy of the master with the superseded concept parts deleted:
    - old P1 frame, main deck, cradles, both half decks, rear stalk;
    - wing S3, old hub placement, ultrasonics and their beams.
  - New groups `V3_Body_r6` (printed parts) and `V3_Electronics_r6` (boards, fasteners, beams).
  - The R9 trial wire routes and the old U3/U4 driver placements are kept but hidden (to re-route).
- `build_r6.py` builds it in about 40 s with `xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r6.py`.
- `label_r6.py` builds `V3_r6_sheet.png`.
- **MASTER is untouched.** To promote, copy the candidate over `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd`
  only when Jim says, keeping a single file there.

## Printed parts (all fit 220 x 220 x 250)
| Part | Size | Volume | Print |
|---|---|---|---|
| P1 Frame V3 (rails + mast socket, one piece) | 140 x 75 x 52.5 | 126 cm3 | as the one-body frame |
| P2 Hull top | 179 x 152.5 x 4 (16 with bosses) | 106 cm3 | flat, bosses up |
| P8 Sponson L / R | 188 x 52 x 40.5 | 106 cm3 each | fender floor down; noses solid at sparse infill; ToF slot roof is a 27 mm bridge |
| P9 Driver bracket x 4 | 50.5 x 20.6 x 18 | ~4 cm3 each | on its side |

## Joints
- **Frame to chassis.** Only proven V2 spots are used. Each screw has a tool bore from above, so the frame goes on
  before the hull top.
  - 4 x M3 at the V2 rail-foot holes (8.7,10) (10.3,127) (70.3,10) (68.7,127), with nuts under the aluminium slots.
  - 6 x M2 self-tapping into the existing chassis pilots:
    - the four V2 mast-base pilots (17.8/61.2, 111/128);
    - the two rear pilots (15.5/63.5, 15.8).
- **Mast twist lock (low socket only).**
  - M3 x 25 along X through the socket and the mast's existing 3.6 cross-hole at Z 13. Head pocket on the left, nut
    pocket on the right.
  - 8 mm tool holes through both frame legs. Fit it before the sponsons.
  - A 7 mm tool grazes each V2 rail line by about 1 mm in the model: check it on the robot.
- **Sponsons to rails.** 3 tabs per side bridge the 2 mm gap to the frame leg. M2 screws go from inside the bay into
  sideways M2 heat-sets at Y 21.9 / 58.9 (the V2 rail shell hard points) and Y 100, Z 40-45. The tabs have 45-degree
  gussets.
- **Hull top.** 16 x M2 go down into heat-sets:
  - 6 in the frame leg tops (Y 40 / 80 / 134);
  - 5 per sponson, in the corner and mid columns.
- **S3.** 4 printed 6 mm standoff bosses on the hull top at the V2 insert pattern (1.5/41.6, 8/72.1), each with an M2
  heat-set.
- **Driver brackets.**
  - The arm sits on the board's 9.5 mm strip beside the heatsink: M3 + nyloc through the board, slotted +-2 mm because
    the hole pitch is not measured.
  - Rear feet: 2 x M2 into hull-top bosses that hang into the sponson bay.
  - Front feet share the sponson front-column screws (one longer M2 clamps bracket + hull top + sponson).
- **Heat-sets.** 30 in all, all M2 with a 2.8 x 4 bore (+1 mm melt-out). Each one was checked for 1 mm of solid wall
  all round: all pass.
  - Frame: 12 (6 hull top, 6 sponson tab).
  - Sponsons: 5 each (hull top).
  - Hull top: 8 (4 S3, 4 driver bracket).

## Assembly order
1. Fit the frame to the chassis.
2. Drop the mast in and fit the cross-bolt through the tool holes.
3. Fit the sponsons and screw the tabs from inside the bays.
4. Slide the ToF boards into the nose slots.
5. Fit the hull top (16 x M2).
6. Fit the driver brackets and the S3.

## Checks
- No clashes between new parts or against visible references.
- All 4 ToF beams are clear; each covers 50.7 % of its track's floor zone; tilt 20.3 degrees.

## Placeholders / open
- VL53L1X module: the slot is sized for a 25 x 13 board. Wiring needs 4 XSHUT pins or a mux.
- Power board and hub: their hole patterns are not in the model, so they have no mounts yet.
- BTS7960 hole pitch: unmeasured, so the bracket holes are slotted.
- Wiring: the R9 routes are hidden and need re-routing for the new layout.
  - Wire passes: 2 x 12 mm (V2 deck bores), 2 driver-feed slots, and 4 x 10 mm over the sponson bays.
- Driver heat in PLA: open air with fins up; not measured.
