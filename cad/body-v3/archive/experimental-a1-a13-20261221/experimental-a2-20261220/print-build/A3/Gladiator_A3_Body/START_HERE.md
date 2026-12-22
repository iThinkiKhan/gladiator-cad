# Gladiator A3 • Body only, V2 mast retained

**Use the [27-part model](Gladiator_A3_27.FCStd) and [27_part_build](27_part_build/) for the first build.** The 23-part option changes the sensor mounts. Pick one configuration before making the tubs. Keep the existing V2 tube, neck and head, chassis, running gear and R9 power cassette. The battery lid still takes your M3 wing nut.

![Integrated front panel and speaker grille](Views/Front.png)

Open the [exploded assembly](Gladiator_A3_27_Exploded.FCStd) to review how the body comes apart. Use the STL layouts in `27_part_build` for slicing.

## What changed from the 30-part body

| Now part of | What is built in | How it comes apart |
|---|---|---|
| Right tub | Four reinforced power-board posts take the place of the separate tray and four M3 mounts. | Slide off the olive lid and remove the four M2 × 5 board screws. Lift straight up. |
| Spine | Two lower guide seats replace the hub foot and two deck screws. | Remove the center lid and both upper keeper screws. Lift the keeper and hub out vertically. |
| Front panel | Speaker well, grille, ribs and threaded bosses replace the separate speaker housing. | Remove the four front panel screws. Draw the panel forward, disconnect the speaker and undo the two M2 × 12 strap screws from behind. |

![Board mounting seats with lids, power board and hub hidden](Views/Inside.png)

Six fewer screws and four fewer M3 heat-sets. The tubs are now different. The front grille moves with the removable panel. If a built-in seat is damaged it requires repair or replacement of its parent part. The upper hub keeper, driver clamps, separate heat frames and electronics lids, battery lid, side skirts, encoder mounts and switch keeper remain removable. Each floor sensor still has its own replaceable pod. Leave the encoder plugs on the rotating hubs.

## Print order

Open the STL layouts as model geometry in mm, 100%, one file at a time. Center each group without changing the orientation or relative positions. Use your EnderNeo SAFE, 0.20mm Standard - FIrst Layer Comp and Generic PLA @System - First Print settings. Inspect the preview including brim and supports within the 220 × 220 bed and 250 mm height.

1. **Fit_and_tools/00 and 00B** are the deck, sliding joint, dovetail, stud and V2 socket tests. They carry over from A2. Check the lower cross-bolt, the mast lead through the front window and the actual slot locations. Use the 00B sleeve only as a gauge.
2. **01 and 02** run twice each. Test the first pair of identical clamps and one open frame against a driver. Inspect the 31.4 mm solder-tail bridge for sag. Use removable support below that recess if needed. Confirm no contact with the fins. Keep the four M3 × 10 board screws and nuts together with each pack.
3. **03** once with the rails down. Inspect the hub ledges, the mast socket bridge and keyways before fitting inserts. The existing mast takes only the lower M3 × 32 bolt and nut. Keep the left track clear of the bolt path during installation. Omit the grooved mast lock. Check rigidity by hand.
4. **04L and 04R** once each, floor down. Left is S3, right is power. The old A2 left tub can be reused in the 27-part build. Check one side before committing to the second. The four M2 power inserts go directly into the tall right posts. Do not install the former tray screws.
5. **05 through 10** once per file. 05 includes both skirts. 06 includes two olive lids and both end panels, with the grille face down. The original front panel and speaker box are superseded together. 07 uses an M3 × 14 stud seated 5 mm, an 8 mm OD × 0.5 mm washer and the M3 wing nut. Remove nut and washer, then draw the lid back 4 mm while lifting 2.4 mm. 08 supplies the four sensor pods. 09 supplies all three retainers. 10 supplies both encoder mounts and magnet plugs.
6. **Fit_and_tools/16** is the encoder setup set. Use 17 only if measurements call for a shim. Retain 4 × 2 mm magnets and check the nominal 0.8 mm chip gap and track movement.

If A2 parts are already made, the three new shapes are the spine, right tub and front panel. Remove the A2 lower hub foot, power tray and separate speaker box from the build list. Keep the remaining A2 body parts.

[Hardware totals](27_part_build/Hardware.csv) · [Joint list](27_part_build/Joints.csv) · [Layout checks](Checks/Layouts.csv). Allow spares for the trial inserts. Nominal insert holes are 2.8 mm for M2 and 4.6 mm for M3. Check actual stock and screw lengths. Test the 25 × 13 mm assumed sensor size, speaker fit, PCB edge support, cable slack, full mast travel and track movement before closing up.

## Optional 23-part trial

[Trial assembly](23_part_option/Gladiator_A3_23.FCStd) · [Pocket close-up](Views/Sensors.png)

Only use this alternative if the sample passes with your boards. Replace **both** 04 files with the two trial tubs and omit 08. All other layouts are shared. This trades four printed pods for eight loose insulating washers. It has fewer printed pieces but more loose hardware than the 27-part design.

Test **00C** first. The sample is the actual angled nose section. The model assumes 25 × 13 × 1.6 mm boards, 22° beam angle, the original two M2 × 5 screws and two new nonconductive washers per board, 8 mm OD × 2.2 mm ID × 0.8 mm. Use the new insert positions. The board lifts out normal to its face from outside after removing both washers. Check clear insulating land at each edge, screw engagement, connector travel and optical clearance. Reject any contact with live pads, loose retention, pinched leads or blocked optics. The original protective pod face is lost and a damaged seat is part of the tub.

## Verification limits

Both assemblies reopened in FreeCAD. Changed-part intersections, representative tool access, sampled withdrawal paths and modeled optical cones were checked. In the logs, 2.7332 mm³ represents the intentional overlap of an M2 insert with a 2.8 mm pilot. The 27-part check covers 150 candidate pairs. The 23-part check covers 283. All 18 supplied STL files were checked for closed meshes, manifold edges, self-intersection, shell count and bed fit. No slicing, printer operation, load test or physical fit test was performed. The CAD checks do not establish equal impact or fatigue strength.
