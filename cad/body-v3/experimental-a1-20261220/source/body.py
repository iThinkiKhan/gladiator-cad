# Printed body parts. Every function returns the LEFT part; right = turn(left), the same print.
from lib import *

# ---------------------------------------------------------------- sponson tub
OUT_XZ = [(-.2, 20), (-.2, 45.8), (1.8, 47.8), (1.8, HT), (-57.5, HT), (-61.5, 60.5), (-61.5, 40.9), (-58.6, 38), (-58.6, 20)]
IN_XZ = [(-2.2, 22.4), (-2.2, 46.6), (-.6, 48.2), (-.6, 66), (-52.6, 66), (-59.1, 59.5), (-59.1, 41.9), (-56.2, 39), (-56.2, 22.4)]
OUT_YZ = [(-4.5, 20), (145.5, 20), (166.5, 41), (166.5, 51.4), (153.4, HT), (-12.4, HT), (-25.5, 51.4), (-25.5, 41)]
IN_YZ = [(3.71, 22.4), (137.29, 22.4), (164.1, 49.21), (164.1, 50.4), (148.5, 66), (-7.5, 66), (-23.1, 50.4), (-23.1, 49.21)]
def tub_outer(): return prism_x(OUT_YZ, -63, 3).common(prism_y(OUT_XZ, -30, 175))
def lug(y, g=0.0):       # dovetail hook, 45 deg underside, so it prints without support
    p = prism_z([(-.1, y-6.5-g), (2, y-6.5-g), (10+g, y-8.7-g), (10+g, y+8.7+g), (2, y+6.5+g), (-.1, y+6.5+g)], 48, HT + (2 if g else 0))
    s0 = 51 - 1.4*g
    return p.cut(prism_y([(-1, 40), (-1, s0-2.8), (1.8, s0), (12, s0+10.2), (12, 40)], y-12, y+12))
def skirt_tab(y0, y1, g=0.0, x0=-58.9, x1=-56.0):
    v = 1.414*g
    a, b = x0+87.9, x1+87.9                                                                     # z = 29 at x = -58.9, 45 deg
    return prism_y([(x0, a-v), (x0, a+4.24+v), (x1, b+4.24+v), (x1, b-v)], y0-g, y1+g)
def sponson():
    o = tub_outer(); d = DRIVE
    s = o.cut(prism_x(IN_YZ, -61, 1).common(prism_y(IN_XZ, -30, 175)))
    add = []
    for sx in (-1, 1):
        for sy in (-1, 1): add.append(cyl(4.5, 11.5, (SX+sx*20.05, SY+sy*32.05, 21)))          # board posts, top 32.5
        for sy in (-1, 1): add.append(cyl(4.2, BT-21, (CX+sx*22.1, CY+sy*30.5, 21)))            # driver posts
    add.append(prism_y([(.4, 48.1), (.4, HT), (-10, HT), (-10, 58.5)], -13, .5))            # lid bosses, 45 deg undersides
    add.append(prism_y([(-59.5, 44), (-45.5, 58), (-45.5, HT), (-59.5, HT)], -13, .5))
    for y in SKIRT_SCR: add.append(box(-58.6, y-6, 21, -50.2, y+6, 30.5))
    for a, b in TABS: add.append(box(-58.6, a-2.4, 21, -54.2, b+2.4, 41))
    add.append(prism_y([(-57.5, 21), (-52.4, 21), (-52.4, 33), (-57.5, 38.1)], d-18, d+18))     # wall behind the encoder pocket
    add.append(box(-53, d-14.5, 21, -47.4, d+14.5, 31))
    for x, y in ((-8, 62), (-8, 98), (-52, 62)): add.append(box(x-2.5, y-4, 21, x+2.5, y+4, 28))  # cable-tie blocks
    s = s.fuse([q.common(o) for q in add] + [lug(y) for y in LUGS]).removeSplitter()
    c = []
    for y in LUGS: c += [cyl(M3C, 30, (6, y, 45)), cyl(3.3, 10, (6, y, 61.5))]
    for sx in (-1, 1):
        for sy in (-1, 1): c += [cyl(M3I, 7, (SX+sx*20.05, SY+sy*32.05, 26.0)), cyl(M3I, 7, (CX+sx*22.1, CY+sy*30.5, BT-6.5))]
    c += [cyl(M3I, 8, (-5.5, -4.5, 58.3)), cyl(M3I, 8, (-50, -4.5, 58.3))]
    for y in SKIRT_SCR: c.append(cyl(M3I, 7.8, (-59.6, y, 26), (1, 0, 0)))
    for a, b in TABS: c.append(skirt_tab(a, b, .3, -60, -55.6))
    c.append(prism_y([(-60, 19), (-55.4, 19), (-55.4, 33.4), (-60, 38.0)], d-15.7, d+15.7).cut(box(-61, 0, 37.9, -50, 200, 60)))
    for y in (d-9.2, d+9.2): c.append(cyl(M3I, 6.8, (-56, y, 26), (1, 0, 0)))
    c.append(cyl(2.8, 12, (-57, d, 26), (1, 0, 0)))                                             # sensor lead
    for k in range(6): c.append(box(-63, CY-15+k*5.6, 45, -58, CY-11+k*5.6, 57))                     # air in, level with the fins
    for a, b in ((20, 29), (112, 121)): c.append(box(-4, a, 28, 1, b, 43))                       # wires to the spine
    for x, y in ((-8, 62), (-8, 98), (-52, 62)): c.append(box(x-4, y-1.7, 23.4, x+4, y+1.7, 25.8))
    for pl in (PF, PR):
        c += [place(q, pl) for q in (box(-25.3, -10.1, -6, 25.3, 12.5, 2.5), box(-15.6, -8.2, -1, 15.6, 10.4, 22), cyl(M2I, 6, (-20.5, 1, 2.4)), cyl(M2I, 6, (20.5, 1, 2.4)))]
    return cut(s, c)

