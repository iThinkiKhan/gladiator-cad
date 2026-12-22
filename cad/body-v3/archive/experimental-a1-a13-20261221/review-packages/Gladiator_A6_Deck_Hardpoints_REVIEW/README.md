# Gladiator A6 deck hardpoints

A6 adds eight top-access M3 heat-set insert hardpoints to the A5 deck. It uses two separate mounting surfaces so a fixed bracket can stay on the robot during battery service.

| Surface | Pattern | Example use |
| --- | --- | --- |
| Removable cassette cover | 50 x 50 mm square | Lightweight accessories that lift with the cassette |
| Fixed deck beside the mast | Two 20 mm fore-aft pairs, 30 mm apart across the body | Independent left and right brackets that stay fitted during cassette removal |

[Hardpoints.csv](Hardpoints.csv) gives hole-centre coordinates and seating heights in the robot CAD frame. The pads on each surface have the same height. Fit across only one surface at a time to preserve the cassette removal path and access to the wing nut. The fixed pairs flank the mast and work as separate left and right mounting strips.

All eight nominal M3 insert pilots are 4.6 mm in diameter and 5.2 mm deep, with blind floors. Verify the fit against the inserts in hand. Match screw projection to the available thread depth. The brass rings in FreeCAD show insert positions.

## Checks and limits

All eight pads cleared neighboring geometry and a 7 mm diameter by 38 mm tool-access cylinder. A 30 mm diameter space around the wing nut cleared the sample accessories. The cassette and a roughly 60 x 60 x 16 mm sample cover accessory cleared 26 poses of the existing slide-and-lift removal path, with two roughly 10 x 30 x 16 mm sample mounts on the fixed deck. Toggle the sample envelopes in the FreeCAD tree to see the test sizes.

This is a CAD review model. The loads, real insert fit and the clearance of any specific accessory still need checking on the robot. Keep heavy or high-leverage accessories on the fixed chassis structure and check the attachment before use.

