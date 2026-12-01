# Charging cassette v2: under the lower deck (2026-11-30, Claude)

Jim, 2026-11-30, on v1: "Can we not get the onboard usbc facing forward or sideways? We can buy a cable if needed,
but we should design to not need to. I also want to make sure that we are leaving room for expansion, and not
needlessly taking up space." Also: "use ecad to integrate wiring".

**Status:** delivered to cad-lab `~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v2/`. v1 is moved to
`Incoming/_superseded/`. Wiring is in ECAD rev6: `electronics/redesign-20261130-charging/`. Not committed.

## What changed from v1
| | v1 | v2 |
|---|---|---|
| USB-C | 90-degree extension cable needed | charger's own port faces **forward** at the deck front edge (Y 140.8) |
| Charger | on edge inside the box | on edge in a 9.9 mm fin in the front-right pocket, hanging from the lid |
| Box depth below deck | 23 | 12.6 (BMS only) |
| Rear-left | 14.5 mm bay, full depth | 4 mm web + C pad |
| Free between rear motor and box | 1.5 mm | 11.5 mm, full width |

Sideways was not possible: in every free spot under the deck the side faces a skirt 1-3 mm away.

## Layout (deck frame: X 0 left .. 79 right, Y 0 rear .. 140 front, deck underside Z 0)
- Tray X 7.5-71.5, Y 49-101.5, Z -12.6..-2: BMS 60 x 45 flat (thickness **assumed 5**), corner stops, floor vents,
  3.9 mm lead channel at the front, notch in the front wall for the charger leads.
- Lid Z -2..0 over the tray, over the C web, and over the fin. The fin (X 48.4-58.3, Y 101.5-140.8, down to Z -22.3)
  holds the charger on edge: slot X 50.0-56.7. The charger slides in from the back. The tray's front wall stops it
  going back, and two lips at the front stop it pulling out. The lips leave a 13.8 mm gap for the plug's overmold.
- The fin is placed 3.9 mm clear of the front motor's inner end, 1.9 mm clear of the mast spigot and of the
  mast-base screw tip at (61.2, 111). It leaves X 58.3-74.5 of the pocket free.
- Lead windows in the lid under the inner slits, at the top-side strip (Y 92-99.9).
- A/B: M2 x 10 from the top through key washers into heat-set inserts. C: peg in the 4 mm hole + M2 x 8 self-tap from
  below into the deck pilot (15.5, 15.8).

## Printing
- Tray floor-down. The lid+fin prints lid-face-down with the fin up; its floor and windows are short bridges.
- Washers plate-down.
- No supports on any part.

## Checks (`validation.json`)
- Tray and lid vs deck, both motors, skirts, mast spigot, hex nuts, rail nut + rail screw tip, mast-base screw tips,
  rail foot: 0 mm3.
- Clearances: front motor 1.5, rear motor 11.8, skirts 3.0, rail hardware 2.2, spigot 1.9, mast-base tips 1.9.
- BMS, charger and USB-C plug (7 x 12.6 x 25) vs tray, lid, deck, skirts and motor: 0 mm3.
- Screws clear. C tip 0.5 below the deck top.

## Wiring (ECAD rev6)
See `electronics/redesign-20261130-charging/Charging_Wiring_rev6.png` and that package's README.
- U11 BMS, U12 charger, J8 XT30 (B- in / P- out), J9 JST-XH 5P balance.
- BT1 minus moves from GND to CELL_NEG.
- Robot GND = BMS P-.

## Not verified
- BMS thickness and pad positions.
- The plug's reach from the front of the robot.
- Charger LEDs (only through the side windows).
- The C pilot hole.
- Hex nut X/Y.
