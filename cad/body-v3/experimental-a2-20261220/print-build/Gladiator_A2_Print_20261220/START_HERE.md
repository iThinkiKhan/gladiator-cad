# Gladiator A2 • M3 wing nut edition

**Start with [00 Fit checks](01_Start/00_Fit_checks.stl).** Use the [plate checklist](Checklist.html) for top views and repeat counts. The checklist is an offline HTML file.

Import a single numbered STL at a time as model geometry in mm. Keep the supplied orientation, scale and spacing. Center the group together on the bed. Use your EnderNeo SAFE printer, 0.20mm Standard - FIrst Layer Comp and Generic PLA @System - First Print presets. Each file is one layout. Check the slice preview, including any brim or supports, within 220 × 220 mm and Z ≤ 250 mm.

**Repeat only 01, 02 and 04.** All other numbered layouts are one run each. 17 is optional. The Singles folder offers replacements for individual pieces on multi-part layouts. Skip those duplicates on the first build.

## Before a long print

| Plate | Test |
|---|---|
| 00 • large gauge | Lay it on the aluminum deck with the large mast hole forward. Check the foot slots, four small holes and mast location. |
| 00 • two short flat samples | Hold the broad top faces against one flat surface. The tongue slides under the lip without flexing. Check the 0.65 mm seam and 0.4 mm play at the flat overlap. |
| 00 • two tall samples | Turn the socket so its dovetail recess faces up. Drop the projecting key in vertically, wider end up. Check full seating and screw alignment. No hammering. The extra rectangular foot is just a handle. |
| 00 • narrow base and slotted rectangle | Try a spare M3 insert in the base. Test the stud, lid travel and wing nut described below. The socket and base each consume one extra M3 insert if fitted. |
| 01 and 02 • one of each first | Fit both bars to a real driver, then lower the frame over the fins. Check hole pitch 39.5 mm, fin footprint 49.5 × 32 mm and solder clearance. The clamp-to-fin gap is only 0.6 mm. The frame has 1.5 mm side clearance and 2 mm at each end. Repeat both layouts for the second driver after a good fit. |
| 03 and first 04 | Dry-fit one side to the spine and deck before repeating the tub. Check the 185 mm overall hub-face span, idler nut projection within 7 mm, actual track motion and wire access. |

## M3 battery lid

![Wing nut on the new center lid](Reference/Battery.png)

The orange part in the [FreeCAD reference](Reference/Gladiator_A2_M3.FCStd) represents your metal wing nut. No printed knob is needed. The other lids keep recessed M3 screws.

1. Seat the center insert flush in the spine. Use a headless M3 × 14 stud with 5 mm inside the insert and 9 mm above the spine. Check that the stud stays seated when the wing nut is removed.
2. Fit the two front hooks, guide the slot over the stud, then slide the lid forward and down. Fit an M3 washer, 8 mm OD × 0.5 mm thick, and the wing nut. Tighten by hand. The washer spans the slot.
3. Check the actual nut on the small sample. With that stack the exposed thread above the washer is 5.5 mm. Check full thread engagement and seating. The model shows an illustrative 22 × 10 mm nut. A 30 mm diameter × 15 mm high turning envelope and a 42 mm diameter finger space above it cleared in CAD. Wing dimensions were not measured.
4. To open, remove the nut and washer. Leave the stud installed. Draw the lid 4 mm rearward while lifting about 2.4 mm, then lift clear. The new 3.7 mm wide slot allows this motion.

## Print and assembly notes

* **01 • clamps.** Feet down, tower up. Inspect the 31.4 mm bridge above the 2.6 mm solder-tail recess. If bridging is unreliable, use removable support under that recess. Clean it fully before fitting.
* **03 • spine.** Rail tops face the bed. Inspect the 20.4 mm socket bridge, keyways and screw pockets. Keep support out of blind insert bores. Check the deck fit before installing hardware.
* **04 to 10 • body.** Print both identical tubs floor down, then rotate one 180 degrees for the right side. Leave the skirts outside face down. Fit switch keeper before rear panel and antenna. Fit boards and driver bars on the bench. Secure the tray before the power board. Do not obstruct sensor cones or the sliding lid tongue. Check the assumed 25 × 13 mm sensor board before fitting all four pods.
* **11 and 12 • mast.** Install the M3 × 32 cross bolt before the side assemblies. Fit the twist lock and V shoe before the neck. Tube stands 144 mm high. Use a brim if needed. Keep both lead windows and the bore clear.
* **13 • neck.** The two guide ends are trimmed 0.5 mm to put the collar flat on the bed. Support the servo pad, its ribs, arm and flange. Keep the cable gutter and collar accessible for cleanup.
* **14 • pedestal.** Support the underside of the upper platform. Keep supports outside the central 17 mm radius around the hub. Check the screw access holes.
* **15 • tilt set.** Inspect the yoke bridge and receiver ledges. Confirm free axle movement without forcing it. Reuse the existing head electronics and unchanged head parts.
* **16 and 17 • encoders.** Use the plate and centering pin with the skirt off. Check alignment before tightening. Pull the pin and use the shoulder pusher for plug depth. Remove the plate before fitting the AS5600. Check the 4 × 2 mm magnet, nominal 0.8 mm chip gap and free rotation. Use the 0.5 mm shim only if the measured gap calls for it.
* **Final closure.** Route leads away from tracks, fins and lid edges. Fit each frame with two M3 × 6 low heads, then slide the olive lid toward the fins and fit two more. The model assumes heads 5.6 mm across × 2 mm high. See [service view](Reference/Service.png) and [inside](Reference/Inside.png). Isolate power before working inside.

## Inventory and scope

[Parts and dimensions](Parts.csv) · [Hardware totals](Hardware.csv) · [Joint list](Joint_list.csv) · [Mesh audit](Records/Final_check.csv)

38 installed pieces across the body and revised mast, plus gauges and tools. Reuse the existing chassis, running gear, R9 power cassette and unchanged head components. The hardware list covers the A2 joints, including reused deck fasteners. Allow spare inserts for the tests. M3 pilots are 4.6 mm and M2 pilots 2.8 mm. The checked model assumes 5 mm long M3 inserts and 3 mm long M2 inserts. Match your stock before installation.

The STL set adds bed-side entry relief on selected holes and slots. Use the STLs for printing. The FreeCAD file shows assembly dimensions. Old A2 preview images may still show the original thumb knob. Plate 07 and the M3 reference supersede it.

All layouts were reloaded and checked for closed meshes, orientation consistency, self-intersections, part count, spacing and bed bounds. No slicing or hardware test was performed. Physical fit, harness slack, strength, vibration and heat under load remain to be checked.
