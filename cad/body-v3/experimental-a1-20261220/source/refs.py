# Everything that is not a new printed body part: boards (measured sizes), tracks, unchanged parts, mast changes, screws.
from lib import *
import body as b

def track():             # left side: belt 45 wide x 28.5 outer radius (width estimated), drive wheel, idler
    d, i = DRIVE, IDLER; r = R_TRK-2; y0, y1 = min(d, i), max(d, i); X0, X1 = -51, -6
    def stad(rr, a, e): return fuse([box(a, y0, AXZ-rr, e, y1, AXZ+rr), cyl(rr, e-a, (a, y0, AXZ), (1, 0, 0)), cyl(rr, e-a, (a, y1, AXZ), (1, 0, 0))])
    belt = stad(r, X0, X1).cut(stad(r-2.2, X0-1, X1+1)); L = y1-y0; per = 2*L+2*math.pi*r; n = 46; cl = []
    for k in range(n):
        s = k*per/n
        if s < L: p, a = (y0+s, AXZ+r), 0
        elif s < L+math.pi*r: t = (s-L)/r; p, a = (y1+r*math.sin(t), AXZ+r*math.cos(t)), -t
        elif s < 2*L+math.pi*r: p, a = (y1-(s-L-math.pi*r), AXZ-r), math.pi
        else: t = (s-2*L-math.pi*r)/r; p, a = (y0-r*math.sin(t), AXZ-r*math.cos(t)), math.pi-t
        c = box(X0, -1.3, 0, X1, 1.3, 2.0); c.rotate(V(0, 0, 0), V(1, 0, 0), math.degrees(a)); c.translate(V(0, p[0], p[1])); cl.append(c)
    dw = [cyl(24, 3.5, (-53, d, AXZ), (1, 0, 0)).cut(cyl(18.5, 5, (-54, d, AXZ), (1, 0, 0))), cyl(11.125, 17, (-53, d, AXZ), (1, 0, 0)).cut(cyl(5.65, 10.6, (-53, d, AXZ), (1, 0, 0)))]
    for k in range(9):
        q = box(-52.5, -2.65, 10.5, -50, 2.65, 19.5); q.rotate(V(0, 0, 0), V(1, 0, 0), k*40); q.translate(V(0, d, AXZ)); dw.append(q)
    for k in range(19):
        q = box(-52.5, -1.7, 23.5, -50, 1.7, 27.2); q.rotate(V(0, 0, 0), V(1, 0, 0), k*360/19); q.translate(V(0, d, AXZ)); dw.append(q)
    iw = [cyl(24, 4, (-52.5, i, AXZ), (1, 0, 0)).cut(cyl(5, 6, (-53, i, AXZ), (1, 0, 0))), cyl(5, 3, (-49.5, i, AXZ), (1, 0, 0))]
    return comp([belt]+cl), comp(dw), comp(iw)
def s3():
    x, y, z = SX-24, SY-37, 32.5
    pcb = cut(box(x, y, z, x+48, y+74, z+1.6), [cyl(2.3, 4, (SX+a*20.05, SY+c*32.05, z-1)) for a in (-1, 1) for c in (-1, 1)])
    p = [pcb, box(x+10, y+6, z+9, x+38, y+64, z+10.6), box(x+14, y+44, z+10.6, x+34, y+64, z+14), box(x+2, y+10, z+1.6, x+9, y+64, z+12), box(x+39, y+10, z+1.6, x+46, y+64, z+12), box(x+14, y+2, z+10.6, x+22, y+10, z+14), box(x+26, y+2, z+10.6, x+34, y+10, z+14)]
    plug = comp([box(x+2, y+10, z+12, x+9, y+64, z+28.3), box(x+39, y+10, z+12, x+46, y+64, z+28.3)])
    return comp(p), plug
def power_board():
    x, y, z = SX-20, SY-30, 43.0
    pcb = cut(box(x, y, z, x+40, y+60, z+1.6), [cyl(1.0, 4, (SX+a*17.25, SY+c*27.125, z-1)) for a in (-1, 1) for c in (-1, 1)])
    return comp([pcb]+[box(x+6, y+8+k*11, z+1.6, x+14, y+17+k*11, z+12) for k in range(4)]+[box(x+26, y+8+k*11, z+1.6, x+34, y+17+k*11, z+12) for k in range(4)]+[cyl(4.5, 14.4, (x+20, y+14, z+1.6)), cyl(4.5, 14.4, (x+20, y+34, z+1.6))])
def driver():            # measured: 49.5 x 51, holes 39.5, heatsink 32 across and 28 tall, parts 13. Heatsink runs the full 49.5 (photo).
    pcb = cut(box(CX-24.75, CY-25.5, ZB, CX+24.75, CY+25.5, ZB+1.6), [cyl(1.5, 4, (CX+a*19.75, CY+c*19.75, ZB-1)) for a in (-1, 1) for c in (-1, 1)])
    comps = [pcb, box(CX-13.6, CY-25.5, ZB-13, CX+13.6, CY-16.5, ZB), box(CX-10, CY+17.5, ZB-8.5, CX+10, CY+22.5, ZB), cyl(5, 12, (CX+8, CY, ZB), (0, 0, -1)), cyl(5, 12, (CX-8, CY, ZB), (0, 0, -1))]
    sink = box(CX-24.75, CY-16, BT, CX+24.75, CY+16, BT+3).fuse([box(CX-24.75+k*6.9, CY-16, BT+2, CX-23.55+k*6.9, CY+16, BT+28) for k in range(8)]).removeSplitter()
    return comp(comps), sink
