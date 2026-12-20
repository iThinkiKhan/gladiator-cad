# Drive-wheel encoder: measurements and direction

Measured by Jim with calipers, 2026-12-20. Photos are in `diagnostics/drive-encoder-20261220/`
(`drive-wheel-front.jpg`, `as5600-behind-wheel.jpg`).

| Drive wheel (sprocket) | mm |
| --- | --- |
| Hub depth to the screw | 10.6 |
| Hub hole, inside edge to inside edge | 11.3 |
| Centre hub outside diameter | 22.25 |
| Spoke width at its narrowest, just outside the centre hub | 5.3 |

Jim's words: "I want to avoid the arm, or incorporate it into the sponsons. I still prefer fitting the
encoder behind the wheel, but i understand it may not work. If we cant do it, we may need to halt work
and design the next body style with sponsons in mind."

## Still to measure

- Gap from the back face of the inner sprocket flange to the motor or its bracket, on both drive wheels.
- Diameter of the motor shaft or hub in that gap, and whether anything there turns with the wheel.

## Constraints

- The encoders go on the two drive wheels (left front, right rear), not the idlers: the idler axle does not turn.
- AS5600 board: 23 x 23 mm, 3.1 mm thick, magnet 4 x 2 mm. The chip is meant to face a magnet centred on
  the axis of rotation. The board does not fit the 11.3 mm hub hole; the magnet does.
- Behind the wheel the motor shaft occupies that centre, so an AS5600 cannot be used there in its normal way.
