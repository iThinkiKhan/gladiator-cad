# Wiring photographs and colour key — November 11, 2026

Photographs supplied in this conversation: `X:/1 fileshare/20261111_072753.jpg` and `20261111_072746.jpg`. Both were visually inspected. The original named files were no longer present when archiving was attempted; `photos-20261111.json` records that limitation with null hashes. No replacement image or invented hash is used.

Jim: "white, and purple are tx/rx from c6 and comm lines for the motor drivers. Orange, yellow are 5v pwr feeds. Grey, brown, black are ground lines. Green is scl and blue is sda".

Jim confirmed the mast follows the same scheme. When asked about the older local camera-to-display colours, Jim clarified: **"yeah, camera to screen are not included in the color scheme, except power and gnd lines"**.

Therefore the general body/mast colour key excludes only the local camera-to-screen signal leads. Their physically verified November9 colours remain purpleDC/GPIO2, greenMOSI/GPIO13, blueCS/GPIO15, whiteSCLK/GPIO14. Camera/display power and GND use the general power/GND scheme. The recorded TFT reset tie to CAM3V3 is retained; no new reset-wire colour is inferred.

White/purple is a signal group, not evidence assigning white toTX or purple toRX. Orange/yellow and grey/brown/black similarly do not identify every individual wire. Existing specific lead observations are preserved where available. GreenSCL/blueSDA apply to the shared I2C bus.

## Placement observations

Frame remains +Y toward mast/front, +X right, +Z up. Photos show C6 on the right-side breadboard adjacent to S3, USB toward rear (-Y). The GY-BNO08X is ahead (+Y) and outboard (+X) of C6, with its header toward the S3/inboard side. Photographs identify the board as GY-BNO08X but do not identify the exact chip variant or hidden straps.

Known references: breadboard35.5x46.3x9.3mm; BNO board26x15mm, previously recorded9.5mm outboard overhang; Seeed C6 catalog21x17.8mm ([official source](https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/)).

The model uses separate zero-thickness board outlines with labelled **photo-estimated** positions. Their heights and row/hole contacts are unmeasured. They are visual placement references, not fit/clearance geometry, calibrated photogrammetry or measured PCB thickness. The existing combined envelope remains hidden for comparison.