# ---------------------------------------------------------------- lids
def bay_lid():
    p = [box(-57.2, -10.2, HT, 1.6, 87.9, TOP), box(-52.8, 14, 61.9, -50.8, 76, HT+.1), box(-3.0, 14, 61.9, -1.0, 76, HT+.1), box(-29, 14, 62.2, -27, 70, HT+.1)]
    c = []
    for x, y in ((-50, -4.5), (-5.5, -4.5), (CX, CY-32)): c += [cyl(M3C, 9, (x, y, HT-3)), cyl(3.3, 3, (x, y, TOP-1.5))]
    c.append(box(-40, 86.9, HT-.1, -16, 88, HT+.0))
    return cut(fuse(p), c[:-1])
def grille():
    o = prism_x([(88.2, HT), (88.2, 66), (97.7, 75.5), (141.2, 75.5), (150.7, 66), (150.7, HT)], -57.2, 1.6)
    i = prism_x([(90, HT-.1), (98.7, 73.1), (140.2, 73.1), (148.9, HT-.1)], -54.8, -.8)
    s = o.cut(i); add = [cyl(5, 14, (CX, y, HT)).common(o) for y in (CY-23.5, CY+23.5)]
    for y in (91.5, 141):
        add += [box(-54.9, y, HT+.2, -52.6, y+5, 67), box(-53.9, y, 62.2, -52.6, y+5, 66), box(-2.1, y, 62.2, -.7, y+5, 67)]
    s = fuse([s] + add); c = []
    for y in (CY-23.5, CY+23.5): c += [cyl(M3C, 14, (CX, y, HT-1)), cyl(3.3, 12, (CX, y, 67.3))]
    for k in range(9): c.append(box(-52.4+k*5.6, CY-15, 72, -49+k*5.6, CY+15, 77))
    for k in range(6):
        for x in (-58, -2): c.append(box(x, CY-15+k*5.6, 67.2, x+5, CY-11.4+k*5.6, 71.8))
    return cut(s, c)
