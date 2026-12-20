# Charging cassette v3: resized to the received parts (2026-12-05, Claude)

Jim, 2026-12-05: "a1 - L 60mm W 45mm a2 - bare board .9mm back is flat - highest component on the top with the board
included is 3.2mm. No wiring is attached yet. a4 L - 38.5 with usb c port protrousion, 36.7 without. W 18mm - tallest
part is charger, 4.09 including board, .95 bare board thickness. Bottom side flat." Then: "Yes, rebuild the cassette
with the new BMS and charger sizes".

**Status:** delivered to cad-lab `~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v3/`. v2 is moved to
`Incoming/_superseded/`. Wiring is unchanged; ECAD rev6 now uses these parts. Not printed, not test-sliced,
not committed.

| | v2 (assumed) | v3 (measured) |
|---|---|---|
| BMS | 60 x 45 x 5, pads assumed on the front edge | 60 x 45 x 3.2, pads on both 45 ends; two 1.0 ribs |
| Charger | 39 x 18 x 6.3 | 38.5 x 18 x 4.09 (36.7 board + 1.8 port overhang) |
| Fin / slot width | 9.9 / 6.7 | 7.8 / 4.6 |
| Front motor end to fin | 3.9 | 6.0 |
| Charger front stop | two lips | 1.2 plate backing the board each side of the port |
| Hex nuts | open pockets through lid into the box | closed cups under the lid (0.8 wall), inside the box walls |
| Port face | Y 140.8 | Y 140.3 |

- The BMS lies with its 4.2 / - / + / 16.8 end to the right (+X). Pad coordinates: `cassette_geometry.json`.
- Charger: flat back to the left, parts to the right, BAT corner up. Output end: right wall and floor open for 5 mm,
  left wall relieved 0.6 for solder. LED window in the right wall of the first slot reaches lower.
- Same mounting (A/B M2x10 into inserts, C peg + M2x8 self-tap) and same box depth (12.6; fin 22.3).
- INNER_H stays 9 (4.8 above the tallest part) because lead gauges are not measured (C1).

Build: `build_charge_cassette_v3.py` (freecadcmd), `render_v3_gui.py` + `compose_v3.py`, `diagram_pads.py`.
Checks in `validation.json`: no interference with deck, motors, skirts, nuts, screws or mast base; BMS (including a
full-footprint 3.2 envelope), under-pad solder, charger and a 7 x 12.6 x 25 plug envelope (ASSUMED) are clear.
The tray mesh reports 4 tiny self-intersecting triangles at the A/B boss cones; the v2 tray mesh reports the same flag.

## Not verified
- Pad and LED positions (photo estimates); port centred on the charger width (photo).
- USB-C plug body size and reach (A6), C pilot hole (A7), hex nut positions (A8), lead gauges and lengths (C1-C3).
