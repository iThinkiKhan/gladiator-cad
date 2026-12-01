# Gladiator harness drawings — logical terminals

Each HTML drawing has a corresponding PNG, SVG and editable YAML source. Drawn terminal order is logical; use the questionnaire to establish physical contact views. No cable gauge, cut length, bend radius or motion clearance is implied.

| Drawing | What it records |
| --- | --- |
| [Masthead trunk](harness/Masthead_Harness.html) | Yellow5V, blackGND, greenSCL, blueSDA; Jim's V1-V4 handling view; lower power / upper I2C mast windows |
| [S3-C6 UART](harness/UART_Harness.html) | S3TX4 to C6RX17; C6TX16 to S3RX5; common GND |
| [CAM-TFT SPI](harness/Display_SPI_Harness.html) | PurpleGPIO2DC; greenGPIO13MOSI; blueGPIO15CS; whiteGPIO14SCLK |
| [TFT reset](harness/Display_Reset_Harness.html) | RES tied to CAM3V3; existing lead colour unrecorded |
| [Pan servo](harness/Pan_Servo_Harness.html) | GPIO10 PWM and dedicated5V/GND harness; rotor repair still pending |
| [Tilt servo](harness/Tilt_Servo_Harness.html) | GPIO13 PWM and dedicated5V/GND harness |
| [Left driver controls](harness/Left_Driver_Harness.html) | Both enables on the sameGPIO2 net; RPWM42/LPWM41;5V logic and VBATT motor supply domains recorded |
| [Right driver controls](harness/Right_Driver_Harness.html) | Separate R_EN16/L_EN11; RPWM17/LPWM12; Jim reports reverse fault repaired |

The [power-path drawing](Power_Path.png) records battery -> switch -> INA -> fuse -> distro, VBATT motor branches, and a buck path to5V. Exact buck/sense-header takeoff positions and fuse/buck ratings remain open. Full connections are in KiCad and the native spreadsheet; user answers are preserved in QUESTIONS_FOR_JIM.md.