def driver_bar(front):
    """Holds the BTS7960 by its heatsink side only (measured: 39.5 mm holes, 32 mm heatsink, tails 1.5-1.7 tall). Bar built for +Y, turned for the rear."""
    z0, z1 = BT, BT+6.5
    b = prism_z([(-25.6, 16.6), (25.6, 16.6), (25.6, 34.5), (17.6, 34.5), (14, 28.5), (-14, 28.5), (-17.6, 34.5), (-25.6, 34.5)], z0, z1)
    p = [b, cyl(4.4, 64.2-z0, (0, 23.5, z0))]
    if not front: p += [cyl(4.4, 64.2-z0, (0, 32, z0)), box(-4.4, 23.5, z0, 4.4, 32, 64.2), box(-9, 26, z0, 9, 33.5, z1)]
    s = fuse(p); c = [box(-15.7, 10, z0-1, 15.7, 27, z0+2.6)]
    for x in (-19.75, 19.75): c += [cyl(M3C, 9, (x, 19.75, z0-1)), cyl(3.2, 5, (x, 19.75, z1-2.2))]
    for x in (-19.75, 19.75): c.append(box(x-3.2, 10, z1-2.2, x+3.2, 19.75, z1+1))
    for x in (-22.1, 22.1): c.append(cyl(M3C, 9, (x, 30.5, z0-1)))
    for y in ((23.5,) if front else (23.5, 32)): c.append(cyl(M3I, 7, (0, y, 57.7)))
    s = cut(s, c)
    if not front: s.rotate(V(0, 0, 0), V(0, 0, 1), 180)
    s.translate(V(CX, CY, 0)); return s

# ---------------------------------------------------------------- skirt and encoder
def skirt():
    d, i = DRIVE, IDLER
    p = prism_x([(-20, 41), (161, 41), (161, 28), (160, 4), (135, -30), (6, -30), (-19, 4), (-20, 28)], -62, -58.8)
    p = p.cut(prism_y([(-63, 42), (-63, 40.4), (-61.4, 40.4), (-58.0, 37.0), (-58.0, 43)], -40, 180))                        # 45 deg top edge under the sponson
    p = fuse([p] + [skirt_tab(a, b) for a, b in TABS] + [box(-59, y-1.5, -27, -56.8, y+1.5, 16) for y in (34, 52, 88)])
    c = [box(-60.1, d-16.2, -31, -58, d+16.2, 23), box(-60.1, d-15.9, 22, -58, d+15.9, 35), cyl(13, 4, (-60.4, i, AXZ), (1, 0, 0))]
    for y in SKIRT_SCR: c += [cyl(M3C, 9, (-64, y, 26), (1, 0, 0)), cyl(3.3, 3, (-63.4, y, 26), (1, 0, 0))]
    for y in (38.5, 70.5, 102.5): c.append(box(-63, y-.5, -31, -61.3, y+.5, 16))
    c.append(box(-63, -30, 15.5, -61.3, 171, 16.5))
    for y in (d, i): c.append(cyl(14.5, 3, (-64.3, y, AXZ), (1, 0, 0)).cut(cyl(13.5, 5, (-65, y, AXZ), (1, 0, 0))))
    return cut(p, c)
XB = -58.0                                             # back of the encoder board
def encoder_mount():     # flat on the wheel side (x -55.5), prints on that face
    d, z = DRIVE, AXZ
    p = fuse([box(-59.1, d-14.8, 21, -55.5, d+14.8, 30.5), prism_y([(-59.1, 30.4), (-55.5, 30.4), (-55.5, 31), (-59.1, 34.6)], d-14.8, d+14.8), box(-58, d-14, z-13.4, -55.5, d+14, 22),
              box(-59.1, d-14, z+10.1, -57.9, d+14, 22), box(-59.1, d-14, z-13.4, -57.9, d+14, z-10.1)])
    c = [box(XB-.1, d-11.7, z-11.65, XB+1.6, d+20, z+11.65), cyl(11.8, 3, (-57, d, z), (1, 0, 0))]
    for y in (d-9.2, d+9.2): c += [cyl(2.9, 9, (-60, y, 26), (1, 0, 0)), cyl(4.6, 2.1, (-59.2, y, 26), (1, 0, 0))]
    c += [cyl(2.4, 9, (-60, d, 26), (1, 0, 0)), box(-59.2, d-2.2, z+9, -57, d+2.2, 26)]
    return fuse([cut(p, c), box(-57, d+12.4, z-9, -56.2, d+13.4, z+9)])
def encoder_shim():
    d = DRIVE; return cut(box(-56, d-14, 21.2, -55.5, d+14, 30.4), [cyl(2.9, 5, (-58, y, 26), (1, 0, 0)) for y in (d-9.2, d+9.2)] + [cyl(2.8, 5, (-58, d, 26), (1, 0, 0))])
