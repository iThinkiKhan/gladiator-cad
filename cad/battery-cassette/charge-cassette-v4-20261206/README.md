# Charging cassette v4: no charger fin (2026-12-06, Claude)

Jim, 2026-12-06: "lets scrap the charger fin idea. Its no problem to plug the cable in underneath the chassie".

**Status:** delivered to cad-lab `~/3D-Printer/Incoming/Gladiator_Charge_Cassette_v4/`; v3 is moved to
`Incoming/_superseded/`. BMS box, mounting and wiring are the same as v3 (5 December). ECAD rev6 uses these parts.
Not printed, not test-sliced, not committed.

| | v3 | v4 |
|---|---|---|
| Charger | on edge in a 7.8 wide fin hanging 22.3 below the deck | flat (parts up) in a pod, 12.6 deep like the BMS box |
| Port | face Y 140.3, centred in the fin | face Y 144.0, 4 mm past the deck front edge, centre X 59.8, Z -8.5 |
| Front motor end to charger part | 6.0 | 4.5 (pod wall at X 49.0) |
| Wires | notch in the tray front wall, fin below | rear end of the charger, notch X 51.5-61.5 in the tray front wall |
| Lid | plate + fin | one plate over box and pod, two holes (61.2, 111) and (61.2, 128) for the mast-base screw tips |

- Pod: X 49.0-70.6, Y 101.5-143.6. Charger board X 50.8-68.8, Y 105.5-142.2 (rear end 0.8 clear of boss B, which hangs
  out to Y 104.7), port face Y 144.0. Floor top Z -11.0, charger top Z -6.9, 4.9 under the lid, 2.9 above the screw tips.
- Why the front-right: it is the only space under the deck wide enough for an 18 mm board lying flat (rear-left
  pocket is only 15 wide; the rear motor blocks the rest).
- Plug envelope 12.6 x 7 x 25 (ASSUMED) is clear of everything: front motor 12.0, skirts 8.4, mast tips 15.0.
- Checks in `validation.json`: no interference with deck, motors, skirts, nuts, screws or mast base; every BMS and
  charger envelope is clear (the charger's whole footprint at 4.09 included).

Build: `build_charge_cassette_v4.py` (freecadcmd), `render_v4_gui.py` + `compose_v4.py`, `diagram_pads.py`.

## Not verified
- Anything else hanging under the deck at the front-right (X 49-71, Y 101-144), for example through the right slot.
- Plug size and reach (A6) and free space in front of the robot; port centred and standing on the board top (photo).
- Pad and LED positions (photo estimates), hex nut positions (A8), C pilot hole (A7), lead gauges.
