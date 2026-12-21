from lib import *
import body as b
def pv(pl, v): return tuple(pl.multVec(V(*v)))
def pd(pl, v): return tuple(pl.Rotation.multVec(V(*v)))
def joints():
    J = []; a = lambda *t: J.append(t); D = (0, 0, -1)
    for y in LUGS: a("Sponson_to_spine_Y%d" % y, "Spine", "M3", (6, y, 61.5), D, 16, 10.3, "LR")
    for x, y in ((-50, -4.5), (-5.5, -4.5)): a("Bay_lid", "Sponson", "M3", (x, y, 66.7), D, 6, 2.2, "LR")
    for y, h in ((CY-23.5, "Driver_Bar_Rear"), (CY+23.5, "Driver_Bar_Front")): a("Grille", h, "M3", (CX, y, 66.7), D, 6, 2.2, "LR")
    for sx in (-1, 1):
        for sy in (-1, 1):
            a("Driver_bar", "Sponson", "M3", (CX+sx*22.1, CY+sy*30.5, BT+6.5), D, 12, 6.5, "LR")
            a("Driver_board", None, "M3N", (CX+sx*19.75, CY+sy*19.75, BT+4.3), D, 10, 5.9, "LR")
            a("S3_board", "Sponson", "M3W", (SX+sx*20.05, SY+sy*32.05, 34.1), D, 6, 1.6, "L"); a("Power_tray", "Sponson", "M3", (SX+sx*20.05, SY+sy*32.05, 35), D, 6, 2.5, "R")
            a("Power_board", "Power_Tray", "M2", (SX+sx*17.25, SY+sy*27.125, 44.6), D, 5, 1.6, "R")
    for y in SKIRT_SCR: a("Skirt", "Sponson", "M3", (-60.4, y, 26), (1, 0, 0), 8, 1.8, "LR")
    for y in (DRIVE-9.2, DRIVE+9.2): a("Encoder_mount", "Sponson", "M3W", (-57.1, y, 26), (1, 0, 0), 8, 1.7, "LR")
    for n, pl in (("front", PF), ("rear", PR)):
        for u in (-20.5, 20.5): a("Sensor_pod_"+n, "Sponson", "M2", pv(pl, (u, 1, 1.2)), pd(pl, (0, 0, 1)), 5, 1.3, "LR")
    a("Battery_lid", "Spine", "M3C", (39.5, 4.5, TOP+3.6), D, 12, 6.6, "C")
    for x, y, t in b.FEET: a("Spine_to_deck", None, "M3N" if x != 10.6 else "M3", (x, y, 8), D, 12 if x != 10.6 else 14, 8 if x != 10.6 else None, "C")
    for x in (17.8, 61.2): a("Spine_to_deck_M2", None, "M2", (x, 111, 6.5), D, 6, None, "C")
    for x in (15.5, 63.5): a("Hub_foot", None, "M2", (x, 15.8, 5), D, 5, None, "C")
    a("Mast_cross_bolt", None, "M3N", (24, 113, 13), (1, 0, 0), 32, 29.8, "C")
    for x in (20.5, 58.5): a("Mast_lock_base", "Spine", "M3", (x, 122, HT+3.2), D, 8, 3.2, "C")
    for x in (20, 59): a("Hub_top", "Spine", "M3", (x, 4.5, 62.1), D, 8, 2.6, "C")
    for x, z in ((14, 52), (65, 52), (5.5, 14), (73.5, 14)): a("Rear_panel", "Spine", "M2", (x, -1.2, z), (0, 1, 0), 5, 1.2, "C")
    for x, z in ((14, 60.5), (65, 60.5), (5.5, 14), (73.5, 14)): a("Front_panel", "Spine", "M2", (x, 141.2, z), (0, -1, 0), 5, 1.2, "C")
    for z in (b.SWZ-9.8, b.SWZ+9.8): a("Switch_keeper", "Rear_Panel", "M2", (b.SWX, 8, z), (0, -1, 0), 5, 2.0, "C")
    for q in (-1, 1): a("Speaker", "Speaker_Box", "M2", (39.5+q*19.4, b.SPY+.2, b.SPZ), (0, 1, 0), 12, 8.4, "C")
    a("Mast_lock_screw", None, "M3N", (39.5, 141.5, HT+8.5), (0, -1, 0), 12, 6.9, "C")
    for q, z in ((-6, 240.2), (6, 252.8)): a("Tilt_axle", "Tilt_Yoke", "M2", (74.1, 113+q, z), (-1, 0, 0), 6, 1.6, "C")
    return J
def screw(k, seat, d, L):
    p, n = V(*seat), V(*d); r, hr, hh = (1.5, 2.8, 2.0) if k[:2] == "M3" else (1.0, 1.9, 1.5)
    if k == "M3C": hr, hh = 2.75, 3.0
    if k == "M3W": p = p-n*.5
    s = Part.makeCylinder(r, L, p, n).fuse(Part.makeCylinder(hr, hh, p-n*hh, n)).removeSplitter()
    return s.fuse(Part.makeCylinder(3.5, .5, p, n)).removeSplitter() if k == "M3W" else s
def insert(k, seat, d, off):
    p, n = V(*seat)+V(*d)*off, V(*d)
    if k == "M3N":
        w = Part.makePolygon([V(3.175*math.cos(math.radians(60*i)), 3.175*math.sin(math.radians(60*i)), 0) for i in range(7)]); q = Part.Face(w).extrude(V(0, 0, 2.4)).cut(cyl(1.5, 4, (0, 0, -1)))
        q.rotate(V(0, 0, 0), V(0, 0, 1), 30 if abs(n.y) > .5 else 0); q.Placement = A.Placement(p, A.Rotation(V(0, 0, 1), n)).multiply(q.Placement); return q
    ro, ri, l = (2.25, 1.5, 5.0) if k[:2] == "M3" else (1.5, 1.0, 3.0)
    return Part.makeCylinder(ro, l, p, n).cut(Part.makeCylinder(ri, l+1, p-n*.5, n))
