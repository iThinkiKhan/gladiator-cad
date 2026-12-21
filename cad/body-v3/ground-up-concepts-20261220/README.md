# Ground-up body concepts, 2026-12-20 (Claude)

**Status: concepts only. Nothing here is ready to print. The experimental master was read, never written.**

## Jim's words (verbatim)
> lets make sure github is current and then start designing the new body. We should incoporate sponsons from the beginning, not afraid to scrap and alter our current design as needed. We have learned many lessons - lets incoporate them into the new design, not be held back by what we have. A couple notes we havent incoporated yet: Make holes in pedestal bigger to accomodate screwdriver going deeper / Difficult to andlge pan servo wires downard through mast / Tilt yoke screw redesign - capture nut on wrong side. May prefer an actual axle. / Lets just do concepts for now, and once we settle on something it can replace the current experimental design. I think the mast need be largely unchanged, except for another locking mechanism to prevent twisting. The current rail design is pretty optimized, but can be slightly raised for more battery access. We can use the current experimental design on cad lab to begin. Lets do a new ground up design with all the lessons weve learned, incoporating sponsons for encoder and ground facing sensors and giving us much more interior and exterior space to work with. The current power system will stay untouched.

> id like to go with a full track cover from the side, like normal tanks have. The drop down is useful and stylish

## Pictures
1. `1_Three_Body_Concepts.png`: A Broadside, B One-piece tub, C Casemate
2. `2_Concept_A_Layout.png`: A, where everything goes
3. `3_Track_Skirts_and_Encoder.png`: the full track skirts
4. `4_Mast_and_Head_Fixes.png`: pedestal holes, pan wires, twist lock, tilt axle

Models: `ConceptA.FCStd`, `ConceptB.FCStd`, `ConceptC.FCStd`, `ConceptH.FCStd` (mast and head).

## Shared by A, B and C
- Rail tops Z 64.5 (r6: 54.5). Arch underside Z 44 (r6: 24, about 2 mm above the cells, so the outer two cells cannot lift out once sponsons close the sides). Checked path: lift 21, slide in, straight up.
- R9 power cassette, battery holder, motors, V2 chassis holes, mast tube position and low cross-bolt: unchanged.
- Four VL53L1X floor sensors in the noses, tilted 20 deg.

## Concept A (recommended)
- Spine (raised rails + mast socket), two sponsons X -59..0 and 79..138, each hooked over the rail top with 3 x M3 from above.
- Boards move into the sponsons: S3 + left driver on the left, power board + right driver + speaker on the right, C6/IMU board upright in the rear bay (its IMU axis map would change). Battery lid carries no wires.
- Track skirts: one flat print, used on both sides (turned round). 3 x M3. Round hatch at each wheel: the drive-wheel hatch carries the AS5600, the idler hatch is blank. Magnet plug goes in the 11.3 mm hub hole.
- 197 mm wide (r6: 179), 190 long. Sponson interior about 720 cm3 (r6: about 500).

## Mast and head (on the real parts)
- Pedestal and yoke-base tool holes 7 to 10 mm, full depth to the screw heads. 10 mm just clears the belt; 12 does not.
- New mast window faces the pan servo (225 deg) and slopes down into the bore; two ribs on the neck make a gutter. Replaces the front-facing Z 90-102 window.
- Twist lock: collar on the deck, V shoe pushed by one M3 into a V groove in the front of the mast.
- Tilt pivot: 8 mm flanged axle from outside, 2 x M2 into heat-sets in the yoke. No nut. No clash from -30 to +30 deg of tilt (axle parts only; the carrier, screen and camera were not included).

## Checks run
- A, B, C: no overlaps between the drawn parts; floor-sensor beams blocked by nothing; every printed part fits 220 x 220 x 250; outer-cell path clear.
- A: skirt to track 4.6, to drive wheel 2.6, chip to magnet 1.0, hatch heat-sets all with 1 mm solid wall.

## Not verified
- **Track and wheel geometry.** The master has wheel centres 150 mm apart and 38 mm wheels, which is wrong. These concepts use the R9 motor axes (Y 120 left, Y 21 right, Z -16.5) and idler axles, with a 54 mm drive wheel scaled from Jim's caliper photo. Photo scaling gives 99-105 mm between wheel centres, the CAD axes 107-109.
- **Floor height** Z -42 is an estimate (master: -36). Skirt ground clearance (12 mm) depends on it.
- How far the hub face sits out from the deck edge (taken as 50 mm).
- BTS7960, power board, speaker and VL53L1X are envelopes, not measured boards.
- Wire routing, connectors, weight, centre of gravity, print time and supports have not been worked out.
- Encoder behind the wheel (geared, drawn on B) needs about 6 mm between bracket and track; photos suggest 4 to 7. Track-top roller (drawn on C) is the fallback.

## Rebuild
`freecadcmd export_refs.py` once (copies reference shapes out of the master, read-only, to `~/scratch_claude/ground_up/brep/`), then
`xvfb-run -a -s "-screen 0 2200x1600x24" freecad conceptA.py` (about 20 s each), then `python3 sheets.py`.
