> CURRENT STATE — October 31, 2026: The event is complete. See [standard development state](docs/DEVELOPMENT_CURRENT.md) for the restored source baseline and live CAM restoration status.

# Gladiator

**Next milestone: [Interface v1](docs/INTERFACE_V1.md).** Field controls on the
phone, one C6 development interface, independent S3 recovery service. S3 remains
the authoritative controller. Implementation is built and host-tested; paired
firmware installation and physical acceptance remain.

Sensor Core v1 firmware for an ESP32-S3 tracked robot using two BTS7960 motor
drivers. BLE and field-web drive control remain available. A dedicated
sensor task provides modular INA226, BNO085, SEN0628 8x8 ToF and SEN0610 C4001
drivers, native measurements, derived values, timestamps, independent sampling
rates, and sensor health. The INA226 and BNO085 are connected. The SEN0628 driver
was bench tested on 2026-09-09 against the real sensor using the CYD rig in
`src/bench/`, at a steady 15 Hz with no bus or protocol errors, but the sensor is
not yet installed on the chassis. The SEN0610 still requires a physical bench test.

A Seeed XIAO ESP32C6 runs the separate `gateway/` communications coprocessor:
external-antenna Wi-Fi, one phone field interface, a tabbed development site,
saved network settings, and authenticated C6 OTA. **The S3 is the authoritative
brain** for motors, safety, sensors, ownership and future autonomy. Gladiator
Link v2 carries typed, rate-controlled messages over preferred UART
(S3 TX4/RX5 â†” C6 RX17/TX16) or authenticated Wi-Fi, with sustained-loss failover,
stable UART recovery, and optional Wi-Fi bandwidth leases. Native sensor detail
and retained logs are requested explicitly. See [Gladiator Link architecture
and validation guide](docs/GLADIATOR_LINK.md) and [gateway setup](docs/NETWORK_GATEWAY.md).

The paired v2 firmware must be built and installed on both boards. This change
has host/browser validation; physical cable-loss, radio coexistence and motor
watchdog timing still require the bench procedure in the architecture guide.

See [Sensor Core architecture, wiring and bench guide](docs/SENSOR_CORE.md).
C6 `/dev` contains the development tools; S3 `/service` contains recovery and
firmware maintenance. S3 `/api/sensors` exposes the complete snapshot. Send `sensors` over USB serial for the same JSON.

The PlatformIO target is configured for the installed N16R8 module: 16 MB flash,
8 MB octal PSRAM, and Espressif's 16 MB dual-OTA partition table.

## Pin map

| Track | Signal | ESP32-S3 GPIO |
| --- | --- | ---: |
| Right | R_EN | 16 |
| Right | RPWM | 17 |
| Right | L_EN | 11 |
| Right | LPWM | 12 |
| Left | R_EN + L_EN (tied) | 2 |
| Left | RPWM | 42 |
| Left | LPWM | 41 |

R_IS and L_IS are unused. The S3 ground, both BTS7960 logic grounds, and battery
ground must be common. Motor power comes from VBATT at the drivers, not USB.

## First test

1. Put the chassis on blocks so both tracks are clear of the floor.
2. Build and upload the `gladiator_s3` PlatformIO environment on COM25.
3. Open the phone app, choose **Drive**, connect to **Gladiator**, then arm.
4. Select 25% and briefly hold each direction.
5. The first powered test confirmed that both drivers use the same logical
   polarity, so Forward/Reverse command both tracks together and Left/Right
   command opposite track directions.

## INA power monitor wiring

Do not use GPIO19/GPIO20 for I2C while this S3 is programmed through native
USB: those pins carry USB D-/D+. The installed INA226 uses SDA=GPIO8 and
SCL=GPIO9.

The module was identified as an INA226 with an R002 (0.002 ohm) shunt. Firmware
auto-detects its address from 0x40 through 0x4F (0x4A/B reserved for the IMU), reads bus and shunt voltage
directly, and calculates current using the installed shunt value. Serial and
the phone Drive tab report live voltage, current and power plus minimum voltage
and peak absolute current since boot.

