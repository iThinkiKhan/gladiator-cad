# Gladiator V3 lower power cassette on the R7 mounting pattern

The [heat-set electronics mount fit study](../r7-electronics-mounts-20261209/README.md) adds the board fastening details for assembly and wiring.

The accepted [R7 mounting plate](../deck-mounting-plate-r7-20261209/Gladiator_V3_Deck_Mounting_Plate_R7.FCStd) provides the outline and A/E/F/K clamp axes for this fit study. R7 is the 1.05 mm coupon pattern accepted in commit `c9b499a`. This carrier trial uses a 3.05 mm main web, deeper A/E/F pads and a shallower K nut seat under the charger. The amber coupon reference can be toggled in FreeCAD to inspect the original fit surface beneath the new retention and wiring features. Assembly coordinates add 7.5 mm in X and 3.0 mm in Y to the coupon coordinates.

## Components and service

| Component | Placement and retention |
| --- | --- |
| USB-C charger | Flat in the forward pocket, port facing the mast. Two small keepers screw to the carrier and hold dielectric pads against bare board edges. Confirm the actual PCB hole centers before substituting direct screws. |
| INA226 | Flat in the rear, screw terminals toward the center and I²C header toward the rear. The keeper screws to the carrier on the left and engages a tab on the right. |
| BMS and servo buck | The BMS sits above the isolated tray. The wider servo buck sits below it, over the black component row in plan, with a solid 1.6 mm insulating divider. Seat and strap the buck independently. |
| Outer cover | A single shell attaches to the carrier with six flush screws. The shell has open motor-lead crossings, separate harness openings and a right rib that passes below the modeled front wheel bolt. |

Jim measured the servo buck at 43 × 21 mm, with a 1.3 mm PCB. The brass adjuster is 13.2 mm high and the capacitors are 12 mm high, both including the PCB. The charger envelope is nominally 39 × 18 × 6.3 mm. The measured INA226 PCB is 26 × 22 × 1.6 mm and its terminal stack is 14 mm including the tails. The modeled BMS is 60 × 45 × 5 mm before solder and wire bends.

Fit and clamp the carrier to the aluminum at A, E, F and K. Keep the charger out while fastening K, then seat both flat boards, attach their keepers, and install the isolated power tray. Wire and inspect everything with the cover off. Install the cover last. The inner keepers and tray remain attached during cover removal. With the battery disconnected, verify the actual lead positions, wheel hardware, mating plugs and cable bends before closing the case.

In FreeCAD, hide **06 One Piece Outer Cover** and show **Outer cover in removal position** under **Service view**. Toggle the orange clearance envelopes to see the front charger exit, rear I²C and INA power exits, and the left servo-supply route.

## FreeCAD checks and whole-robot review

The [cassette checks](r7-cassette-validation.json) cover 82 modeled interfaces, including clamp bores and hardware, both 15 mm lead zones, and sampled cover removal. All six print meshes are closed. At the modeled hardware depths, K leaves 0.55 mm to the charger envelope and E/F leave 1.30 mm to the BMS.

The [whole-robot review](Gladiator_V3_Experimental_R7_Review.FCStd) overlays the R7 assembly on the V3 branch model. Old cassette solids are hidden in this view. The [overlay checks](v3-assembly-overlay-check.json) show no overlap with the aluminum or motor cans. Both provisional encoder envelopes overlap the new cassette. The front envelope reaches the charger and carrier. The rear envelope reaches the INA226, keeper and cover. Resolve encoder placement from the actual motor shaft and encoder dimensions before adding either encoder. The electrical registry and netlist in the whole-robot model still represent the prior wiring.

## Power and wiring

Feed the servo buck from the protected, fused and switched pack supply downstream of the INA226 shunt. The shunt sees operating current to both the existing primary PDB and the servo buck. The charger remains on the protected pack side of the operating switch. Trace the installed pack and switch connections before updating the schematic.

Run `5V_SERVO` and `GND_SERVO` to the upper deck as a keyed pair. Return servo current directly to the lower buck. Servo and logic share the protected system return at BMS `P−`, with distinct 5 V rails and dedicated ground banks on the PDB. The small buck remains on logic duty. Route the I²C pair out the rear, clear of the motor and high-current bundle where possible. Confirm terminal screwdriver access, USB-C insertion, strain relief and buck trimmer access with the wired boards mounted.

## Hardware to verify

- Keep every installed part, wire retainer and screw head within 15 mm of the aluminum where it lines up with either motor lead. Lead and axle locations in plan still use photo-derived envelopes. The outer cover reaches 30 mm only away from those crossings.
- The K clamp is under the charger PCB. The prototype allows hardware to reach a maximum of 4.45 mm below the aluminum at K and 5.7 mm at A/E/F. Check the actual nut size, bolt projection and tool access. Leave room for dielectric insulation above the charger. Select final bolt lengths from the assembled stack.
- Confirm the printer fit of the nominal 5.7 mm across-flats nut pockets, contact around the clamp pads and structural stiffness. The 3.05 mm web and nut seats are fit-study choices. The existing cover and keepers use nominal 2.8 mm M2 insert pockets. Board heatsinks and their actual envelope still need confirmation.
- Confirm the as-wired BMS height, mast screw protrusion and all board mounting details. The 5 mm BMS body and the two mast screw recesses remain trial geometry.

The build uses `build_r7_cassette.py` with the adjacent R7 FreeCAD model and `Packing_Reference.FCStd`. Run it as a FreeCAD macro. The optional `GLADIATOR_R7_PLATE`, `GLADIATOR_PACKING` and `GLADIATOR_R7_OUTPUT` environment variables set source and output paths. For the full V3 overlay, run `build_v3_review.py` with `GLADIATOR_V3_MASTER` set to the branch's `Gladiator_V3_Experimental.FCStd` and `GLADIATOR_R7_OUTPUT` set to the cassette output folder.
