# Masthead PDB wiring - current user report, 2026-11-06

This supersedes the earlier proposed pin order and colour scheme. Jim reports the masthead board finished, the primary PDB masthead JST hookup finished, and the upper-deck breadboard buses assembled. The cable was the remaining work; completion, continuity, powered operation and full-motion clearance have not been reported.

## Actual selected JST order and colours

Jim's exact view reference: **"with the connector facing down, left to right"**:

**5V | GND | SCL | SDA**

| Position in that view | Net | Wire colour | Selected output bank | Proposed solder-side feed tail |
| --- | --- | --- | --- | --- |
| V1 | +5V | yellow | B11-F11 | F11 |
| V2 | GND | black retained from earlier plan; not explicitly reconfirmed | B4-F4 | F4 |
| V3 | SCL | green | N10-Q10 | Q10 |
| V4 | SDA | blue | S8-S11 | S8 |

Red is Jim's VBATT colour. This four-pin masthead connector carries the5V accessory feed, GND, SCL and SDA; no VBATT conductor is assigned to it.

V1-V4 are drawing labels for Jim's stated left-to-right view, not factory cavity numbers. His handling orientation has not been mapped to a photograph of a specific mating face or to the CAD carrier-to-screen axis. The former P1-P4 carrier-to-screen plan is superseded; do not apply its labels, colours, or mirrored-face drawing to the completed board. Identify each actual contact by continuity through the mated pair.

## Cable between the finished hookups

- Fit the four-pin mating plug at the masthead end first, with wire identities matched to the actual finished board.
- Route loose lower ends through the yoke and mast before fitting lower housings. Leave service slack for PCB removal and pan/tilt movement.
- Yellow5V and GND exit the LOWER mast window to the primary PDB's prepared masthead power hookup. Its physical two-pin polarity must be checked against the actual PDB; no left-to-right order is assumed here.
- Green SCL and blue SDA exit the UPPER window to the top-deck breadboard's corresponding bus groups. Male Dupont breadboard ends, solder-spliced and individually heat-shrunk to the JST cable leads, were the latest proposed termination; the separate two-pin I2C JST is optional.
- Crimp JST wire contacts, or use a prewired mating plug and splice the insulated wire leads. Secure the harness so the breadboard contacts and solder joints carry no pull load. Retain dedicated servo power/GND/PWM harnesses and local camera-to-screen SPI.

## Assembled upper-deck breadboard buses

Jim now reports **ONE empty row between SDA and SCL**, because the C6 blocks access to another row. This replaces the previous two-row-buffer plan from [Extend SDA SCL Rows](chatgpt-conversation://6aed0c57-4b34-83e9-9902-453fe6f32f36).

The proposed four-pin commoned male-header comb per signal is retained as the construction concept: one pin in each adjacent breadboard row, exposed rear ends joined and insulated. Each five-hole row is internally connected; neighboring rows need the commoning bridge. Solder combs outside the breadboard to avoid heat damage. Actual row numbers, occupied holes, free-hole capacity and exact as-built comb construction are unreported.

The accompanying diagram uses relative R1-R4 SDA, R5 empty, R6-R9 SCL only to show the revised grouping. It is NOT an as-built hole map, and these are not measured breadboard numbers. Connect green SCL and blue SDA to free holes in their respective commoned groups, preserving the existing controller feeds. Firmware remains SDA GPIO8, SCL GPIO9,400kHz.

A single empty row provides physical separation; it does not add buffering or level conversion. Keep the commoning bridges insulated, and verify the two groups are electrically separate with power off and controller/devices unplugged. Shared GND remains through the supply system; the signal connector carries SDA/SCL only.

## Selected board buses and electrical checks

Selected mechanical layout remains5GND/5power/4SCL/4SDA: B4-F4 GND, B11-F11 5V, N10-Q10 SCL, S8-S11 SDA. Each bank must be commoned only to its own net; the plastic strip does not electrically join its terminals. Feed-tail locations above remain a proposal, not an inspection of Jim's completed soldering.

Jim confirms both the installed ST7789 screen module and SEN0628 supply are5V, and reports the laser has worked reliably. Actual powered idle SDA/SCL voltages are still unmeasured. The SEN0628 reference schematic shows10k connector-side pull-ups toVIN; the shared S3 bus must remain3.3V logic. The passive board has no regulation or level translation. No extra pull-ups are specified.

With the cable/board disconnected from power and devices, verify each contact reaches only its own bank and its intended lower termination, and check for cross-shorts. Check5V/GND polarity against the actual primary PDB hookup before accessories are attached. Powered bus voltage and final harness movement remain physical checks; no power or firmware changes were made by this documentation update.

## References

- Firmware: `firmware/src/BoardConfig.h` (SDA8,SCL9,400kHz).
- [JST XH manufacturer drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf).
- [SEN0628 schematic](https://dfimg.dfrobot.com/wiki/21121/SEN0628_rp2040-8-8-matrix_schematics_v1.0.pdf), Connect sheet.
- [ESP32-S3 datasheet](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf).

No physical CAD geometry changed. The wording above distinguishes Jim's assembly report from unperformed electrical or motion tests.