MAGX = XB + AS_TOT + .8                                # magnet face: 0.8 mm from the chip
def magnet_plug():
    d = DRIVE; p = cyl(5.75, 9.5, (MAGX, d, AXZ), (1, 0, 0))   # 1 mm shorter than the hole is deep, so it can go in further
    return cut(p, [cyl(2.15, 2.1, (MAGX-.1, d, AXZ), (1, 0, 0)), box(MAGX+3.2, d-.5, AXZ-9, MAGX+12, d+.5, AXZ+9), box(MAGX+3.2, d-9, AXZ-.5, MAGX+12, d+9, AXZ+.5), cyl(1.6, 12, (MAGX+3.2, d, AXZ), (1, 0, 0))])
def tool_plate():
    d = DRIVE; return cut(box(XB-.05, d-11.5, AXZ-11.5, XB+1.45, d+27, AXZ+11.5), [cyl(5.9, 4, (-60, d, AXZ), (1, 0, 0))])
def tool_pin():          # centers the mount on the 11.3 mm hub hole
    d = DRIVE; x0 = XB-.05
    return fuse([cyl(5.72, 14, (x0, d, AXZ), (1, 0, 0)), cyl(9, 6, (x0-6, d, AXZ), (1, 0, 0))])
def tool_push():         # pushes the magnet plug to the right depth: the shoulder stops on the plate
    d = DRIVE; x0 = XB-.05
    return fuse([cyl(5.6, MAGX-x0, (x0, d, AXZ), (1, 0, 0)), cyl(9, 5, (x0-5, d, AXZ), (1, 0, 0))])

# ---------------------------------------------------------------- floor-sensor pod (one 45 deg cassette, board slides in from the side)
def pod():
    ca, sa = math.cos(B_), math.sin(B_)
    def w(q, p): return (S_.y + q*ca - p*sa, S_.z - q*sa - p*ca)                                 # board coords -> (v, w); p = outward
    a, b = w(-8.8, -3.6), w(8.8, -3.6)
    body = prism_x([(a[0]-1.5, 2), (a[0]-1.5, a[1]), a, b, (b[0], 2)], -15.2, 15.2)
    fl = box(-25, -9.8, 0, 25, 12.2, 2.4)
    s = fuse([fl, body])
    slot = [box(-12.8, -6.7, 0, 20, 6.7, 1.95), box(-12.8, -5.5, 1.5, 20, 5.5, 6), box(-9, -5.5, -1.6, 9, 5.5, .5)]   # board, back opening, front recess
    win = cone(3.2, 3.2+14*math.tan(math.radians(18)), 14, (0, 0, 0), (0, 0, -1))
    c = [place(q, PB) for q in slot + [win]]
    for x in (-20.5, 20.5): c += [cyl(M2C, 5, (x, 1, -1)), cyl(2.3, 2, (x, 1, -.8))]
    s = cut(s, c)
    return fuse([s, place(box(13.2, -6.6, 1.35, 14.2, -3, 2.1), PB)])                            # small bump keeps the board in

