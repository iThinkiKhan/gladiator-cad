# Gladiator A14: one-deck styling pass (2026-12-21, Claude)

**Replaced as Experimental master by A15, A16 and then [A17](../experimental-a17-full-rail-20261223/README.md), on 2026-12-23. Print from the A17 `stl/`: 02 and 17 here are out of date.** Was the master from 2026-12-21 (Jim: "Promote A14"). A13, the base this is built from, is in `previous_master_backup/`. Nothing printed, sliced or copied to Incoming.
Open `Gladiator_A14_One_Deck.FCStd`. Pictures in `pictures/`, STLs (turned for the bed) in `stl/`.

Jim: "Consistent chamfers across all exterior panels. Continuous panel lines across neighboring lids. Recessed rather than protruding fasteners where practical. Replaceable corner impact protection. Integrated status lighting. Recessed charging and diagnostic ports. A consistent family of ventilation grilles. Keep the independent lids and make them visually read as a single continuous deck."
Jim: "We can move the s3 and C6 if needed to get better access"

## The rules
| Rule | Value |
|---|---|
| Outside edge of the deck | 1.6 mm, 45 degrees |
| Edge that meets a neighbour | 0.8 mm, 45 degrees |
| Deck rectangle | X -59.75 to 138.75, Y -12.35 to 152.75, top Z 67.5, six separate parts |
| Cross seam | Y 108.2 on all three columns (was 108.2 at the sides, about 100 in the middle) |
| Scribed line | Y 58, 1 mm deep, across all three main lids |
| Grille slot | 3 mm wide, 6 mm pitch, 30 degree lean, round ends |

The skirts keep their A8 bevels.

## What changed from A13
- **Lids:** center lid runs from the rear edge to the cross seam. Same 26 mm finger tab on all three main lids (was 45 in the middle, 35 at the sides).
- **Front deck plate:** also covers the top of the front panel. Its mast slot is open to the rear, so it lifts 4 mm and slides forward with the mast fitted.
  The four tool holes over the spine-to-deck screws are gone: take the plate off to reach those screws.
- **Screws:** driver bracket heads flush in their feet (now M3x6, were M3x8; 1.6 mm of plastic under the head). Deck plate heads flush. Skirt screws are M3x6 **button heads**, 0.35 under the face.
- **Corner bumpers:** one part, print 4. Sits 2.5 mm into the corner, stands 2.5 mm out, two M3x6 each. The robot is about 5 mm wider and longer at the corners.
- **Status lights:** removed. Jim, 2026-12-21: "Get rid of the light strips. everything else looks good". The sloped end faces are plain; do not add lights back unless he asks. The version with lenses is in git at 8dd5883.
- **Ends:** the same 35 x 8.5 opening on all four sponson ends. Front: grille plates. Rear left: USB cover. Rear right: charge port plate. Two M2x5 each.
- **S3** moved 4.9 mm back, 2 mm inboard, 0.5 mm up, on new posts. Both USB ports are reached through the rear left opening with the cover off.
- **Vents:** side vents, speaker grille and front grilles all use the one slot.
- Still proud: the center lid wing nut (no-tool battery access) and the driver brackets.

## Needs a decision or a part
- **Rear left drop sensor:** solder its leads (inline plug further along). Upright pins and plugs there would block the USB cables. The other three keep plugs.
- **Charge port:** the R9 cassette is untouched. The plate has a 9.5 x 3.8 USB-C cutout for a panel extension that is not chosen; the cable route from the cassette is **not modelled**. Until then use the port underneath.

## No C6: its jobs are planned for the Pi
**Settled 2026-12-22 (Jim):** the Orange Pi Zero 2W is the replacement for the C6 and the new onboard compute module. "The Pi" below means that board.

Jim, 2026-12-21: "Lets remove the C6 from experimental, with its functions planned to migrate to the pi."
- Gone: the board, its wall holder (part 14), screws and inserts, and the holder slot and post in the left sponson. That corner is free.
- **Planned for the Pi, not started:** the robot Wi-Fi network at the same name and addresses, web pages and API, UDP drive and mast relay, camera proxy, masthead status, saved mast setup. Same UART protocol to the S3 (GPIO 4/5, 460800). The S3 keeps motors, safety and sensors.
- **ESP-NOW** is planned for the S3 as the second way to drive.
- The rear antenna is for the Orange Pi's Wi-Fi. That board has no built-in antenna, only a small socket at its rear end. The straight run is about 110 mm, so plan on a cable of about 200 mm; check the socket type on the real board first.

