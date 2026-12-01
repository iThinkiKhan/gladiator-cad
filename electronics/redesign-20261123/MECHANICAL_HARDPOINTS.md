# Gladiator mechanical hard points — 23 November 2026

The native assembly now contains **169 attachment coordinate systems**: 58 interfaces with documented roles, plus 111 unclassified bore-axis references extracted from current source CAD. These references expose existing geometry; they do not certify every printed dimension.

## Six rail-to-hood hard points

Coordinates are the **insert-pocket surface entry**, in the current robot frame. Local datum Z points inward along the bore. These differ from the audit cylinder origin (which starts 1 mm outside the rail face).

| Datum | X mm | Y mm | Z mm | Inward axis XYZ |
|---|---:|---:|---:|---|
| Rail_L_Hood_RearLow | 7.5211 | 21.9496 | 40.0000 | 0.9999369, 0.0112352, 0.0000000 |
| Rail_L_Hood_RearHigh | 7.3694 | 35.4487 | 46.0000 | 0.9999369, 0.0112352, 0.0000000 |
| Rail_L_Hood_Middle | 7.1054 | 58.9472 | 45.0000 | 0.9999369, 0.0112352, 0.0000000 |
| Rail_R_Hood_RearLow | 71.4789 | 21.9496 | 40.0000 | -0.9999369, 0.0112352, 0.0000000 |
| Rail_R_Hood_RearHigh | 71.6306 | 35.4487 | 46.0000 | -0.9999369, 0.0112352, 0.0000000 |
| Rail_R_Hood_Middle | 71.8946 | 58.9472 | 45.0000 | -0.9999369, 0.0112352, 0.0000000 |

Pocket CAD diameter **4.6 mm**, depth **7.5 mm**; this is a heat-set pocket, not an M3 thread measurement. Existing hood mount audit accepts six **M3×20** screws; M3×25 bottoms in the blind rail bores. The hood reliefs follow the actual saved bore directions. Front panels attach to the hood’s four roof tabs, not additional rail hard points.

## Other available attachment geometry

- Rails: six seating pegs (3.0×8.1×3.7), two deck retention inserts, two right-rail switch-shelf inserts and four foot through-holes. The later shelf update uses nominal X71, not the older X68; installed rail transforms apply to it.
- Upper deck v4.1: six loose6.0×12.6 peg slots, two6.8×5.4 retention slots, driver/S3/legacy antenna inserts, D10 wire holes, and D20.4 mast locating bore. SeatZ54.5, plate topZ58.5. Peg centers, deck-slot centers and retention insert centers are separate datums; they should not be forced coincident.
- Aluminium chassis: existing openings and pilots, including the corrected X17.8/61.2 pilot columns. Slit-end approximations remain recorded.
- Mast/head: analytic bore axes from the neck, carriage, rotor, split ring, pedestal, yoke, receiver, carrier, sensor/frame, camera case and perfboard. Unclassified references expose centerline geometry without inventing a fastener role.

## Using the datums in FreeCAD

Expand **Chassis / deck layout**, then **LEFT arch rail**, **RIGHT arch rail**, **Upper deck** or **Lower deck**. Named `Mount_*` objects are native FreeCAD coordinate systems; show one with Space and use it as an attachment reference for a new part. They move with their parent assembly. The remaining head datums live beside their associated source solids.

The **Delivered hard-point coordinates** sheet and `mechanical-interfaces.json`/`.csv` record the delivered layout. After moving a parent assembly, use the datum’s live global placement; exported table XYZ values are snapshots. Ordinary attachments to these native datums do not require the harness Python runtime. Repositioning an assembly is not a new mechanical constraint between assemblies.

## Reconciled source limits

- Current rails are the arch v4 solids in the installed-layout pose, not the old straight/portal rails. The saved layout rotates left/right by ±atan(1/89), with Oct16 measured spacing and assumed symmetry about the mast. Jim confirmed the v4.1 deck fitted perfectly. A repeat caliper XYZ survey of every insert is not recorded.
- Old notes bury the Y128 chassis pilots under straight-rail feet. The current arch-rail CAD clears both with a D4 vertical probe fromZ2.01 to10.01. This limited check does not prove complete screwdriver, connector or redesign clearance. AtY111 the same probe intersects the existing mast base, as expected for the installed mount zone. See `mechanical-interface-validation.json`.
- S3: the current deck has the40.10×64.10 pattern, while source notes retain conflicting PCB hole-diameter readings. The model does not erase that measurement conflict.
- Driver standoffs: Jim’s20mm report supersedes the old provisional15mm wedge assumption; the later enclosure board/fin references include the5mm outward shift.
- Native reference solids remain unchanged. The source audit compares current imported geometry against the available upstream CAD, allowing the explicitly fitted repaired head parts. Current PC firmware/mast contract snapshots were hash-checked again and match.

[Complete catalogue](mechanical-interfaces.json) · [Mounting map](Gladiator_Mechanical_Hardpoints.png) · [Editing guide](README.md)
