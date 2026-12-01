# Body and mast wiring colours — Jim, November11

| Colours | Function | Qualification |
| --- | --- | --- |
| White / purple | C6 TX/RX and motor-driver controls | Signal group confirmed; individual lead mapping not inferred |
| Orange / yellow | 5V power feeds | Individual feed colour not assigned unless separately known |
| Grey / brown / black | Common GND leads | Individual lead colour not assigned unless separately known |
| Green | SCL | Shared I2C on body and mast |
| Blue | SDA | Shared I2C on body and mast |
| Local camera-to-screen signals | EXCEPTION to general signal colours | PurpleDC / greenMOSI / blueCS / whiteSCLK per verified November9 record; Jim reconfirmed exception November11 |
| Camera/screen power and GND | INCLUDED in general power/GND colours | Reset tie to CAM3V3 remains separately recorded |

White/purple are a confirmed signal group; no individual TX/RX or driver GPIO colour is guessed. Camera-to-screen signals are explicitly excluded; their power/GND leads follow the general scheme.
