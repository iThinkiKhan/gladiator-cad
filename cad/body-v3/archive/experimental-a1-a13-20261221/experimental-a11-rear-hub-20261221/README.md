# Gladiator A11: breadboard hub on the rear panel (2026-12-21, Claude)

Proposal on top of A10. **A13 is the Experimental master.** Nothing printed, sliced or copied to Incoming.
Open `Gladiator_A11_Rear_Hub.FCStd`. `Plug_Room` (hidden) shows the measured Dupont plug height.

Jim: "Not yet, but you did good work. I think I want to keep the hub on/in the rear panel and mount the IMU there vertically. It may be worth it it just keep the breadboard, or modify it - im not sure we would save that much space with female headers and a thru hole pcb"

## Breadboard or soldered board (Jims measurements)
Breadboard with Dupont plugs: 21.5 mm. 1.5 mm PCB + female header + Dupont plug: 25 mm. The breadboard is 3.5 mm thinner, same footprint.

## Changes from A10
- `Hub_Box`: holds the whole 35.5 x 46.3 breadboard, uncut. Stands 11.5 mm out from the rear panel. Three M2 screws from outside
  (two M2x8 into the spine beam, one M2x6 into the panel). The panel window edges hold the breadboard in.
- IMU stands upright on the breadboard, turned inward so it no longer overhangs. 16 of 17 rows take plugs (top row is behind the panel).
- Switch moved 7.6 mm right and 13.3 mm up. Antenna moved 4 mm left.
- C6 stays in the left sponson (assumed); its carrier is now C6 only.
- Spine: two M2 insert holes added in the rear beam at (25, 51.6) and (54, 51.6).

Changed STLs are in `stl/`: 01, 14, 15, 17, and new 23. They replace the A10 files with the same number; the rest come from A10.

## Checked in CAD
No overlaps (6,888 pairs). Box comes straight off with the board plugged in. Power unit lifts past it. Plug tips are 8.5 mm from the
power tray and 11.4 mm from the battery holder. New inserts have full walls. Five STLs watertight and matching CAD volume.
Clear of both rear sensor view cones.

## Open
- Real wires, wire bends and slack for pulling the box back. Breadboard hole positions are the standard pattern, not measured.
- Unscrew the antenna to reach the panel screw behind it (true before too).
- About 15 mm of finger room between the box and the lid lip, 8.5 mm over the two screw ears.
- **S3 firmware must learn the new IMU direction before driving.** `IMU_MOUNT_ROLL_DEG` / `IMU_MOUNT_PITCH_DEG` in `src/BoardConfig.h`
  assume a flat board, and there is no yaw constant. Check level and all three axes with the robot disarmed.
- The IMU sits above the rear motor and near the switch wiring. Heading hold uses the gyro-based game vector, not the compass; the compass may read worse.