# ---------------------------------------------------------------- spine
FEET = ((10.6, 8.7, 1.2), (11.9, 127, 1.8), (69.4, 9.4, 1.2), (68.1, 127, 1.4))    # slot center and half travel in X; the first one is cassette bolt A
def slot(x, y, t, r, z0, z1): return fuse([cyl(r, z1-z0, (x-t, y, z0)), cyl(r, z1-z0, (x+t, y, z0)), box(x-t, y-r, z0, x+t, y+r, z1)])
def spine():
    x, y = MAST; m = lambda s: s.mirror(V(39.5, 0, 0), V(1, 0, 0))
    rl = [box(2, 0, 2, 9, 140, HT)] + [box(2, q-9.8, 44, 14.5, q+9.8, HT) for q in LUGS]
    p = rl + [m(q) for q in rl] + [box(2, 0, 44, 77, 9, HT), box(2, 98.5, 56.5, 77, 140, HT), cyl(14.5, HT-2, (x, y, 2)), cyl(17, 18, (x, y, 2)), cone(17, 14.5, 2.5, (x, y, 20)), box(2, 109, 2, 77, 117, 9), cyl(7, 2, (x, y, .2))]
    for fx, fy, t in FEET:
        sg = 1 if fx < 39.5 else -1; w = 5.2 if fy < 50 else 5.6; e = fx+sg*(t+w); r = 9 if sg > 0 else 70
        foot = lambda z0, z1: fuse([slot(fx, fy, t, w, z0, z1), box(min(r-sg, fx), fy-w, z0, max(r-sg, fx), fy+w, z1)])
        p += [foot(2, 8), prism_y([(r-sg, 7.9), (e, 7.9), (r, 7.9+abs(e-r)), (r-sg, 7.9+abs(e-r))], fy-w, fy+w).common(foot(4, 24))]
    f = fuse(p); c = []
    for x0 in (1, 69.4): c.append(prism_x([(17.5, 1), (17.5, 37), (24.5, 44), (93, 44), (100, 37), (100, 1)], x0, x0+8.6))
    c += [cyl(10.2, 80, (x, y, 5.4)), box(-5, 20.4, 1, 84, 97, 22.4)]
    for fx, fy, t in FEET: c += [slot(fx, fy, t, M3C, -1, 13), slot(fx, fy, t, 3.8, 8, 88), box(fx-t-3.6, fy-M3C, 7.75, fx+t+3.6, fy+M3C, 8.1)]
    for px in (17.8, 61.2): c += [cyl(M2C, 12, (px, 111, 0)), cyl(2.4, 5, (px, 111, 6.5)), cyl(3.4, 12, (px, 111, 55))]
    c += [cyl(M3C, 90, (-5, y, 13), (1, 0, 0)), cyl(4, 29, (-5, y, 13), (1, 0, 0)), cyl(4, 29, (55, y, 13), (1, 0, 0))]
    c.append(box(53.7, y-2.9, 9.6, 58, y+2.9, 16.4))                                             # cross-bolt nut
    c.append(box(x-7, y+4, 22, x+7, y+20, 50))                                                    # mast wires out, forward
    for a, b in ((111, 121.2),): c += [box(1, a, 28, 10, b, 43), box(69, a, 28, 78, b, 43)]
    for q in LUGS:
        for f_ in (lambda s: s, m): c += [f_(lug(q, .2)), f_(cyl(3.6, 20, (6, q, 51.2))), f_(cyl(M3I, 8, (6, q, 45.1)))]
    for sx in (-19, 19): c.append(cyl(M3I, 8, (x+sx, 122, 58)))                                   # mast lock
    c += [cyl(M3I, 8, (39.5, 4.5, 58))]                                                           # battery lid
    for hx in (20, 59): c += [box(hx-7.2, -1, 59.5, hx+7.2, 10, 66), cyl(M3I, 7, (hx, 4.5, 53.2))]
    for px, pz in ((14, 52), (65, 52), (5.5, 14), (73.5, 14)): c.append(cyl(M2I, 5.2, (px, -.6, pz), (0, 1, 0)))
    for px, pz in ((14, 60.5), (65, 60.5), (5.5, 14), (73.5, 14)): c.append(cyl(M2I, 5.2, (px, 140.6, pz), (0, -1, 0)))
    for a in (19.7, 46.7): c.append(prism_x([(98, 64), (102.3, 59.7), (102.3, 59.3), (98, 59.3)], a, a+12.6))
    return cut(f, c)
def battery_lid():
    p = [box(2.2, .2, HT, 76.8, 98.2, TOP)] + [box(a, 26, 60.5, a+2, 92, HT+.1) for a in (16.5, 60.5)] + [box(16.5, b, 60.5, 62.5, b+2, HT+.1) for b in (45, 78)]
    for a in (20, 47): p.append(prism_x([(93, HT+.1), (98.2, HT+.1), (98.2, 63), (101.2, 60), (93, 60)], a, a+12))
    c = [cyl(M3C, 9, (39.5, 4.5, HT-2)), cyl(17.6, 9, (39.5, 113, HT-.5))]
    return cut(fuse(p), c)
def lid_knob():
    s = cyl(7.5, 7, (39.5, 4.5, TOP))
    c = [cyl(M3C, 12, (39.5, 4.5, TOP-1)), cyl(2.9, 4, (39.5, 4.5, TOP+3.6))]
    for k in range(10): a = math.radians(36*k); c.append(cyl(1.2, 9, (39.5+8.1*math.cos(a), 4.5+8.1*math.sin(a), TOP-1)))
    return cut(s, c)

