# Concept A, revision 2, 2026-12-20 (Claude)

**Status: chosen direction, still a concept. Not ready to print. The experimental master was read, never written.**

## Jim's words (verbatim)
> a. 106mm - b=45mm c  53. Lets go with A. Do some research into real vehicle and other RC designs so we can anticipate issues and design for them

a = wheel center to wheel center, b = underside of the deck to the floor, c = deck edge to the face of the drive wheel hub. c is used for both sides.

## Pictures
1. `1_Concept_A_Rev2.png` 2. `2_Lessons_Applied.png` 3. `3_Skirt_and_Encoder_Rev2.png`. Model: `ConceptA2.FCStd`.

## What changed from revision 1
- Geometry on Jim's measurements: idlers at Y 14 (left) and 127 (right), floor Z -45, hub faces 53 mm outside the deck. Width 203 (was 197).
- Skirt: no hatches. One plain flat print, same both sides. Tongue on top, two M3. Comes off by tilting the bottom out 4 deg and pulling down (checked, no contact). No inward ledge along the bottom.
- Encoder: own mount ("cheek") in a pocket in the sponson wall, 2 x M3 with about 1 mm of adjustment. The board slides in sideways. It stays in place when the skirt comes off. Centering tool: plate in the sensor slot, pin in the 11.3 mm hub hole.
- Sponson floor raised 4 mm: 8 mm above the track. No holes in the floor; the encoder lead goes through the mount into the bay.
- Sponson to rail: three drop-in dovetail keys plus the three M3 from above. Flange screws moved to Y 20, 60, 134 (Y 12 cut into the foot-screw shaft in revision 1).
- Drivers: air intake slots low in the outer wall, printed grille over the fins.

## Checks run
- No overlaps between drawn parts; floor-sensor beams clear; outer-cell path clear; all parts fit 220 x 220 x 250 and are single valid solids; sponson lifts straight off the keys; all M3 insert walls solid.
- Gaps: skirt to track 7.2, to drive wheel 5.2, to idler 5.7; encoder mount to drive wheel 2.5; chip to magnet 1.0. Above the floor: skirt 15, power cassette 14, motors 12.
- Sponson interior about 685 cm3 (r6 about 500).
- Balance ESTIMATE (typical or volume-based masses, `balance.py`, nothing weighed): 2.1 kg, center of gravity 87 above the floor and 48 behind the front wheel line; tips forward at about 0.56 g of braking, 29 deg nose-down. With a head 50 % heavier: about 0.48 g.

## Lessons and sources
Read = page or datasheet read. Summary = only a search summary was seen. Forum posts are owners' experience, not measurements.

| Lesson | Source |
| --- | --- |
| Early M1 skirts covered about half the sprocket; mud built up and the tracks went out of line; crews cut or removed the rear panel; later skirts have a cut-out | [Tank Encyclopedia, M1IP](https://tanks-encyclopedia.com/105mm-gun-tank-m1-abrams-improved-performance-m1ip/) (read) |
| RC Leopard 2: track ground on the bodywork in pivot turns on grass; about 2 mm sprocket-to-fender gap advised; metal idler adjusters fixed the tension | [RCU thread](https://www.rcuniverse.com/forum/rc-tanks-369/11231237-tamiya-leo-2-issues.html) (read in part, forum) |
| Rover 5: tracks came off in repeated 180 deg turns; wheels too close to hold tension | [Pololu forum](https://forum.pololu.com/t/dagu-rover-5-tracks-come-off/4419) (read, forum) |
| Both loose and over-tight tracks get thrown; packed dirt changes the tension | [Cat](https://www.cat.com/en_US/articles/for-owners/how-to-check-dozer-track-tension.html) (summary) |
| Track length over track spacing 1.0 to 1.8; below 1.0 needs constant steering correction. Ours: 106 / about 136 = about 0.8 (belt width estimated) | [ESD](https://euro-sd.com/2025/05/articles/44029/coupling-up-articulated-all-terrain-vehicles/) (read) |
| AS5600: axis within 0.25 mm of the chip center with a 6 mm magnet; gap 0.5 to 3 mm; 30 to 90 mT; address fixed at 0x36 | [Datasheet](https://www.infineon.com/assets/row/public/documents/24/49/infineon-as5600-datasheet-en.pdf) (read) |
| VL53L1X: 40 mm minimum, ranging error about 20 mm; keep any cover window thin and close, or leave it open | [Datasheet](https://www.waveshare.com/w/upload/d/d7/Vl53l1x0318.pdf), [AN5231](https://www.st.com/resource/en/application_note/an5231-cover-glass-guidelines-for-the-singlezone-timeofflight-sensor-stmicroelectronics.pdf) (read) |
| BTS7960 board: 6.6 A at 24 V, 20 kHz: chip 124 C at 2 min; heatsink insulated from the motor outputs only by its paint | [Arduino forum](https://forum.arduino.cc/t/bts7960-btn7960n-ibt-2-motor-drive-module/1142926) (read, forum) |
| Same board stopped after 1 to 2 minutes in a simulator build; airflow over the fins cured it for others | [XSimulator](https://www.xsimulator.net/community/posts/261770/) (read, forum) |
| Hair winds round the axle between wheel and body; a comb and spool guard catches it | [US9010882B2](https://patents.google.com/patent/US9010882B2/en) (read) |
| RC fender prints cracked along the layer lines | [RCTalk](https://www.rctalk.com/forum/threads/overland_rc-element-enduro-knightrunner.132068/latest) (summary, forum) |

## Rules for the detailed design
- Two AS5600 share one fixed address: separate I2C buses or a mux. Keep their leads away from the motor leads.
- Use a 6 mm diametric magnet. Check the AGC reading sits mid-range.
- Braking limit in firmware: about half the tip-over figure. `OUTPUT_STEP` in `Assist.h` is the present ramp; not converted to g yet.
- Motor PWM is 18 kHz (`PWM_FREQUENCY_HZ`). Switching loss rises with it. Do a 15 minute heat test with the lid on before closing the design.
- Keep r6's replaceable ToF carriers and rub blocks, and the antenna rule (2.0 mm land, flat both sides).

## Open
- Gap behind the drive wheel (bracket to wheel), for a hair guard.
- How far the idler axle nut stands out past the idler. 7 mm is allowed for.
- Belt width and its exact position are estimates; motor axes come from the R9 reference.
- Real weights, wiring routes, strength, print orientation and print time.

## Rebuild
Needs the reference shapes from `../ground-up-concepts-20261220/export_refs.py`. Then
`xvfb-run -a -s "-screen 0 2200x1600x24" freecad conceptA2.py` (about 20 s) and `python3 sheets2.py`.