## Pi bay (2026-12-22)
Jim: "Grab a model of it from online and make our mounts/bay and other options real."
- **Board:** Orange Pi Zero 2W since 2026-12-22 (Jim: "I think im going to use this board instead"). It replaces the Raspberry Pi Zero 2 W; same outline and holes. Detailed STEP supplied by Jim, checked against the [Orange Pi manual v1.1](https://www.nikom.biz/pic_info/A704017/OrangePi_Zero2w_H618_User-Manual_v1.1.pdf). Jim found it online and reports it is free to share; the exact page is not recorded. The 40 pin header, card and plug are added by us at standard sizes; the header has to be soldered on.
- **Tray (part 30):** board on four 3.4 mm standoffs, 4x M2x5 into M2 inserts. The board has parts underneath, 2.25 mm deep at most, 1.15 mm clear of the tray. The rear edge slides under a hook on the sponson floor; two M3x6 button heads hold the front. To take it out: two screws, slide 4.5 mm forward, lift.
- **Power and serial in one plug:** 2x7 on pins 1 to 14. 2 and 4 = 5V, 6, 9 and 14 = GND, 11 = UART5 TX, 13 = UART5 RX. UART5 must be enabled in the board's software. Leave 8 and 10 free: they are the debug console, and the manual says not to use them as a normal serial port. Leave 1 (3.3V) free. Tie slots beside it.
- **Ports face the middle of the robot** with 20 mm for plug bodies. Mini HDMI and two USB-C, with room for full-size USB-C plugs side by side. Short or right-angle plugs fit in place; for others lift the tray. The microSD card comes out forward with only the lid off.
- **Room kept for:** a 10 mm heatsink, or a pHAT 11 mm up (then the plug has to go through the pHAT). The side vents are next to the board.
- **Right sponson changed:** four unused posts from the old power board position are gone; hook and two posts added. Old copies of 03 do not fit the tray.
- Checked: no clashes, tray lifts out, card comes out, insert walls whole, tray prints without support. Lid to plug gap is 3.3 mm: bend the wires right at the plug.
- Not checked: a real board, real plugs, board temperature under the closed lid, antenna cable path, Wi-Fi range.
- The finished V1 robot keeps its C6: https://github.com/iThinkiKhan/Gladiator-V1-Skeletal

## First fit tests (2026-12-22)
- Bumper, 0.15 mm gap. Jim: "bumper is great". Unchanged.
- Sponson joint, 0.17 mm on the slanted sides. Jim: "slighty tight- I got them in with finger force, but I dont think i could get them out again", then: "I think this is primarily an issue in one corner of the print... there is a bur". The gap is unchanged. The spine prints with this face on the bed, so its six sockets now have a 0.4 mm bevel on that edge (`source/spine_bevel.py`) to leave room for first-layer flare. **Use the new `01_Spine_x1.stl`.** Refit after trimming the burr is still open.
- Sensor pod: no result yet.

## Print set
All body parts are in `stl/`: 00 to 13, 16 to 22, 24 and 26 to 30 (27 files). The number after x is how many to print. The power cassette is in `../r9-secured-power-cassette-20261209/`. Numbers 14, 15, 23 and 25 are dropped.
- Print `00_Foot_Check_PRINT_FIRST` and try it on the robot before the spine. Print one sensor pod (22) and try a real board before the other three.
- 24 bumper: TPU suits it best, PLA fits too.
- 13 needs support. Sponsons: in the preview look at the 24 mm bridge over each end opening and the 2.5 mm ledge above each bumper seat.

## Checked in CAD
No overlaps in about 28,200 part pairs, rechecked after the C6 came out. New inserts have at least 95 % of a 1 mm wall around them and open holes. Drop sensor views clear of every A14 part. Main lids, deck plate, S3 and bumpers come off freely;
the center lid clears the spine by 0.3 mm, as before. All 18 STLs made here watertight, one piece, not self-crossing. Remaining thin spots were in A13 already, except small 0.5 mm wedges in the lower driver bracket feet.

## Not checked
Slicing, strength, bumper impact, real USB plugs (room is 11.6 x 6.6 x 25 each; wider ones go in one at a time), S3 port positions against the real board,
S3 Dupont plug height (0.1 mm under the lid bosses with the assumed plug, was 0.6).

## Rebuild
Env: `A9` = A13 FCStd, `BR` = folder of its breps (`dump_breps.py`), `OUT` = scratch, `ROOT` = this folder. `STAGE=lids|end|panels freecadcmd build.py`, `PI=<brep of the Orange Pi STEP> freecadcmd pi_bay.py` (check with `PART=fit|out|use freecadcmd pi_move.py`), `freecadcmd spine_bevel.py`, `xvfb-run -a freecad assemble.py`,
`freecadcmd export.py`, `freecadcmd motion.py`, `MODE=over|ins2|print|saved freecadcmd checks.py` (its `path` and `access` modes are for A10 and do not run here). FreeCAD 1.0 mirrors a shape that carries a placement to the wrong spot: `bake()` it first.