# ---------------------------------------------------------------- mast twist lock
def mast_lock():
    x, y = MAST; z = HT
    s = fuse([cyl(17, 17, (x, y, z)), box(x-9, y+6, z, x+9, y+25, z+17), box(x-26, y+3, z, x+26, y+15, z+5), box(x-17, y-9, z, x+17, y+6, z+5)])
    return cut(s, [cyl(10.2, 40, (x, y, z-5)), box(x-4.1, y+5, z+3, x+4.1, y+17, z+14), cyl(M3C, 40, (x, y+1, z+8.5), (0, 1, 0)), box(x-2.95, y+19, z+5.6, x+2.95, y+21.9, z+30)] +
               [q for sx in (-19, 19) for q in (cyl(M3C, 20, (x+sx, y+9, z-5)), cyl(3.4, 20, (x+sx, y+9, z+3.2)))])
def lock_shoe():
    x, y = MAST; z = HT
    return prism_z([(x-3.9, y+16.5), (x+3.9, y+16.5), (x+3.9, y+10.3), (x+2, y+9.9), (x, y+8.0), (x-2, y+9.9), (x-3.9, y+10.3)], z+3.3, z+13.7)
def groove(z0, z1):
    x, y = MAST; return prism_z([(x-2.6, y+10.6), (x+2.6, y+10.6), (x, y+7.9)], z0, z1)

# ---------------------------------------------------------------- panels and board holders
SWX, SWZ = 56.5, 17.5
def rear_panel():
    p = [box(2.4, -2.4, 3, 76.6, -.05, 64.3), box(SWX-5.6, -.5, SWZ-13, SWX+5.6, 6.0, SWZ+13)]
    c = [box(SWX-3.6, -.4, SWZ-6.6, SWX+3.6, 9, SWZ+6.6), box(SWX-2.4, -4, SWZ-3.5, SWX+2.4, 1, SWZ+3.5), cyl(3.375, 9, (18, -4, 36), (0, 1, 0)), cyl(7, 2, (18, -.4, 36), (0, 1, 0))]
    for z in (SWZ-9.8, SWZ+9.8): c.append(cyl(M2I, 4.8, (SWX, 6.2, z), (0, -1, 0)))
    for x, z in ((14, 52), (65, 52), (5.5, 14), (73.5, 14)): c += [cyl(M2C, 6, (x, -4, z), (0, 1, 0)), cyl(2.3, 2, (x, -3.2, z), (0, 1, 0))]
    return cut(fuse(p), c)
def switch_keeper():
    return cut(box(SWX-5.6, 6.0, SWZ-13, SWX+5.6, 8.0, SWZ+13), [box(SWX-2, 5, SWZ-5.5, SWX+2, 9, SWZ+5.5)] + [cyl(M2C, 5, (SWX, 5, z), (0, 1, 0)) for z in (SWZ-9.8, SWZ+9.8)])
SPZ, SPY = 31.0, 134.0     # speaker 28 x 31 x 15 (measured): back face at y 134, 6.5 mm behind it for the mast wires
def front_panel():
    c = [box(39.5-14.6, 139, SPZ-16.1, 39.5+14.6, 143, SPZ+16.1)] + [cyl(M2C, 6, (39.5+s*19.4, 139, SPZ), (0, 1, 0)) for s in (-1, 1)]
    for x, z in ((14, 60.5), (65, 60.5), (5.5, 14), (73.5, 14)): c += [cyl(M2C, 6, (x, 139, z), (0, 1, 0)), cyl(2.3, 2, (x, 141.2, z), (0, 1, 0))]
    return cut(box(2.4, 140.05, 3, 76.6, 142.4, 64.3), c)
def speaker_box():       # prints face down; 45 deg sides
    def ring(h, w, y): return Part.makePolygon([V(39.5-w, y, SPZ-h), V(39.5+w, y, SPZ-h), V(39.5+w, y, SPZ+h), V(39.5-w, y, SPZ+h), V(39.5-w, y, SPZ-h)])
    y0, y1 = 142.45, 151.0; k = y1-y0
    s = Part.makeLoft([ring(17.5+k, 17+k, y0), ring(17.5, 17, y1)], True)
    s = s.common(box(39.5-16.2-k, 100, SPZ-16.7-k, 39.5+16.2+k, 200, SPZ+16.7+k))
    c = [box(39.5-14.4, 142, SPZ-15.9, 39.5+14.4, SPY+15.1, SPZ+15.9)] + [cyl(M2I, 4.9, (39.5+q*19.4, 142, SPZ), (0, 1, 0)) for q in (-1, 1)]
    for i in range(6):
        for j in range(6): c.append(cyl(1.5, 6, (39.5+(i-2.5)*4.4, 148, SPZ+(j-2.5)*4.6), (0, 1, 0)))
    return cut(s, c)
