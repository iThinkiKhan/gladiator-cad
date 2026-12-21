# Gladiator A14: one-deck styling pass (2026-12-21, Claude)

**Experimental master since 2026-12-21** (Jim: "Promote A14"). A13 is in `previous_master_backup/`. Nothing printed, sliced or copied to Incoming.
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
- **Status lights:** one lens, print 4, flush in each sloped end face, two M2x5 each. Behind it: room for one LED cut from a 10 mm wide strip.
- **Ends:** the same 35 x 8.5 opening on all four sponson ends. Front: grille plates. Rear left: USB cover. Rear right: charge port plate. Two M2x5 each.
- **S3** moved 4.9 mm back, 2 mm inboard, 0.5 mm up, on new posts. Both USB ports are reached through the rear left opening with the cover off. C6 not moved: it updates over Wi-Fi.
- **Vents:** side vents, speaker grille and front grilles all use the one slot.
- Still proud: the center lid wing nut (no-tool battery access) and the driver brackets.

## Needs a decision or a part
- **Rear left drop sensor:** solder its leads (inline plug further along). Upright pins and plugs there would block the USB cables. The other three keep plugs.
- **Charge port:** the R9 cassette is untouched. The plate has a 9.5 x 3.8 USB-C cutout for a panel extension that is not chosen; the cable route from the cassette is **not modelled**. Until then use the port underneath.
- **Status lights:** LED type, S3 pin, wiring and firmware not chosen.

## Print set
A14 `stl/` replaces the same numbers from A10, A12 and A13. Unchanged: 00, 06, 18, 19, 20, 21 (A10), 01 and 22 (A13), 14 C6 wall holder (A12), R9 cassette. 15 and 23 stay dropped.
- 25 lens: clear or white filament. 24 bumper: TPU suits it best, PLA fits too.
- 13 needs support. Sponsons: in the preview look at the 24 mm bridge over each end opening and the 2.5 mm ledge above each bumper seat.

## Checked in CAD
No overlaps in about 38,600 part pairs. New inserts have at least 95 % of a 1 mm wall around them and open holes. Drop sensor views clear of every A14 part. Main lids, deck plate, S3 and bumpers come off freely;
the center lid clears the spine by 0.3 mm, as before. All 19 STLs watertight, one piece, not self-crossing. Remaining thin spots were in A13 already, except small 0.5 mm wedges in the lower driver bracket feet.

## Not checked
Slicing, strength, bumper impact, light spread, real USB plugs (room is 11.6 x 6.6 x 25 each; wider ones go in one at a time), S3 port positions against the real board,
S3 Dupont plug height (0.1 mm under the lid bosses with the assumed plug, was 0.6).

## Rebuild
Env: `A9` = A13 FCStd, `BR` = folder of its breps (`dump_breps.py`), `OUT` = scratch, `ROOT` = this folder. `STAGE=lids|end|panels freecadcmd build.py`, `xvfb-run -a freecad assemble.py`,
`freecadcmd export.py`, `freecadcmd motion.py`, `MODE=over|ins2|path|access|print freecadcmd checks.py`. FreeCAD 1.0 mirrors a shape that carries a placement to the wrong spot: `bake()` it first.
