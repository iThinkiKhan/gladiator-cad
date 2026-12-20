# Outstanding measurements - 2026-12-04 (Claude)

Jim, 2026-12-04: "Ive recieved all of the parts I ordered - bms, charger board and rotary encoders."
Parts, from the 29 Nov order notes: AITIAO 4S 40A BMS, DWEII USB-C 4S charger, AS5600 encoders (5).
Units mm. Write the reading in the Result column. Listing or assumed values are NOT measurements.

## A. Before printing charging cassette v2
| # | Measure | In CAD now | Result |
|---|---|---|---|
| A1 | BMS length x width | 60 x 45 (listing photo) | 60 x 45 (Jim 12-05) |
| A2 | BMS thickness: bare PCB, tallest part on each face, total | 5 ASSUMED; box is 9 inside including leads | bare 0.9; total 3.2 with tallest part; back flat; no wires yet (Jim 12-05) |
| A3 | BMS pad positions (B-, P-, 0 / 4.2 / 8.4 / 12.6 / 16.8): photo of both faces with a rule | lead windows assume front edge | photos bms-*-caliper: pads are on the two 45 ends, not the 60 front edge |
| A4 | Charger length x width x thickness, including tallest part and solder | 39 x 18 x 6.3 (listing); slot play 0.4 side, 0.7 height | L 38.5 with USB-C, 36.7 without; W 18; total 4.09; bare 0.95; underside flat (Jim 12-05) |
| A5 | Charger USB-C: port position on the end, overhang past PCB; output pad and LED positions (photo with rule) | not measured | overhang 1.8 (derived 38.5 - 36.7); port centred on the 18 width, LEDs near the output end (photo, not measured) |
| A6 | USB-C plug overmold width x height; can it reach the port from the front of the robot | 12.6 x 7 x 25 long; lip gap 13.8 | |
| A7 | Small ~1.6 hole about 4 in front of the rear-left 4 mm deck hole: present? | assumed present | |
| A8 | Two hex nuts under the deck: centre from left edge and rear edge | (9.3, 63) and (71, 62), read off a photo | |

## B. Encoders (AS5600), before any CAD
| # | Measure | Why | Result |
|---|---|---|---|
| B1 | Does a shaft stick out of the INNER (free) end of each motor? Diameter and length | AS5600 reads a magnet on a turning shaft | No shaft. Jim: "a small black protrusion where the shaft is on the rear of the motor" |
| B2 | Motor inner end: face shape, bosses, screws, terminal positions (photo with rule) | mount | photos motor-endcap-a/b: closed black end cap with centre boss |
| B3 | Board length x width, PCB thickness, tallest part each face | clear space: front motor 3.5, rear 15.0 | 23 x 23; bare 1.5; total 3.1; flat underside; no header pins yet (Jim 12-05) |
| B4 | Board holes: inside and outside span both ways; chip centre from the holes; header edge | mount and magnet alignment | |
| B5 | Magnet supplied? Diameter x thickness | air gap stack | supplied, 4 dia x 2 thick (Jim 12-05) |

Design note: AS5600 has a fixed I2C address (0x36), so two cannot share one bus. Use a second I2C bus
or the OUT pin. Body v3 README assumed quadrature encoders (4 pins).

## C. Cassette wiring
| # | Measure / record | Result |
|---|---|---|
| C1 | Pack lead wire gauge (B-, P-, XT30 carry full robot current) | |
| C2 | Fuse rating and type | |
| C3 | Lead lengths: holder to J8 XT30 and J9 balance; where those plugs can sit | |
| C4 | Access to the three cell links in the holder for balance taps (photo) | |
| C5 | Buck model and output current; where buck + and the VBATT header tap the power chain | |
| C6 | SDA and SCL idle voltage, powered | |

## D. Body v3, only when that work resumes
- Deck underside to floor (Z -36 comes from the approximate track model).
- Front and rear ultrasonic anchor positions; front bracket fixing is unsolved.
- Ultrasonic, amp and speaker models; ultrasonic layout A-D (coverage_plan_front.png).
- Which hood insert the cover used on each side; hub vs carrier board; deck v4.1 vs v5.
- Front slits: deck front edge to the front end of each slit.

## E. Wiring survey and mast (not blocking)
- electronics/redesign-20261130-charging/QUESTIONS_FOR_JIM.md items 1-3, 5-7.
- Belt support: which spare bearing (608 / 625 / 6804) or a printed bushing.
- Horn hub recess: how far it was sanded out along the arms.

