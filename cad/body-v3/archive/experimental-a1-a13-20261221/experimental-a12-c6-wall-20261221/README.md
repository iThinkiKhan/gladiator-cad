# Gladiator A12: C6 on the sponson wall (2026-12-21, Claude)

Proposal on top of A11 (rear hub). **A13 is the Experimental master.** Nothing printed, sliced or copied to Incoming.
Open `Gladiator_A12_C6_Wall.FCStd`. `C6_Plug_Room` (hidden) shows room for Dupont and USB plugs.

Jim: "You can promote A10. Keep c6 in the sponson. In fact, i think we might be able to mount it on the wall of the sponson to save mroe space. Im confused why the hub wouldnt fit - isnt it there in a9?"

## What changed
- The C6 stands on edge against the outer wall of the left sponson, USB forward, pins facing the middle.
- `C6_Wall_Holder` drops into a slot at the wall and takes one M3x8 from above. The board is clamped by two M2x5 with 5 mm washers, done on the bench.
- Holder plus Dupont plugs reach 24 mm from the wall, leaving about 30 mm of clear floor beside them.
- Replaces the flat A10 carrier. That carrier has only 10.6 mm under the board, too little for Dupont plugs on the C6 pins. Do not print A10 part 14.
- STLs changed: 02 left sponson, 14 wall holder.

## Checked in CAD
No overlaps (3,335 pairs). Holder lifts out with the left lid off. 65 mm clear above its screw: use a hex key.
M3 insert wall full; the two M2 inserts have 86 percent of a 1.2 mm wall (thin beside the board). Both STLs watertight and matching CAD volume.

## Open
- The USB port faces under the nose lid. Plug the cable in before fitting the holder, or undo its one screw.
- C6 outline 17.5 x 21 and pin positions are the maker standard size, not measured on Jims board. Plug length is assumed (14 mm).
- Antenna lead length still not measured (about 160 mm needed).

## Why the A9 hub fitted and the breadboard does not
The A9 hub was a placeholder: a soldered 60 x 37 board 11 mm deep, no plugs drawn. A10s deeper power tray now uses part of that space.
There is about 18 mm from the rear panel to the tray. Breadboard + Dupont plugs = 21.5 (measured). Breadboard + IMU with flat jumper wires = about 14.6.
