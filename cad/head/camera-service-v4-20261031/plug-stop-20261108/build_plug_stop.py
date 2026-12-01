"""Side-entry plug stop for pre-made Dupont wires (2026-11-08).
Jim: "the clips dont work for fully assembled duponts" -> "pre made wires".
The v4 clip is a sleeve that slides over the plugs from behind. This part is the REAR COMB of that clip plus two
short end walls, nothing else, so it goes on AFTER the plugs are seated and the wires are attached:
it moves toward the wall (outward) from the board-centre side, each wire entering its lane mouth.
It is a subset of the v4 clip, so every v4 clearance still holds; the 5 tray pads are unchanged (0.4 mm behind).
Run on cad-lab:  QT_QPA_PLATFORM=offscreen freecadcmd -c "exec(open(\"<this file>\").read())"
"""
import json, math
from pathlib import Path
ROOT = Path("/home/buralien/projects/gladiator-cad")
V4 = ROOT / "cad/head/camera-service-v4-20261031"
OUT = V4 / "plug-stop-20261108"
(OUT / "stl").mkdir(parents=True, exist_ok=True)
src = (V4 / "generated-build.py").read_text()
# keep the v4 folder untouched: send every output of the base build into the scratch folder
src = src.replace("OUT = ROOT / \x27cad/head/camera-service-v4-20261031\x27", "OUT = ROOT / \x27cad/head/camera-service-v4-20261031/plug-stop-20261108/_base\x27", 1)
assert "plug-stop-20261108/_base" in src
ns = {"__name__": "__plugstop__"}
exec(compile(src, str(OUT / "generated-build-copy.py"), "exec"), ns)
import FreeCAD as A, Part
g = lambda n: ns[n]
lbox, xs, mesh = g("lbox"), g("xs"), g("mesh")
ROWS, PIN_Z, HOUS = g("ROWS"), g("PIN_Z"), g("HOUS")
Y_DEND, Y_CLB, CL_Z0, CL_Z1 = g("Y_DEND"), g("Y_CLB"), g("CL_Z0"), g("CL_Z1")
CL_OUT, CL_END_OUT, CL_IN, TOOTH, SPINE_IN = g("CL_OUT"), g("CL_END_OUT"), g("CL_IN"), g("TOOTH"), g("SPINE_IN")
tray, lid, board_comp, dups, wire_shapes, shifts = g("tray"), g("lid"), g("board_comp"), g("dups"), g("wire_shapes"), g("shifts")
bs_cmp, clips_v4 = Part.makeCompound(g("backstops")), g("clips")
WALL_H = 6.0                      # end walls reach 6 mm up the plug sides (plug is 14 mm long)
ZC = (PIN_Z[0] + PIN_Z[7]) / 2.0
BLOCK = (PIN_Z[0] - PIN_Z[7]) + 2 * HOUS   # modelled plug block length (20.38)

def stop(px, so, inner_len):
    c = lbox(*xs(px, so, -(HOUS + CL_END_OUT), HOUS + CL_IN), Y_DEND, Y_CLB, CL_Z0, CL_Z1)               # comb plate
    for z0, z1 in ((CL_Z0, ZC - inner_len / 2), (ZC + inner_len / 2, CL_Z1)):                              # end walls
        c = c.fuse(lbox(*xs(px, so, -(HOUS + CL_END_OUT), HOUS + CL_IN), Y_DEND - WALL_H, Y_DEND, z0, z1))
    hw = (2.54 - TOOTH) / 2
    for pz in PIN_Z:                                                                                        # lanes, open outward
        c = c.cut(lbox(*xs(px, so, -(HOUS + CL_OUT) - .2, SPINE_IN), Y_DEND - .05, Y_CLB + .1, pz - hw, pz + hw))
    c = c.removeSplitter()
    assert c.isValid() and len(c.Solids) == 1
    return c

VARIANTS = [("A_tight", 20.32), ("B_as_v4", 20.43), ("C_loose", 20.58)]
rep = {"variants": {}, "notes": "inner_len = clear length between the two end walls; plug block is 8 x 2.54 = 20.32"}
# main part (variant B) checks, both rows
parts = [stop(px, so, 20.43) for px, so in ROWS]
cmp_ = Part.makeCompound(parts)
rep["volume_mm3_each"] = round(parts[0].Volume, 1)
rep["subset_of_v4_clip_mm3_missing"] = [round(p.Volume - p.common(c4).Volume, 6) for p, c4 in zip(parts, clips_v4)]
rep["vs_board_mm3"] = cmp_.common(board_comp).Volume
rep["vs_plugs_mm3"] = max(cmp_.common(d).Volume for d in dups)
rep["vs_wires_mm3"] = max(cmp_.common(w).Volume for w in wire_shapes)
rep["vs_pads_mm3"] = cmp_.common(bs_cmp).Volume
rep["rear_to_pads_mm"] = round(cmp_.distToShape(bs_cmp)[0], 3)
rep["to_tray_min_mm"] = round(cmp_.distToShape(tray)[0], 3)
rep["to_cover_min_mm"] = round(cmp_.distToShape(lid)[0], 3)
hit = []
for sh in shifts:
    q = cmp_.copy(); q.translate(sh); hit.append(max(q.common(tray).Volume, q.common(lid).Volume))
rep["vs_tray_cover_with_0.4_play_mm3"] = max(hit)
# fit on the wires: each wire (1.4 box) must sit in a lane with clearance both sides in z
rep["lane_clear_each_side_of_1.4_wire_mm"] = round((2.54 - TOOTH - 1.4) / 2, 3)
# side-entry path: from 12 mm on the board-centre side, moving outward in 0.5 mm steps, must touch nothing
path_hit = 0.0
for (px, so), p in zip(ROWS, parts):
    for k in range(0, 25):
        q = p.copy(); q.translate(A.Vector(-so * (12.0 - 0.5 * k), 0, 0))
        for obj in [tray] + dups + wire_shapes + [board_comp]:
            path_hit = max(path_hit, q.common(obj).Volume)
rep["side_entry_path_hits_mm3"] = path_hit
# STLs: rear (comb) face on the bed, end walls up. Both rows are the same part (row 2 is row 1 turned 180 deg about z).
def to_bed(p, flip):
    c = p.copy(); c.rotate(A.Vector(0, 0, 0), A.Vector(1, 0, 0), -90)
    if flip: c.rotate(c.BoundBox.Center, A.Vector(0, 0, 1), 180)
    bb = c.BoundBox; c.translate(A.Vector(-bb.XMin, -bb.YMin, -bb.ZMin)); return c
for name, L in VARIANTS:
    a, b = stop(*ROWS[0], L), stop(*ROWS[1], L)
    ca, cb = to_bed(a, False), to_bed(b, True)
    same = abs(ca.common(cb).Volume - ca.Volume) < 0.01 and abs(ca.Volume - cb.Volume) < 0.01
    assert same, "rows are not the same part: " + name
    mesh(ca).write(str(OUT / "stl" / ("Plug_Stop_%s.stl" % name)))
    bb = ca.BoundBox
    rep["variants"][name] = {"inner_len": L, "bbox": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)], "rows_identical": same}
(OUT / "validation.json").write_text(json.dumps(rep, indent=1, default=str))
print("PLUGSTOP_REPORT", json.dumps(rep, default=str), flush=True)
