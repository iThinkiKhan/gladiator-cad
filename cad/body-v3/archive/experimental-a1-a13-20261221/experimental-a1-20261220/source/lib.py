# Gladiator Experimental "A1", 2026-12-20 (Claude). Shared geometry helpers and the measured numbers.
# Frame: +Y front, +X right, Z0 = underside of the aluminium deck. Units mm.
import FreeCAD as A, Part, math, os, json, time
V = A.Vector
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
OUT = HERE + "out/"
BREP = "/home/buralien/scratch_claude/ground_up/brep/"
# ---- measured by Jim ----
FLOOR = -45.0            # deck underside to floor 45 (2026-12-20)
HUBX = -53.0             # deck edge to drive hub face 53 (2026-12-20)
DRIVE, IDLER = 120.0, 14.0   # left side; wheel centers 106 apart (2026-12-20)
AXZ, R_TRK = -16.5, 28.5
MAG_D, MAG_T = 4.0, 2.0  # encoder magnets in hand (2026-12-05)
AS_PCB, AS_TOT = 1.5, 3.1    # AS5600 board 23 x 23, bare 1.5, total 3.1 (2026-12-05)
# ---- printer fit, from measurements/printer-calibration.md ----
M3C, M3I = 1.8, 2.3      # radii: M3 clearance 3.6, M3 heat-set bore 4.6
M2C, M2I = 1.3, 1.4      # radii: M2 clearance 2.6, M2 heat-set bore 2.8
# ---- design ----
MAST = (39.5, 113.0)
HT = 64.5                # rail top / sponson rim
TOP = 67.5               # lid tops
CX, CY = -27.9, 115.0    # left driver board center
ZB = 41.3                # driver board underside; heatsink side (up) at ZB+1.6
BT = ZB + 1.6
LUGS = (31.0, 70.5, 110.0)
SX, SY = -28.9, 42.4     # board posts: S3 expander pattern 40.1 x 64.1 (measured)
SKIRT_SCR = (43.0, 98.0)
TABS = ((2, 14), (64, 77), (139, 147))

def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))
def cyl(r, h, p, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*p), V(*d))
def cone(r1, r2, h, p, d=(0, 0, 1)):
    return Part.makeCone(r1, r2, h, V(*p), V(*d))
def comp(l): return Part.makeCompound(list(l))
def fuse(l):
    l = list(l); r = l[0]
    if len(l) > 1: r = r.fuse(l[1:])
    return r.removeSplitter()
def cut(a, l): return a.cut(list(l))          # list, not one compound: overlapping cutters stay reliable
def poly(pts): return Part.Face(Part.makePolygon([V(*p) for p in pts] + [V(*pts[0])]))
def prism_x(pts, x0, x1): return poly([(x0, y, z) for y, z in pts]).extrude(V(x1-x0, 0, 0))     # (Y,Z)
def prism_y(pts, y0, y1): return poly([(x, y0, z) for x, z in pts]).extrude(V(0, y1-y0, 0))     # (X,Z)
def prism_z(pts, z0, z1): return poly([(x, y, z0) for x, y in pts]).extrude(V(0, 0, z1-z0))     # (X,Y)
def turn(s):             # left part -> the same part on the right side (half turn about the robot center)
    s = s.copy(); s.rotate(V(39.5, 70.5, 0), V(0, 0, 1), 180); return s
def place(s, pl): s = s.copy(); s.Placement = pl.multiply(s.Placement); return s
def solid(s):
    sol = sorted(s.Solids, key=lambda q: -q.Volume)
    return sol[0], [round(q.Volume, 1) for q in sol[1:]]
def brep(n):
    s = Part.Shape(); s.importBrep(BREP + n + ".brep"); return s
def load(n):
    s = Part.Shape(); s.importBrep(OUT + n + ".brep"); return s
# sensor pod frames: local x = across, y = up the 45 deg nose face, z = into the nose
PF = A.Placement(V(CX, 156, 30.5), A.Rotation(V(1, 0, 0), 45))
PR = A.Placement(V(0, 0, 0), A.Rotation(V(0, 0, 1), 180), V(CX, 70.5, 0)).multiply(PF)
TILT = 22.0              # beam angle forward of straight down
B_ = math.radians(45 - TILT)
S_ = V(0, 0.5, 6.0)      # lens point in the pod
PB = A.Placement(S_, A.Rotation(V(1, 0, 0), -(45 - TILT)))   # board frame: -z is the beam
