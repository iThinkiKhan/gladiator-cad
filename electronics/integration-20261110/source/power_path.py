"""Draw the confirmed functional chain while displaying the two unlocated VBATT taps."""
from pathlib import Path
import subprocess
O=Path(__file__).resolve().parents[1]
dot='''digraph Power {
 graph [rankdir=LR, bgcolor="white", pad=0.25, label="Gladiator power path - Jim report 2026-11-10", labelloc=t, fontname="DejaVu Sans"];
 node [shape=box, style="rounded,filled", fillcolor="#edf1f5", fontname="DejaVu Sans", fontsize=11];
 edge [fontname="DejaVu Sans", fontsize=10];
 battery [label="Battery\nVBATT_RAW"]; sw [label="Switch\ncontacts not mapped"]; ina [label="INA226\nseries shunt"]; fuse [label="Fuse\nrating / holder TBD"]; distro [label="Distribution\nVBATT_FUSED"]; motors [label="Left / right BTS7960\nVBATT motor feeds"];
 battery -> sw -> ina -> fuse -> distro -> motors [color="#c33b31", penwidth=2];
 tap [label="VBATT buck branch\nexact takeoff TBD", fillcolor="#fff1d4"]; buck [label="Buck\nVBATT to 5V\nmodel / current rating TBD"]; five [label="5V power distribution\nS3 / C6 / INA logic / BTS logic\nmast accessories / servos", fillcolor="#fff0b8"];
 distro -> tap [style=dashed, label="VBATT domain; do not infer\nexact fuse/shunt coverage", arrowhead=none];
 tap -> buck [color="#c33b31"]; buck -> five [color="#c99b12", penwidth=2, label="5V_REGULATED"];
 sense [label="Monitoring VBATT header\nactual tap TBD", fillcolor="#fff1d4"]; bus [label="INA BUS_SENSE / SENSE_RETURN\nferrules adapted to jumper leads"];
 sense -> bus [label="VBATT + GND", style=dashed];
 gnd [label="Common GND", fillcolor="#d8dde2"]; gnd -> bus [color="#454545"];
 note [shape=note, label="Functional diagram, not terminal pin order.\nBuck tap and sense-header location remain unassigned.\n5V supply answer does not establish I2C logic voltage.\nKnown CAM3V3 / TFT reset record retained.", fillcolor="#ffffff"];
}
'''
(O/'Power_Path.dot').write_text(dot)
for ext in ['svg','png']:subprocess.run(['dot','-T'+ext,str(O/'Power_Path.dot'),'-o',str(O/('Power_Path.'+ext))],check=True)