def speaker_strap():     # U strap behind the speaker; its two M2 screws hold strap, speaker, panel and box together
    p = [box(39.5-23, SPY-2.2, SPZ-4, 39.5+23, SPY-.1, SPZ+4)] + [box(39.5+q*19.2-3.8, SPY-.2, SPZ-4, 39.5+q*19.2+3.8, 140.0, SPZ+4) for q in (-1, 1)]
    return cut(fuse(p), [q_ for q in (-1, 1) for q_ in (cyl(M2C, 12, (39.5+q*19.4, SPY-3, SPZ), (0, 1, 0)), cyl(2.3, 3.2, (39.5+q*19.4, SPY-3, SPZ), (0, 1, 0)))])
def foot_check():        # print this first: 1.05 mm plate with the spine's real footprint on the deck
    x, y = MAST
    p = [box(2, 0, 2, 9, 140, 3.05), box(70, 0, 2, 77, 140, 3.05), box(2, 0, 2, 77, 20, 3.05), box(2, 98, 2, 77, 140, 3.05)] + [slot(a, b, t, 5.2, 2, 3.05) for a, b, t in FEET]
    c = [slot(a, b, t, M3C, 1, 5) for a, b, t in FEET] + [cyl(10.2, 5, (x, y, 1)), cyl(5, 5, (50.7, 131.7, 1)), box(-5, 20.4, 1, 84, 97, 5), box(20, 4, 1, 59, 11, 5)]
    c += [cyl(M2C, 5, (a, b, 1)) for a, b in ((17.8, 111), (61.2, 111), (15.5, 15.8), (63.5, 15.8))]
    q = cut(fuse(p), c); return fuse([q, box(2, 18, 2, 3.9, 100, 3.05), box(75.1, 18, 2, 77, 100, 3.05)])
def hub_foot():
    s = fuse([box(11.2, 12.4, 2, 67.8, 20.2, 5), box(20, 17.2, 2, 59, 20.5, 21.7), box(20, 17.0, 21.5, 59, 18.8, 24), box(20, 20.6, 21.7, 59, 22.2, 24), prism_x([(20.4, 20.4), (20.4, 21.9), (21.0, 21.9)], 20, 59)])
    s = s.cut(box(0, 20.95, 0, 80, 40, 21.6))
    return cut(s, [cyl(M2C, 6, (x, 15.8, 0)) for x in (15.5, 63.5)] + [slot(fx, fy, t, 5.55, 1, 6) for fx, fy, t in (FEET[0], FEET[2])] + [box(19, 18.75, 21.65, 60, 20.65, 25)])
def hub_top():
    p = [box(15.2, 9.3, 59.2, 63.8, 22.3, 62.1), box(15.2, 20.65, 56.8, 63.8, 22.3, 59.4)] + [box(a, 17.0, 56.8, a+9, 18.75, 59.4) for a in (15.2, 54.8)] + [box(h-6.8, .6, 59.6, h+6.8, 9.5, 62.1) for h in (20, 59)]
    return cut(fuse(p), [cyl(M3C, 6, (h, 4.5, 58)) for h in (20, 59)] + [box(28, 8, 58, 51, 15.5, 63)])
def power_tray():
    p = [box(SX-24, SY-37, 32.5, SX+24, SY+37, 35)] + [cyl(3.1, 8.2, (SX+sx*17.25, SY+sy*27.125, 34.8)) for sx in (-1, 1) for sy in (-1, 1)]
    c = [cyl(M3C, 6, (SX+sx*20.05, SY+sy*32.05, 30)) for sx in (-1, 1) for sy in (-1, 1)] + [cyl(M2I, 5, (SX+sx*17.25, SY+sy*27.125, 38.5)) for sx in (-1, 1) for sy in (-1, 1)]
    c += [cyl(3.2, 9, (SX+sx*20.05, SY+sy*32.05, 35)) for sx in (-1, 1) for sy in (-1, 1)]
    c += [box(SX-11, SY-20+k*14, 30, SX+11, SY-9+k*14, 40) for k in range(3)]
    return cut(fuse(p), c)
