# cad/body-v3 index

V3 body work. Folder names are `<what>-<date>`. Each folder has its own README where one exists.

## Current line (build on these)

| Folder | What | Status |
|---|---|---|
| `experimental-a1-20261220/` | Body concept A1: sponsons, track skirts. Source in `source/`. | Former Experimental master. |
| `experimental-a2-20261220/` | A2 service revision, A3 print set (27 pieces). | Codex review. A3 is the print baseline. |
| `experimental-a4-expansion-20261221/` | Raised driver mounts, Pi bay, wiring passages. | Codex review. |
| `experimental-a5-center-cassette-20261221/` | Removable centre cassette on the lid. | Codex review. |
| `experimental-a6-deck-hardpoints-20261221/` | Deck hard points for accessories. | Codex review. |
| `experimental-a7-sponson-deck-20261221/` | Sponson deck and ribbed front panel. | Prior revision. |
| `experimental-a8-styled-deck-20261221/` | Unit 02 styling and filament previews. | Prior revision. |
| [A9 lift-out power board](experimental-a9-power-cassette-20261221/README.md) | Lift-out power cassette, black center and skirts, grey sponsons. | Former Experimental master (backup of it). |
| [A10 print-ready pass](experimental-a10-print-ready-20261221/README.md) | Power unit clearance, finger lips, flush lids, C6 and IMU in the left sponson, rear hub removed. | Former Experimental master (backup of it). Most print files still come from here. |
| [A11 rear hub](experimental-a11-rear-hub-20261221/README.md) | A10 plus the existing breadboard and upright IMU in a bolt-on box on the rear panel. | Superseded by A13. |
| [A12 C6 wall mount](experimental-a12-c6-wall-20261221/README.md) | A11 plus the C6 on edge on the left sponson wall. | Included in A13. |
| [VL53L0X drop-off sensors](floor-sensors-vl53l0x-20261221/README.md) | New floor sensor pods for the ordered boards. | In A13 and the Experimental master (A14). The A11 and A12 files still have the old pods. |
| [A13 deeper rear panel](experimental-a13-deep-rear-20261221/README.md) | A12 with the breadboard hub, IMU, switch and antenna in one rear panel 10 mm deeper. Replaces the A11 box. | Former Experimental master (backup of it in A14). |
| [A14 one deck](experimental-a14-one-deck-20261221/README.md) | A13 with one continuous deck look, corner bumpers, status lenses, recessed end openings, one grille slot, S3 moved for USB access. | **Current Experimental master** (Jim, 2026-12-21). |
| `review-packages/` | Packaged copies of A4 to A6 for opening in FreeCAD. | Duplicates of the folders above. |

## Possibly still used (inputs to the power system, not yet judged)

| Folder | What |
|---|---|
| `r9-secured-power-cassette-20261209/` | Secured power cassette: carrier, BMS and buck tray, cover. |
| `rear-rail-switch-20261210/` | Rear rail-foot switch fit study. |

## `archive/` (superseded, kept for history)

Earlier concepts and revisions: concept r1 to r8, deck-fit coupons, the r5/r6 body (previous master, replaced by A1), tank sponsons, third-deck study, the sponson service and hardware studies, concept A rev2 and the ground-up A/B/C concepts. Do not build on them. Reuse a part only after checking it against A9 and `measurements/`.

Source paths inside archived scripts were rewritten to `body-v3/archive/...` after the move. The scripts were not re-run.
