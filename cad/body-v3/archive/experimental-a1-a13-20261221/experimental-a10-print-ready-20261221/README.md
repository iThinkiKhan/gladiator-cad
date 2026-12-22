# Gladiator A10: print-ready pass on A9 (2026-12-21, Claude)

Former Experimental master, replaced by A13 on 2026-12-21. Do not print part 14: no room for Dupont plugs under the C6, use the A12 wall holder. Nothing here has been printed, sliced or copied to Incoming.
Open `Gladiator_A10_Print_Ready.FCStd`. Pictures are in `pictures/`, STLs (already turned for the bed) in `stl/`.

Jim: "Let make sure my experimental model is ready to print, with clear tool paths, finger ledges, access points, all that. And then i want to address the rear hub. I think we should move the C6 into the S3 sponson, for starters"
Jim: "lets particularly focus on the central spine power unit clearance, now that it lifts out with the bay lid"

## Changes from A9
| Area | A9 | A10 |
|---|---|---|
| Power unit, on the way out | 0.2 mm from the rear hub bracket | hub gone; tray keeps 1.2 mm or more all the way |
| Space under the power board | 1.85 mm | 8.2 mm |
| Space above its tallest part | 1.5 mm | 12.4 mm (16.4 above the sockets) |
| Tray to cells | - | 3.1 mm |
| Tray screw pockets | 4.9 mm, too small for an M3 head | 6.2 mm |
| Finger grips | none | rear lip on the center lid (45 mm wide) and both sponson lids (35 mm) |
| Lids and front deck | raised pads, could not lie flat | flush; front deck is its own plate |
| Center lid hole pattern | 50 x 50 | 40 x 40 (sponson lids stay 40 x 50) |
| Driver brackets | thin webs cut through, screws hit the nose lid | redrawn; one screw set holds bracket and nose lid |
| C6 | rear hub | left sponson, just ahead of the S3, USB facing forward |
| IMU | rear hub | beside the C6. **Assumption: Jim only asked for the C6** |
| Spine | self-crossing face by the mast bolt, inherited from A1 | rebuilt from its recipe, see `source/spine_clean.py` |

Two spare M3 insert holes remain in the rear cross-beam at (20, 4.5) and (59, 4.5).

## Screws
Tray 4x M3x25 from below. Front deck plate 2x M3x6. Sponson lids 8x M3x6. Driver brackets 8x M3x8. C6 carrier 2x M3x8 and 1x M2x5.

## Printing
- Print `00_Foot_Check_PRINT_FIRST` and try it on the robot before the spine.
- The number after x in each file name is how many to print.
- `13_Driver_Bracket_Upper` needs support under the clamp lip. The rest are drawn to print without it; the lower driver bracket has a 31 mm bridge and the spine a 20 mm one, so look at both in the preview.
- Sponsons are 192 mm long, skirts 181 mm.

## Checked in CAD
No overlaps in about 25,900 part pairs. Lid, tray, power board, all four cells, left sponson lid and C6 carrier come out.
45 inserts have full walls and open holes. Every screw can be reached in assembly order. All 23 STLs are watertight,
one piece, not self-crossing, and match the CAD volume.
- The center lid itself passes the spine and stud at 0.3 mm and moves away from them as it lifts.
- Short hex key: upper driver bracket screws, and the front deck screws with the mast fitted.
- Slim 2.5 mm driver between the heatsink fins: lower driver bracket screws.

## Not checked
Slicing, strength, weight, heat above the cells, real plugs and wire bends, C6 and IMU pin lengths.
The C6 antenna lead needs about 160 mm to reach the rear socket; the real one was not measured.
Still to measure: hub face to hub face (185 in CAD), idler nut height (7), floor sensor board size.
The Pi tray is a mock-up with no fixing, so it is not in the print set.
Thin edges left from earlier versions: spine 0.43 to 0.57 mm, sponson rim down to 0.16 mm in small spots.

## Rebuild
`export A9=<A9 master> OUT=<scratch> ROOT=<this folder>`; `freecadcmd build.py`; `xvfb-run -a freecad assemble.py`;
`freecadcmd export.py`; `MODE=over|path|access|print|inserts|saved freecadcmd checks.py`.
"Valid" is not enough proof after a cut on the A1 to A9 spines: check the volume too.
