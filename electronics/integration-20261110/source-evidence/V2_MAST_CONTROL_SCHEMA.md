# V2 mast control schema

Locked by Jim on November 9, 2026. This is the canonical V2 hardware/direction/pulse contract for future unified controls. The matching machine-readable record is `v2-mast-control.json`. Locking this contract does not enable motion or complete angular calibration.

| Axis | GPIO | First selected limit | Neutral | Second selected limit | Direction |
| --- | --- | --- | --- | --- | --- |
| Pan | 10 | Right: 500 µs | 1500 µs | Left: 2000 µs | Lower pulses turn right; higher pulses turn left, with the mast treated as the front reference |
| Tilt | 13 | Down: 1150 µs | 1450 µs | Up: 1450 µs | Lower pulses tilt down; 1450 is the present practical upward limit |

The tilt servo struggles to lift above 1450 µs in the current assembly. Jim accepts the present range. Neutral is deliberately at the upward limit; do not invent extra upward travel or replace these values with generic symmetric limits.

Pan can mechanically rotate through a full turn without a physical stop. Its selected control limits are not mechanical end stops. Wires through the mast require software travel stops and tracking of accumulated rotation. Continuous rotation, modulo-angle wraparound and an automatically chosen full-turn shortcut are prohibited until a measured cable-safe envelope and a valid reference exist. A reconnect or reset must not assume the mast returned to neutral.

The pan belt currently slips excessively. Rotor/ring/pedestal retention is also unresolved; Jim is reprinting the rotor and retaining ring. Servo pulses are therefore command anchors, not proof of actual mast angle. Do not sign off angular calibration, positioning accuracy, cable protection or field readiness from this record. Re-reference and verify the mapping and cable envelope after mechanical repair. Existing nominal gearing must be rechecked rather than used to invent degree endpoints.

The chassis IMU is not mast position feedback. Head-angle limits, shaft-angle mapping, cable-safe accumulated travel and a verified reference remain separate measured inputs. Right and left pulse spans differ; do not assume symmetric pulse offsets or a symmetric angle map.

Assistant-issued motor or servo movement requires Jim's explicit permission. Saving these measurements, reading diagnostics, or opening a page must not enable outputs, center the mast, start a test, jog, scan, or begin a routine. Jim's manual tests are recorded separately from assistant permissions. S3 remains the authority for motion/output safety; C6 and future unified controls must honor its limits and ownership checks.

This record supersedes older V1/event pulse anchors, including pan-neutral 1200 and the former left/high 2575 value. It also supersedes tilt-neutral 1500 and tilt-high 1500/1800. It does not authorize reflashing or applying guessed angular values.
