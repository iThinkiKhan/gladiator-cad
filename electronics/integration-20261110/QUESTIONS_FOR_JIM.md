# Questions for a more accurate Gladiator model

Updated with Jim's November10 answers. Resolved answers are retained below; only the remaining column needs refinement. Rotor motion questions are deferred until repair.

Already recorded: mast=front; S3 SDA8/SCL9, pan10/tilt13; crossed S3-C6 UART; CAM DC2 purple/MOSI13 green/CS15 blue/SCLK14 white; RES=CAM3V3; screen/CAM/LiDAR5V; selected5/5/4/4 banks; one empty row between body bus groups; saved pan500/1500/2000 and tilt1150/1450/1450. These do not need to be re-entered unless changed.

## Q01 — Current hardware (Answered)

What has changed since the November 9 assembly photos: rotor/split ring fitted, camera case, radar, audio, wiring or shell?

Answer: Nothing changed since November9 photos.

Remaining: Resolved for the present model.

## Q02 — Battery power path (Answered - topology)

In order, where does battery + go through the switch, INA226, distribution board and motor-driver branches? Where are any fuse, protection board, charging connector or disconnect in that path?

Answer: Switch -> INA -> fuse -> distro; motor branches on VBATT; additional buck path to5V.

Remaining: Exact buck takeoff/fuse coverage and fuse rating still needed.

## Q03 — Buck and supply feeds (Partial)

What is the buck/regulator model, set voltage and marked rating, and which output feeds each device today? Is it part of the main PDB or separate?

Answer: Buck path to5V confirmed; Jim refers to Q02.

Remaining: Converter model/current rating and exact tap location were not supplied.

## Q04 — INA terminals (Partial)

What is printed beside each of the four INA226 screw terminals, and where does each attached wire go? Where is the orange VCC lead sourced?

Answer: Power in on VBATT, out through fuse to distro. Monitoring leads to VBATT header and GND, ferrules adapted to jumper leads.

Remaining: Need only physical four-terminal mapping and location of that VBATT header tap.

## Q05 — Mast connector view (Answered - reported order)

For the 4-way mast plug, which face/view did connector facing down mean? With the PCB/header mating face toward you and latch/key UP, what is left-to-right? What is the mating cable face order in the same defined view?

Answer: Yellow / black / green / blue; greenSCL, blueSDA.

Remaining: Factory cavity numbers/physical CAD contact map remain a photo/survey detail.

## Q06 — Occupied sockets and body bus (Unanswered)

Which mast PDB sockets feed CAM, TFT VCC/BLK/GND and LiDAR? Which numbered breadboard rows/holes carry SDA and SCL, and where do S3, INA and IMU join?

Answer: No socket occupancy or breadboard row answer yet.

Remaining: Optional top-down/board-face photos can supply much of this.

## Q07 — Measured rails (Clarification answered; signal measurement unknown)

Do you have measured 5V at mast/CAM/servos, 3.3V at CAM, and idle SDA/SCL voltage relative to GND? Identify the location and power condition for each reading.

Answer: Jim clarified:5V power feeds; SDA/SCL not measured.

Remaining: No wording clarification remains. Future SDA/SCL measurement can refine the electrical record; known CAM3V3/reset unchanged.

## Q08 — Cable dimensions (Partial)

What are the wire gauges or measured insulation diameters, connector types, approximate end-to-end lengths and secured/service-loop locations for mast trunk, servo leads, motor power and UART?

Answer: Almost all connectors are Dupont. November11: white/purple UART+driver controls; orange/yellow5V; grey/brown/blackGND; greenSCL/blueSDA. Body+mast; camera/display signals excepted, power/GND included.

Remaining: Lengths/gauges/OD, exact white/purple per-signal mapping and specific connector exceptions remain unrecorded.

## Q09 — Mast reference and cable travel (Deferred until repair)

After fitting the rotor/ring, what physical camera direction corresponds to saved pan neutral1500 and tilt1450, and what pan/tilt travel leaves the harness relaxed? Does it pull anywhere?

Answer: Rotor has not yet been repaired.

Remaining: No new motion measurements requested now.

## Q10 — C6 and IMU position (Photos received November11)

Can you give C6 and IMU positions/orientations relative to the upper deck or the numbered breadboard rows? Include underside/edge height only if known.

Answer: Two close-up upper-deck photographs show C6 adjacent to S3, USB rearward; GY-BNO08X forward and outboard with header inward.

Remaining: Relative placement resolved. XYZ/height are explicitly estimated until a dimensional datum or row/hole IDs are available.

## Q11 — Radar, audio and motor state (Mostly answered)

Are radar and speaker/audio electronics physically fitted and connected now? If so, what module/pins/supply? Has the November9 right-track reverse fault been repaired, and did any motor wires change?

Answer: Reverse fault repaired; no audio connected; LiDAR functioning.

Remaining: Only radar installation/connection remains unanswered; LiDAR and radar are separate entries.

## Q12 — Antenna endpoints (Answered)

How many external antennas are installed, which board owns each, and what is each coax/pigtail connector and route?

Answer: C6 is the only board with an external antenna.

Remaining: Coax length/connector dimensions can be refined later; ownership no longer open.

## Q13 — Camera case and mechanical changes (Answered)

Which camera case/cover/clip or plug-stop version is physically fitted, and do any printed parts differ from the latest V2 release? Is the shell currently mounted or intentionally off?

Answer: Latest camera holder fitted without any clips.

Remaining: No clip or plug-stop added to installed geometry; retain separately proposed repairs hidden.