## Status light

The onboard WS2812 (GPIO48) is the only status channel that works with no
cable, no phone and no Wi-Fi client. If the light stays dark, the board is a
revision that wires it to GPIO38: change `STATUS_LED_PIN` in `src/BoardConfig.h`.

At boot the controller announces why it last restarted, then switches to live
status. Highest priority wins:

| Light | Meaning |
| --- | --- |
| Two short green flashes | Ordinary start; live status follows |
| N red blinks, repeated 3x | Abnormal reset: 2 brownout, 3 panic, 4 task WDT, 5 interrupt WDT, 6 other WDT, 7 unknown |
| Amber solid | Driving; outputs are live |
| Amber 2 Hz | Armed and idle; it can move without warning |
| Red 1 Hz | Maintenance AP is not running |
| Magenta double-blink | I2C bus down, or the power monitor went offline |
| Blue solid | Phone connected over BLE |
| Cyan solid | A Wi-Fi station is associated |
| Green breathe | Healthy: AP up, safe, nobody connected |

A red blink code that repeats forever instead of giving way to live status is a
reset loop, and the code says why. A host opening the USB serial port resets
the S3 on purpose (raw reason 0x15/0x16); that is suppressed and never reported
as a fault. `/api/status` and the `sensors` snapshot both carry `led`, `apUp`,
`apStations`, `resetReason`, `resetRaw`, `resetBlinkCode` and `bootCount`.

`bootCount` lives in RTC memory: it survives a reset but not a power cycle. A
count above 1 on a battery that never left the chassis means the controller
restarted itself rather than being restarted by someone.

The light is capped to `STATUS_LED_MAX` (40/255) so it is not a meaningful load
on the battery it reports about, and the RMT write is issued only when the
colour actually changes.

## Wireless maintenance and OTA

The controller creates a WPA2 recovery access point at boot and during C6 link
failure. After stable UART recovery, its Wi-Fi shuts down when no service client
is connected. Existing BLE remains idle/available; battery-critical radio
shedding takes precedence over communications recovery.

- Network: `Gladiator-Setup`
- Wi-Fi password: `GLADIATOR_MAINTENANCE_AP_PASSWORD` in `shared/secrets.h` (gitignored; copy `shared/secrets.example.h`)
- Recovery field interface: `http://192.168.4.1/field` (S3 root opens service)
- Recovery service and S3 OTA: `http://192.168.4.1/service`
- Normal C6 phone interface: `http://192.168.8.1` (Gladiator-Gateway)
- C6 development website: `http://192.168.8.1/dev`

The field page provides the shared hold-to-run drive controls and five power
levels. C6 `/dev` adds controller testing, four sensor views, communications,
system, logs and firmware tools. S3 `/service` is recovery-only, with disarm,
fault evidence, retained logs and S3 firmware upload. Direct fallback driving is
an explicit recovery link to `/field`. Legacy S3 command APIs remain compatible.
BLE and web control retain their established ownership and deadman behavior.
For the web updater on the normal field network, join `Gladiator-Gateway` and open
`http://192.168.8.1/dev`. In **Communications**, use **Request Wi-Fi bandwidth for
60 seconds**, then open `http://gladiator-s3.local/service` and upload the S3
application. The maintenance lease expires automatically. Use
`.pio/build/gladiator_s3/firmware.bin` for the standard S3 image or
`.pio/build/gladiator_s3_drive_bench/firmware.bin` for the mast-locked drive bench.
Keep the mast-locked image in use while the servo supply is on hold. Confirm
the S3 restarted in the alternate OTA slot and reports it valid.

Both browser and PlatformIO OTA updates immediately coast and disarm the motors.
The browser updater uses the Arduino firmware writer and Espressif boot validation.

For direct PlatformIO OTA, connect the computer to `Gladiator-Setup`, then run:

```powershell
pio run -e gladiator_ota -t upload
```

The OTA password is `GLADIATOR_OTA_PASSWORD` in `shared/secrets.h`; put the same value in `platformio_local.ini` (gitignored; copy `platformio_local.ini.example`). USB upload remains the default
environment and recovery path.

The build regenerates the application image without an appended SHA-256 trailer
to avoid an activation fault in this ESP32-S3 Arduino toolchain. The ESP image
checksum remains enabled, and authenticated PlatformIO OTA also verifies the
complete source MD5 before activation.

Normal 25/50/75/100 modes use a soft-start ramp. Overdrive immediately applies
100% PWM duty, which passes the available VBATT through the BTS7960; after the
normal 100% ramp completes, its steady-state electrical output is also full
duty.

The table below is from the original body. After the body change both trims
were re-measured on 2026-10-09 (`tools/tune_straight.py`, 50% power, BNO085 game
rotation vector, forward and reverse runs alternated): forward balance
d = -12.4, so 12% (was 22%); reverse balance d = +20.4, so 20% (was 14%). Run-to-run
noise is about +/-5 deg/s. Straight-line drive is trimmed in
both directions, measured on 2026-09-08 with
the BNO085 game rotation vector rather than estimated by eye. Commanding unequal
tracks bypasses the trim, so the raw asymmetry could be swept directly:

| Direction | Measured veer | Balance point | Constant | Result at 50% |
| --- | --- | ---: | ---: | --- |
| Forward | `0.580*d + 13.08` deg/s | `d = -22.5` | 22% | 39/61, +1.1 deg/s residual |
| Reverse | `0.645*d - 9.30` deg/s | `d = +14.4` | 14% | -43/-57, -0.3 deg/s residual |

`d` is left minus right. The signs differ only because both tracks invert in
reverse; in magnitudes the same track is held back either way. Untrimmed the
chassis veered about 13 deg/s forward and 8 deg/s in reverse.

The trim applies only when both tracks are commanded equal and non-zero in
normal modes; turning and Overdrive are untrimmed. Above roughly 78% the
opposite track saturates and the correction stops growing. The constants were
measured at one power level on carpet, so they assume the asymmetry scales with
commanded power. A 22% imbalance is large enough to be worth investigating
mechanically rather than only compensating for in firmware.

The outputs coast and disable on button release, DISARM, BLE disconnect, invalid
command, or 350 ms without a fresh command frame.

## Flight recorder

The S3 logs to flash on its own, with no cable, phone or Wi-Fi, and keeps logging across
resets and a dying battery. It uses the otherwise unused `spiffs` partition as a ring of
4 KB sectors, so the newest ~3.4 MB survive (hours of driving). Rows are CSV: `S` a
system snapshot every second (every 5 s once idle for a minute), `F` a fast row at 5 Hz
while the tracks move, `L` every link state change, `E` every log line. `#,cols,...` rows
name the columns. `S` carries battery volts/amps/minimum/peak, state and owner, motor
outputs, IMU yaw/roll/pitch, loop and heap figures, chip temperature, AP and BLE state,
the Gladiator Link counters (including the worst heartbeat gap and link-task stall in the
interval) and recorder health. Rows are buffered in RAM and flushed every 10 s, every 1 s
below the battery warning voltage, and at once on a battery state change.

Read it back with the S3 on USB (this resets the S3, which is fine after a run):

```powershell
python tools/bb_read.py COM3 run.csv
```

`blackbox` over USB serial shows the ring status; `bbclear` erases it (refused while
armed). An in-firmware serial dump was removed because it returned scrambled blocks.
Flash writes stall the chip for about 25 ms every 9 s; the recorder logs the worst write.

Pack protection is unchanged: below 3.30 V per cell the motors lock out, below 3.05 V
the radios shed. A run "to the end of the battery" ends at that lockout. The recorder
keeps running, but disconnect the pack then, since going below 3.0 V per cell damages it.
