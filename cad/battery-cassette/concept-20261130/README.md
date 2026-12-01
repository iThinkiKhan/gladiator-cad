> **SUPERSEDED 2026-11-30 (Jim):** the cells stay in the holder on top of the deck. The cassette holds only the charging circuitry (BMS + USB-C charger). See `../charge-cassette-v1-20261130/`.

# Under-deck battery cassette: concept (2026-11-30, Claude)

**Status: CONCEPT only.** There is no print file, and no existing part or CAD was changed.
The picture is `under_deck_cassette_concept.png`, made by `python3 build_concept_sketch.py`.

Jim, 2026-11-30: "I want to design an under the carriage cassete that allows me to incorporate usb c
charging and balancing."
His answers on 2026-11-30:
- location: **below the lower deck**;
- cells: **loose 18650s in sprung contacts**;
- USB-C port direction: **undetermined**.

## Parts (Amazon order of 29 Nov 2026, read from the listings)

| Part | Size | Key facts |
| --- | --- | --- |
| AITIAO 4S 40A BMS "with balance" (4 pcs) | 60 x 45 (listing photo); thickness not listed | 40 A continuous, 20 A charge. Pads 0V / 4.2 / 8.4 / 12.6 / 16.8. Balancing is passive: a "430" (43 ohm) resistor bleeds any cell above 4.2 V down to about 4.19 V. That is top balancing only, and only while the cells are near full. Charge and discharge share one port (P-). |
| DWEII Type-C 4S 2A charger (3 pcs) | 39 x 18 x 6.3, 5 g | Type-C 5 V in, at most 2 A. Boosts to 16.8 V at about 0.56 A. It has a CR (charging) LED and an OK (full / CV) LED. It is a CC/CV charger only and does no balancing. |
| AS5600 encoders (5 pcs) | - | Same order, but not part of this cassette. |

## Concept

- 4 cells lie **across** the robot (cell axis along X), side by side fore-aft.
  - Inside: 71.2 x 78.2. Outside: **75.2 x 82.2 x 21.0 deep** below the deck underside.
  - Walls 2.0, floor 1.8, ribs 1.0.
  - Cell contacts: 4.5 at the spring end, 1.5 at the flat end.
- It hangs under the deck on M3 bolts through the two long inner slits (X 23.5-27.5 and 51.5-55.5, Y 58.75-132.5).
  Fixing is an M2/M3 heat-set insert or captured nut on every service joint (the 2026-11-03 rule).
- A drop-down floor door on thumb screws lets cells be swapped. Normal charging happens in place over USB-C.
- **Option A:** BMS and charger inside the cassette, at one end. This makes the cassette about 130 long.
  It only works if the motors leave that much room under the deck.
- **Option B (likely):** the cassette holds only the cells. BMS and charger sit **on top** of the lower deck, in the bay the
  old open holder frees (Z 2-21.5). Five balance taps and two power leads go through a deck slit. The cassette
  comes off with one 5-pin balance plug and one XT30.
- Wiring (both options):
  - the charger's OUT+ goes to B+ and OUT- goes to **P-**, so the charge passes through the BMS;
  - P+/P- go to an XT30, then the existing fuse -> switch -> INA226 -> PDB, unchanged.
- The robot must be switched off while charging. A load on P- keeps the charger from reaching full, so the 4.2 V
  bleed (the balancing) never runs.
- Charge time at about 0.56 A: about 5 h for a 2.5 Ah pack.
- Vent slots go over the BMS bleed resistors and the charger.

## Not measured: these block real CAD

1. Deck underside to the floor. The concept uses Z -36, which comes only from the approximate track model.
2. Both motors under the deck:
   - Y position from the deck rear edge;
   - how far each sticks inward from its side;
   - how low each hangs.
   Rev6 README: the left motor is at the front and the right motor at the back.
3. The clear width between the chassis side plates (or the track inner faces) below the deck. The concept has about 1.9 per side.
4. Everything poking out below the deck:
   - the mast spigot (3.5-5 below, at Y 106-120);
   - rail-foot screw tips and nuts;
   - power-tray M3 nuts in the slits.
5. Spring contacts on hand, or which ones to buy. This sets the spring-end allowance.

Free length between the motor zones as drawn (Y 26-106) is about 80. The cassette needs 82.2, so item 2 decides whether it fits.
