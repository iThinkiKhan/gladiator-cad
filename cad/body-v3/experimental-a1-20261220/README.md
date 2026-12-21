# Gladiator Experimental master: body concept A with track skirts (2026-12-20, Claude)

Jim, 2026-12-20: "we have the magnets we have, cant make them bigger. Let's get it designed as our new experimental model so i can open it free cad"

This folder is the source of the file in `MASTER MODEL/Experimental/Gladiator_Experimental.FCStd`.
The master it replaced (r6, sha256 f04a1b93...) is in `previous_master_backup/`.

## Status
Design only. Nothing has been printed, sliced or fitted. Not committed or pushed. No print files were made.

## What it is
- **Spine frame**, one print, bolted through the deck. It carries the mast, sponsons, battery lid and end panels.
- **Sponson**, one part printed twice (turned 180 degrees for the right side). Drops onto three dovetail hooks, 3 x M3 each.
  - Left: ESP32-S3 expander and left driver. Right: power board and right driver.
- **Track skirt**, one part printed twice. Hooks under the sponson edge, 2 x M3, comes off down and outward. No internal ledge for dirt.
- **Wheel encoder** behind the drive wheel, no arm. 4 x 2 mm magnet (the ones in hand), AS5600 board, gap 0.8 mm.
  - The plug with the magnet presses into the 11.3 mm hub hole. A plate and two pins set center and gap.
- **Motor drivers** flat, heatsink up, held only on the heatsink side (measured rule), under a vented grille.
- **Floor sensor pods**, one part printed four times, beam 22 degrees off straight down.
- **Battery lid** with one thumb knob and no wires. Outer cells lift 19, move in 14, then come up.
- **Speaker** 28 x 31 x 15 in a raised box on the front panel. Switch and antenna on the rear panel.
- **Mast fixes** Jim asked for: 10 mm pedestal tool holes, pan wire window and gutter, V-groove twist lock, tilt axle.
- **Unchanged**: R9 power cassette, chassis, motors, the other head parts.

## Printed body parts
| Part | Print | Size mm | Solid volume cm3 each | Print position |
|---|---|---|---|---|
| Spine | 1 | 75 x 140 x 64 | 120.0 | rails down (upside down) |
| Sponson | 2 | 72 x 192 x 44 | 92.9 | floor down |
| Skirt | 2 | 6 x 181 x 70 | 34.3 | outside face down |
| Bay Lid | 2 | 59 x 98 x 6 | 18.0 | top face down |
| Grille | 2 | 59 x 62 x 13 | 9.7 | top face down |
| Battery Lid | 1 | 75 x 101 x 8 | 24.2 | top face down |
| Lid Knob | 1 | 15 x 15 x 7 | 1.1 | flat |
| Driver Bar Front | 2 | 51 x 18 x 21 | 4.3 | flat face down |
| Driver Bar Rear | 2 | 51 x 20 x 21 | 6.0 | flat face down |
| Encoder Mount | 2 | 4 x 30 x 64 | 3.7 | wheel side down |
| Magnet Plug | 2 | 10 x 12 x 12 | 0.8 | slots down |
| Pod | 4 | 50 x 22 x 18 | 4.6 | outside face down |
| Power Tray | 1 | 48 x 74 x 10 | 7.8 | flat |
| Front Panel | 1 | 74 x 2 x 61 | 8.3 | flat |
| Speaker Box | 1 | 51 x 9 x 52 | 9.4 | grille down |
| Speaker Strap | 1 | 46 x 8 x 8 | 1.4 | on its side |
| Rear Panel | 1 | 74 x 8 x 61 | 11.5 | outside face down |
| Switch Keeper | 1 | 11 x 2 x 26 | 0.5 | flat |
| Hub Foot | 1 | 57 x 10 x 22 | 3.7 | base down |
| Hub Top | 1 | 53 x 22 x 5 | 2.2 | top face down |
| Mast Lock | 1 | 52 x 42 x 17 | 13.0 | base down |
| Lock Shoe | 1 | 8 x 8 x 10 | 0.6 | flat |

Total solid volume 561 cm3 (walls and infill will use less). Changed mast and head parts are extra: mast tube, neck, pedestal, tilt yoke, tilt receiver, tilt axle.

## Checked in CAD
| Check | Result |
|---|---|
| Overlap, every pair involving a new part (670 pairs) | no unexpected overlap |
| Every shape valid, one solid per printed part | pass |
| Bed 220 x 220 x 250 | all fit |
| Heat-set inserts: wall, open bore, 3 mm of thread (51) | pass |
| Screwdriver access to every screw | pass, in the order below |
| Removal: skirt, lids, grille, driver, whole sponson, outer cell, encoder board | all free |
| Floor sensor view cones | clear |
| Overhangs in print position | no large unsupported area. Longest bridges: driver bars 31 mm, mast socket floor 20 mm |
| Saved file reopened in FreeCAD 1.0 | 364 objects, no errors |

Expected contacts: magnet plug press fit; V shoe in its groove; M2 inserts; deck screws against the approximate deck slots and the motor envelopes (same bolts as V2).

## Not checked
Strength, weight and balance of this version, heat, print time, wire routes (only openings are there).

## Check before printing the big parts
1. Print `Foot_Check` (1 mm plate, group 10) and lay it on the deck. V2 rails sat about 2 mm off the CAD, so the feet have slots.
2. Outside face to outside face of the two drive wheel hubs: the model expects 185 mm (53 + 79 + 53).
3. Idler axle nut sticking out of the wheel: the model allows 7 mm.
4. Floor sensor boards (25 x 13 assumed) and the speaker amp (no mount yet) are not measured. C6/IMU hub board hole pattern unknown, so it is held by its edges.

## Assembly order
1. Spine on the deck: 4 x M3 (the rear left one, M3 x 14, is cassette bolt A), 2 x M2 into the 1.6 mm deck holes.
2. Mast in the socket with the M3 x 32 cross-bolt. Do this before the sponsons and skirts: the key passes just over the track.
3. Hub board foot and top bracket, front and rear panels.
4. Mast twist lock, before the neck goes on (or use a short key).
5. Boards and drivers into the sponsons, sponsons down onto the spine, 3 x M3 each.
6. Magnet plugs, encoder mounts, then skirts. Lids last.

## Files
- `Gladiator_Experimental.FCStd`: same file as the master.
- `pictures/`
- `source/`: `lib.py` (measurements), `body.py` (printed parts), `refs.py` (boards, tracks, screws), `asm.py` (list), `build.py`, `check.py`, `check2.py`, `pics.py`, `final.py`, `reopen.py`.
  They read reference shapes from `~/scratch_claude/ground_up/brep`, exported read-only from the backed-up master with `export_refs.py` and `export_more.py`.
- Earlier steps: `../ground-up-concepts-20261220/`, `../concept-a-rev2-20261220/` (with the research lessons).
