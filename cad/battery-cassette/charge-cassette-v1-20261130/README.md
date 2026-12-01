> **SUPERSEDED 2026-11-30 by `../charge-cassette-v2-20261130/`** (charger port forward, no extension cable, shallower box). Jim asked for this.

# Charging cassette v1: under the lower deck (2026-11-30, Claude)

Jim, 2026-11-30: "we need a cassette holding the new charging circuitry between the tracks and between the motors."
The cells stay in the open 4-cell holder on TOP of the deck. This cassette holds only the BMS and the USB-C charger.
USB-C reaches the outside through a short panel-mount extension cable (Jim's choice, 2026-11-30).

**Status: delivered 2026-11-30 to cad-lab `~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v1/` (3 STLs + START_HERE.txt + 2 renders), rebuilt with Jim's measurements.**

## What is in this folder
| File | What |
|---|---|
| `build_charge_cassette.py` | parametric build (FreeCAD 1.0, `freecadcmd`), writes everything below |
| `stl/Charge_Cassette_Tray_v1.stl` | tray, 68 x 96.7 x 24.6, print floor down, no supports |
| `stl/Charge_Cassette_Lid_v1.stl` | lid, 68 x 93 x 2, flat |
| `stl/Charge_Cassette_Key_Washers_x2_v1.stl` | 2 key washers for A and B, plate down, key up |
| `Charge_Cassette_v1.FCStd` | parts + reference deck, motors, BMS, charger, plug |
| `validation.json` | interference and clearance checks |
| `render_*.png` | FreeCAD renders (`render_cassette_gui.py` under xvfb, labelled by `compose_renders.py`) |
| `context/` | STL of every part and reference body, for the renders |
| `layout-v2/` | the 2D layout check drawn in Jim's photo orientation |

## Layout (deck frame: X 0 left .. 79 right, Y 0 rear .. 140 front, deck underside Z 0)
- Main box X 5.5-73.5, Y 39-101 (1 mm to each skirt, 2 mm to each motor), plus a rear-left bay X 12.5-27, Y 8-39
  beside the rear motor's inner end. 23 mm deep below the deck; the motors (33) hang lower.
- BMS 60 x 45 flat on the floor at the front, corner stops, floor vents under it.
- Charger 39 x 18 x 6.3 on its edge along the rear wall, held by a rail; the lid keeps it down (1 mm gap).
  Its USB-C port faces left (-X) into the bay mouth.
- USB-C: a **90-degree (up/down angle) USB-C male** plugs into the charger, its cable runs down the bay and out
  through a slot in the bay's rear wall (closed by the lid), then to the panel-mount female wherever Jim puts it.
  A straight plug does NOT fit: it needs about 25 mm and would hit the left wall.
- Lid 2 mm between tray and deck, so no BMS pad faces the bare aluminium. Two wire windows sit under the inner
  slits at the top-side strip (Y 96.5-99.5, between battery-case front and mast base): BMS/charger wires go up there,
  or loop round the front or back (Jim).
- Nut clearances (r 5, 8 deep) at the two hex nuts seen in Jim's photo, (9.3, 63) and (71, 62).

## Fixing (Jim's circled mount points)
| Point | Where | How |
|---|---|---|
| A | left outer slit, (13.5, 101.5) | M2 x 10 from the TOP, through a printed key washer (key sits in the 4 mm slit), deck and lid, into an M2 heat-set insert (2.8 x 4) in the tray boss. 4.4 mm of thread. |
| B | right outer slit, (65.5, 101.5) | same as A |
| C | 4 mm hole at the rear-left, (15.5, 12) | The left rail's rear foot (X 4-16.2, Y 1.9-20.8 in rail v4 CAD) covers the top of this hole, so: a printed peg on the C column locates in the hole (stops 0.4 below the deck top), and an **M2 x 8 self-tapping screw goes up from BELOW** through the column into the deck's existing M2 pilot at (15.5, 15.8). Its tip stops 0.5 below the deck top, so it cannot lift the rail foot. 1.5 mm of thread in the aluminium. |
The A/B screws clamp the lid between deck and tray; C pulls the tray up too. Remove 3 screws and the cassette drops out.

## Hardware
- 2 x M2 heat-set insert (2.8 bore x 4), set into the A and B bosses from the top.
- 2 x M2 x 10 (A, B). 1 x M2 x 8 self-tapping (C). Exactly 8: longer pushes on the rail foot.
- 1 x USB-C extension: 90-degree up/down-angle male to panel-mount female, about 20-30 cm, 3 A rated.

## Wiring (unchanged from the parts review)
Cells -> BMS balance pads 0V / 4.2 / 8.4 / 12.6 / 16.8 (the three middle leads solder onto the holder's
cell links). Charger OUT+ -> B+, OUT- -> P- (charge goes through the BMS). P+/P- -> XT30 -> existing fuse,
switch, INA226, PDB. **Robot OFF while charging**: a load stops the charger finishing, so the BMS top-bleed
balancing (43 ohm above 4.2 V per cell) never runs. About 5 h for a 2.5 Ah pack at 0.56 A.

## Checks (validation.json)
- Tray and lid vs deck, motors, skirts, mast spigot, hex nuts, rail nut, rail foot: 0 mm3.
- Clearances: see Jim's measurements below.
- BMS, charger, 90-degree plug and cable envelope vs tray and lid: 0 mm3.
- A/B screws pass the slit, washer and lid freely; C screw clear of tray and lid.

## Jim's measurements (2026-11-30)
1. Deck rear edge to rear motor front face: 37.5, so the gap is Y 37.5-103.5.
2. Motor cans: 1 mm or less below the deck. Modelled touching (worst case).
3. Rail nut: inner face 4 mm in from the deck's left edge. The rail screw tip at (8.7, 10) is checked too.
4. Hex nuts hang about 4 mm (6 mm clearance given).
5. The M2 pilot beside C: Jim was not sure which hole. START_HERE explains it and gives a drill-through fallback.

Clearances now: front motor 1.5, rear motor 2.0, skirts 1.0, rail screw tip 2.2.

## Still not verified
- Hex nut X/Y positions (from the photo).
- The C pilot hole.
- The charger's status LED is inside the box.
