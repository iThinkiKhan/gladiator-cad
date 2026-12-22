# A2 body with the existing V2 mast

Keep the complete V2 tube, fitted neck, head and pan/tilt hardware together. The A2 body can use the V2 lower cross-bolt interface. No new groove, tilt axle or locking shoe is needed for this option. The original full A2 print set is unchanged.

**Start with 00 in 01_Start and the separate 00B_V2_socket_trial.stl.** The V2 fit is based on the released solid-tube CAD. Actual bolt alignment, wiring and stiffness need a dry fit. The trial is an isolated piece of the exact A2 spine socket, approximately 35 × 34 × 64 mm. It is a gauge only. Hold the mast while testing.

1. Import the STLs individually as model geometry, mm, 100%, centered without auto-orienting or rearranging. Use your EnderNeo SAFE and 0.20mm Standard - FIrst Layer Comp settings. 00B prints upside down like the spine. Inspect the 20.4 mm socket bridge, then clear any strings before trying the tube.
2. Turn the gauge upright with the small locating boss down. Point the V2 lower wire window and the gauge's rectangular opening toward the front. The nominal tube is 20 mm in a 20.4 mm bore. The bolt axis is 7 mm above the tube end. At alignment the tube bottom sits about 0.6 mm above the socket floor. Align the holes gently without forcing the tube to bottom out.
3. Try the M3 × 32 cross-bolt with M3 hex nut. Check the actual leads and connector ends can pass without pinching. The reference window is 10 × 12 mm. The socket is closed at the bottom. If the mast is prewired, disconnect the body ends and feed them through the side opening as the mast slides in. Stop if the plugs cannot pass. Check for rocking or twist with the bolt secured. This option relies on the cross-bolt and socket alone.
4. The left track overlaps the incoming bolt path in CAD. Fit the lower bolt with the track clear, before the side boxes and skirts. If necessary take the left belt off for access. Allow access to both the bolt head and nut. Check the mast lead at both ends of its existing pan range before closing up. Retain the original upper mast hardware.
5. Install no A2 V shoe against the round tube. Leave the two top lock mounts unused. The battery lid has its own front tabs and rear fastener. It does not need the A2 twist lock.

## Print order

| Layout | Quantity and notes |
|---|---|
| 00 and 00B | One each for fit checks. 00 contains the deck gauge, dovetail, lid lip and wing-nut test pieces. Allow two spare M3 inserts if testing both samples. |
| 01 and 02 | One each per side. Check the pair of clamps and frame on one real driver first. Inspect the 31.4 mm bridge over the solder tails. Use removable support there if needed. |
| 03 | One spine, rail tops down. Check the gauge on the actual deck before committing to this. |
| 04 | Two identical tubs. Fit one first. Turn the other 180 degrees for the opposite side. |
| 05 through 10 | One run each. Plate 07 uses the M3 wing nut. Check sensor boards and track travel before closing up. |
| 16 and 17 | One set of encoder tools if fitting encoders. 17 is an optional 0.5 mm shim. |

30 installed printed parts. The Singles folder is only for replacing individual parts on grouped layouts. Keep the chassis, power cassette and existing mast/head. Plates 11–15 are intentionally omitted. Hardware.csv and Joint_list.csv exclude the A2 upper mast hardware but include the lower cross-bolt. Reuse existing hardware where it matches.

For plate 07 fit the M3 × 14 headless stud 5 mm into the center insert, leaving 9 mm above the spine. Use an 8 mm OD × 0.5 mm washer under the wing nut. Check engagement with your actual nut. Remove the nut and washer, slide the lid about 4 mm back while lifting 2.4 mm, then lift free.

The other STLs match the checked A2 release. 00B passed closed-mesh, bed and volume checks. No slicing, printing or physical load testing was done.
