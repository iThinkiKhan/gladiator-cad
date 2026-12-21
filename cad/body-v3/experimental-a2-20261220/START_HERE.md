# Gladiator Experimental A2  |  20 December 2026

Open [the assembled robot](Gladiator_A2.FCStd) for measurements or [the service view](Gladiator_A2_Service.FCStd) to see which screws and clamps come out together. The latter offsets parts and hides the mast and head. A1 remains the master. A2 is a fit study.

![Installed covers with the upper mast hidden](pictures/Covers.png)

## Opening a bay

The mast end is the front. Isolate power and disconnect charging before working inside. Let the fins cool. Use the outer pull tabs and leave the fins unloaded.

| Job | Fasteners | Motion |
|---|---|---|
| Reach the S3 or power board | Two M3 × 6 at the free end of the olive lid | Slide 6 mm away from the fins, then lift. Left slides rearward, right forward. The graphite frame stays on. |
| Get to a driver | Two M3 × 6 on its graphite frame | Lift vertically over the fins. Leave the olive lid and battery cover fitted. |
| Remove a driver | Four outer M3 × 12 into tub posts | Disconnect leads as accessible and lift the board and both bars together. Leave the four inner PCB bolts and loose underside nuts together for bench work. |
| Remove the right power tray | Four M2 × 5 board screws, then four M3 × 6 tray screws | Remove the power board first. It obstructs a 4.8 mm tool shaft at the tray screws. |
| Reach an encoder | Two M3 × 8 skirt screws | Support the machine clear of the bench. Slide the skirt diagonally down and out. The encoder stays put. |
| Reach the cells or side keys | One battery thumb screw and knob | Draw the center lid 4 mm rearward while raising it about 2.4 mm, then lift. Use a short key on the middle side bolts under the head. |

![Driver packs and covers lifted clear](pictures/Service.png)

## Trial fit before making large parts

The STLs are model geometry in millimetres. All are oriented for the bed. File quantities refer to a full pair of side assemblies. This is a change set with a deck gauge. The native assembly includes the unchanged A1 parts.

1. Check the A1 deck gauge against the real slots and mast center. The measured hub faces should span 185 mm in the model. Confirm the assumed 7 mm idler nut allowance and track width.
2. Try the two small samples in **models/fit**. Place the flat outer faces down on the same surface and slide A into B with the 32 mm edges aligned. The seam is 0.65 mm and the flat overlap has 0.4 mm vertical play. It should slide without snapping or bending. Check first-layer flare and clear any strings.
3. Fit one common clamp and one frame to a real driver before repeating. Check 39.5 mm hole pitch, 49.5 × 32 mm fin footprint, 28 mm height and the solder tails. The clamp comes within **0.6 mm** of the sink. Check the 31.4 mm bridge across the tail recess for sag and the 2.6 mm recess for clearance. Reject contact with tails or fins. The frame clears the sink by 1.5 mm on the sides and 2 mm at its ends. The fins project 2.2 mm above it.
4. Check your actual M3 × 6 heads against the 6.7 mm diameter, 2 mm deep recesses. The model uses 5.6 × 2 mm heads, 2.2 mm seats and 3.8 mm nominal engagement. Verify alignment with the insert seated flush. A taller head will stand proud.

## Assembly order

* Keep the A1 chassis, power cassette, spine and mast order. Fit the mast cross bolt before the sides. Fit the twist lock before the neck. Fit the switch keeper to the rear panel on the bench, then attach the panel before the antenna obstructs the upper screw.
* Each side uses the same tub, slide lid, fin frame and two identical clamp bars. Turn the complete layout 180° for the other side. Use the existing 4.6 mm M3 insert bores. Fit inserts before boards. Keep the new post webs clear of harnesses and skirt sockets.
* Bench-fit both bars to each driver on the heatsink face with the posts pointing up. Use the four inner M3 × 10 bolts and nuts. Plan the underside terminals and lead slack before lowering the pack. Fasten its four outer M3 × 12 bolts. The power tray goes in before its board. Install the S3 on the left.
* Route leads clear of the fins, slide lips, screws and track. Fit the sides on the spine keys, three M3 × 16 per side. Retain A1's encoder setup and 4 × 2 mm magnets. Fit skirts and pods. Refit the battery lid.
* Seat the frame vertically. Start both screws before tightening. Slide the olive tongue under the center of the frame, then fit its two screws. All eight outer cover screws are M3 × 6. Confirm the lid is seated at the seam without lifting either corner.

## What the checks establish

Both native files reopened with 360 objects and 343 valid grouped parts each. Three wiring sheets match A1. Of 656 candidate pairs screened in the assembly, no unexpected intersections were found under the A1 contact rules. Four modelled sensor cones cleared. The 50 insert checks cover representative positions including shared left and right geometry. Both sides were checked separately for lid, frame, skirt and driver withdrawal at sampled positions. The nominal tub-to-track gap is 7.97 mm. The four changed part types total about 1.76 cm³ less solid material across the robot than A1.

The small models, deck gauge and four changed part types each reopened as one closed mesh without detected self-intersections or non-manifold edges. See **checks** for measurements. Internal FreeCAD object IDs retain A1 names such as Grille and the original screw coordinates. Use the A2 tree labels and actual geometry.

Open fins admit debris and splash. Actual temperatures, impact strength, vibration, harness slack, connector removal and moving track clearance still need bench checks. The A1 floor board and speaker amp dimensions remain unconfirmed. No slicing, G-code or printer operation was performed.
