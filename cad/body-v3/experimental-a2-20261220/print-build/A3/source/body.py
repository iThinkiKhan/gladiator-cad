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
def driver_bar(front):
    """Holds the BTS7960 by its heatsink side only (measured: 39.5 mm holes, 32 mm heatsink, tails 1.5-1.7 tall). Bar built for +Y, turned for the rear."""
    z0, z1 = BT, BT+6.5
    b = prism_z([(-25.6, 16.6), (25.6, 16.6), (25.6, 34.5), (17.6, 34.5), (14, 28.5), (-14, 28.5), (-17.6, 34.5), (-25.6, 34.5)], z0, z1)
    p = [b, cyl(4.4, HT-z0, (0, 23.5, z0))]
    # A2 uses one common clamp.
    # Two sloped webs support the cover post and leave the PCB screw sockets open.
    p += [prism_y([(CX0, z1-.5), (CX0, 60), (sg*14.5, z1-.5)], 22.1, 24.9)
          for sg in (-1,1) for CX0 in (sg*3.6,)]
    s = fuse(p); c = [box(-15.7, 10, z0-1, 15.7, 27, z0+2.6)]
    for x in (-19.75, 19.75): c += [cyl(M3C, 9, (x, 19.75, z0-1)), cyl(3.2, 5, (x, 19.75, z1-2.2))]
    for x in (-19.75, 19.75): c.append(box(x-3.2, 10, z1-2.2, x+3.2, 19.75, z1+1))
    for x in (-22.1, 22.1): c.append(cyl(M3C, 9, (x, 30.5, z0-1)))
    for y in (23.5,): c.append(cyl(M3I, 7, (0, y, 57.7)))
    s = cut(s, c)
    if not front: s.rotate(V(0, 0, 0), V(0, 0, 1), 180)
    s.translate(V(CX, CY, 0)); return s


FEET = ((10.6, 8.7, 1.2), (11.9, 127, 1.8), (69.4, 9.4, 1.2), (68.1, 127, 1.4))    # slot center and half travel in X; the first one is cassette bolt A

SWX, SWZ = 56.5, 17.5
SPZ, SPY = 31.0, 134.0     # speaker 28 x 31 x 15 (measured): back face at y 134, 6.5 mm behind it for the mast wires