Older "still to measure" lists in components.md (S3 board, drivers, display) predate the built robot;
they were not carried over here.

## 2026-12-05 readings (Claude)

Jim, verbatim: "a1  - L 60mm W 45mm a2 - bare board .9mm back is flat - highest component on the top with the board
included is 3.2mm. No wiring is attached yet. a4 L - 38.5 with usb c port protrousion, 36.7 without. W 18mm - tallest
part is charger, 4.09 including board, .95 bare board thickness. Bottom side flat. B1 - no shaft. B3 23mm wide, 23mm
long. bare board 1.5mm thick highest component with board 3.1mm thick. no header pins attached yet. Flat underside.
magnet supplied 4mm diameter 2mm thick. I suppose there is a small black protrusion where the shaft is on the rear of
the motor"

Photos: measurements/photos/*_20261205.jpg.

Against cassette v2:
- BMS 3.2 (assumed 5): fits, 5.8 spare above the tallest part.
- BMS pads are on the 45 ends, which face the tray side walls (0.2 per side). Leads must leave upward and run over the board.
- Charger 4.09 thick (assumed 6.3): the 6.7 slot is about 2.6 loose. HOLD the v2 lid/fin print; the slot and lips need revising.

Encoders: no rear shaft, so the AS5600 cannot mount on the motor tail. Next candidates are a drive or idler axle.
| # | Measure | Result |
|---|---|---|
| F1 | Photo of the outer face of a drive sprocket and its axle end, with caliper; clear space outward | |
| F2 | Photo of an idler wheel and axle, both sides; does the axle turn with the wheel | |

Motor suppression capacitor: in motor-endcap-a one capacitor leg is free (not on the black-wire terminal);
motor-endcap-b shows both legs soldered. Which motor is which in the photos is not recorded.

Ultrasonic in hand: HC-SR04, right-angle pins (photos). Still needed: transducer height, pin reach, hole spans.

## Charging cassette v3 built - 2026-12-05 (Claude)

Jim: "Yes, rebuild the cassette with the new BMS and charger sizes".
`cad/battery-cassette/charge-cassette-v3-20261205/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v3/`. v2 is in `Incoming/_superseded/`.
Fin 7.8 (was 9.9), slot 4.6, front plate round the port, BMS on 1.0 ribs with the 4.2/-/+/16.8 end right, closed cups
over the hex nuts. No interference in the model. Not printed, not test-sliced, not committed.
ECAD rev6 rebuilt on the v3 parts, wiring unchanged: all validations pass, ERC 0 errors / 9 warnings
(backup before: `~/scratch_claude/cassette_v3/rev6_before_v3.tar.gz`). The body-v3 concept still draws cassette v2.
Still unverified: pad and LED positions (photo), USB-C plug reach (A6), C pilot hole (A7), hex nuts (A8), lead gauges.

## Charging cassette v4 (no fin) - 2026-12-06 (Claude)

Jim: "lets scrap the charger fin idea. Its no problem to plug the cable in underneath the chassie".
`cad/battery-cassette/charge-cassette-v4-20261206/` (README, validation.json); STLs, pictures and START_HERE in
`~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v4/`. v3 is in `Incoming/_superseded/`.
Charger lies flat in a pod (X 49-70.6, Y 101.5-143.6, 12.6 deep) beside the BMS box; port forward 4 mm past the deck
front edge. Lid is one plate with two holes for the mast-base screw tips. BMS box and wiring unchanged.
ECAD rev6 rebuilt on v4 (backup before: `~/scratch_claude/cassette_v4/rev6_before_v4.tar.gz`), all validations pass.
Not printed, not test-sliced, not committed. Still unverified: other hardware under the deck at the front-right,
plug size (A6), pad and LED positions, hex nuts (A8), C pilot hole (A7). Body-v3 concept still draws cassette v2.

## Charging cassette v4 REJECTED - 2026-12-06 (Jim)

Jim: "the charger is not going to fit between the motor and the side wall, scratch that design".
The flat charger pod at the front-right (X 49-70.6) is dead; v4 is in Incoming/_superseded/ with a REJECTED note.
The model took the front motor inner end at X 44.5 and the right skirt at X 74.5; the real gap is smaller (asked Jim for
the measured gap). ECAD rev6 still points at the v4 parts until a new layout is chosen; wiring is unaffected.