def hub():
    y0, z0 = 18.9, 21.75
    return comp([box(9.8, y0, z0, 69.8, y0+1.6, z0+36.8), box(14, y0-9.4, z0+12, 35, y0, z0+29.8), box(38, y0-7.4, z0+8, 53, y0, z0+34), box(58, y0-7, z0+3, 64, y0, z0+33)])
def switch():
    x, z = b.SWX, b.SWZ; y = -.4
    return comp([box(x-3.4, y, z-6.35, x+3.4, y+6.37, z+6.35), box(x-2, y-5, z-.2, x+2, y, z+2.8)]+[box(x-.4, y+6.37, z-3.4+k*3, x+.4, y+10.07, z-2.6+k*3) for k in range(3)])
def antenna():
    return fuse([cyl(3.15, 13, (18, 7, 36), (0, -1, 0)), cyl(4.6, 2.2, (18, -2.4, 36), (0, -1, 0)), cyl(4.6, 14, (18, -13, 31)), cyl(4.6, 95, (18, -13, 45)), cyl(3.8, 10, (18, -4, 36), (0, -1, 0))])
def as5600():
    d = DRIVE; h = [cyl(1.6, 4, (-59, d+a*8.6, AXZ+c*8.6), (1, 0, 0)) for a in (-1, 1) for c in (-1, 1)]
    return comp([cut(box(b.XB, d-11.5, AXZ-11.5, b.XB+AS_PCB, d+11.5, AXZ+11.5), h), box(b.XB+AS_PCB, d-2.5, AXZ-3, b.XB+AS_TOT, d+2.5, AXZ+3)])
def magnet(): return cyl(2, 2, (b.MAGX, DRIVE, AXZ), (1, 0, 0))
def tof_board(): return comp([box(-12.5, -6.5, 0, 12.5, 6.5, 1.6), box(-2.5, -1.5, -1, 2.5, 1.5, 0), box(-6, -2, 1.6, 6, 2, 6)])
def beam():
    h = 13.5; c = cone(1.0, 1.0+330*math.tan(math.radians(h)), 330, (0, 0, -1), (0, 0, -1)); return c

# ---- mast changes (from the concept H study, real current parts) ----
def mast_changes():
    x, y = MAST; R = {}
    ped, yoke, neck, recv = [brep(n) for n in ("Pan_Raised_Pedestal", "Tilt_Yoke", "Neck_Main", "GH44_Tilt_Receiver")]
    holes = [cyl(5.0, 30, (x+sx*13.3, y+sy*13.3, 180.0)) for sx in (1, -1) for sy in (1, -1)]
    R["Pedestal"] = cut(ped, holes); yk = cut(yoke, holes)
    def rz(s): s = s.copy(); s.rotate(V(0, 0, 0), V(0, 0, 1), 225); s.translate(V(x, y, 0)); return s
    def prz(pts, w): return Part.Face(Part.makePolygon([V(r, -w/2, z) for r, z in pts]+[V(pts[0][0], -w/2, pts[0][1])])).extrude(V(0, w, 0))
    R["Mast_Tube"] = cut(brep("Mast_Tube_v2"), [rz(prz([(11, 111), (11, 96), (9, 93.5), (4, 88.5), (4, 104)], 9.5)), b.groove(HT+1, HT+16)])
    ribs = [rz(prz([(12, 112.5), (20.5, 112.5), (20.5, 132), (12, 132)], 2.4).translated(V(0, s*6.2, 0))) for s in (1, -1)]
    R["Neck"] = fuse([neck]+[r.cut(cyl(10.25, 80, (x, y, 100))) for r in ribs])
    zt, X0 = 247.5, 72.5; sc = [(-6, 240.2), (6, 252.8)]
    R["Tilt_Yoke"] = cut(yk.fuse(cyl(5, 6, (66.5, y, zt), (1, 0, 0))), [cyl(4.15, 12, (64, y, zt), (1, 0, 0))]+[cyl(M2I, 5, (X0-5, y+a, z), (1, 0, 0)) for a, z in sc])
    R["Tilt_Receiver"] = recv.fuse(cyl(7, 6.5, (60, y, zt), (1, 0, 0))).cut(cyl(4.15, 12, (58, y, zt), (1, 0, 0)))
    R["Tilt_Axle"] = cut(fuse([box(X0, y-9, 236.6, X0+3, y+9, 255.4), cyl(4.0, 13, (X0-12.5, y, zt), (1, 0, 0))]), [cyl(M2C, 8, (X0-2, y+a, z), (1, 0, 0)) for a, z in sc]+[cyl(2.3, 3, (X0+1.6, y+a, z), (1, 0, 0)) for a, z in sc])
    return R

# ---- screws, inserts, nuts: (name, host part, kind, seat, direction, length, insert start distance from seat or None, side) ----
def pv(pl, v): return tuple(pl.multVec(V(*v)))
def pd(pl, v): return tuple(pl.Rotation.multVec(V(*v)))
def joints():
    J = []; a = lambda *t: J.append(t); D = (0, 0, -1)
    for y in LUGS: a("Sponson_to_spine_Y%d" % y, "Spine", "M3", (6, y, 61.5), D, 16, 10.3, "LR")
    for x, y in ((-50, -4.5), (-5.5, -4.5)): a("Bay_lid", "Sponson", "M3", (x, y, 66), D, 6, 1.5, "LR")
    a("Bay_lid_front", "Driver_Bar_Rear", "M3", (CX, CY-32, 66), D, 6, 1.8, "LR")
    for y, h in ((CY-23.5, "Driver_Bar_Rear"), (CY+23.5, "Driver_Bar_Front")): a("Grille", h, "M3", (CX, y, 67.3), D, 8, 3.1, "LR")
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
