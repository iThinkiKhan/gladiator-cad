"""FreeCAD GUI renders of the charge cassette v1 (2026-11-30, Claude). Proper z-buffer, unlike matplotlib.
Run on cad-lab from this folder:
  xvfb-run -a -s "-screen 0 2000x1400x24" freecad render_cassette_gui.py ; python3 compose_renders.py
"""
import json, math, os
import FreeCAD as App, FreeCADGui as Gui, Mesh
HERE = "/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v1-20261130/"
CTX = HERE + "context/"
V = App.Vector
doc = App.newDocument("R")
Gui.activateWorkbench("PartWorkbench")
gdoc = Gui.getDocument(doc.Name)
view = gdoc.activeView()

COL = dict(tray=(0.30, 0.50, 0.92), lid=(0.62, 0.80, 1.0), deck=(0.80, 0.80, 0.83), motor_front=(0.55, 0.58, 0.64),
           motor_rear=(0.55, 0.58, 0.64), skirts=(0.35, 0.35, 0.35), bms=(0.15, 0.55, 0.30), charger=(0.12, 0.12, 0.12),
           plug=(0.95, 0.55, 0.10), cable=(0.95, 0.55, 0.10), hex_nuts=(0.85, 0.15, 0.15), rail_nut=(0.85, 0.15, 0.15),
           washerA=(0.85, 0.15, 0.15), washerB=(0.85, 0.15, 0.15), screwA=(0.1, 0.1, 0.1), screwB=(0.1, 0.1, 0.1),
           screwC=(0.1, 0.1, 0.1), mast_spigot=(0.4, 0.4, 0.4), rail_foot_L=(0.6, 0.6, 0.6), holder=(0.9, 0.9, 0.6),
           mast_base=(0.6, 0.6, 0.6))
objs = {}
for n, c in COL.items():
    o = doc.addObject("Mesh::Feature", n)
    o.Mesh = Mesh.Mesh(CTX + n + ".stl")
    o.ViewObject.ShapeColor = c
    try:
        o.ViewObject.DisplayMode = "Shaded"
    except Exception:
        pass
    objs[n] = o
doc.recompute()
Gui.updateGui()


def show(names, offs=None, transp=None):
    offs = offs or {}
    transp = transp or {}
    for n, o in objs.items():
        o.ViewObject.Visibility = n in names
        o.Placement = App.Placement(V(*offs.get(n, (0, 0, 0))), App.Rotation())
        o.ViewObject.Transparency = transp.get(n, 0)
    doc.recompute()


def cam(d):
    L = math.sqrt(sum(x * x for x in d))
    d = V(d[0] / L, d[1] / L, d[2] / L)
    up = V(0, 0, 1)
    r = d.cross(up); r.normalize()
    u = r.cross(d); u.normalize()
    view.setCameraOrientation(App.Rotation(r, u, d * -1, "ZXY"))
    view.setCameraType("Orthographic")
    view.fitAll()
    Gui.updateGui()


shots = {}


def shot(name, d, pts):
    cam(d)
    fn = HERE + "_r_" + name + ".png"
    view.saveImage(fn, 1800, 1250, "White")
    shots[name] = {"file": fn, "pts": {k: list(view.getPointOnScreen(V(*p))) for k, p in pts.items()},
                   "size": list(view.getSize())}


UNDER = ["deck", "motor_front", "motor_rear", "tray", "lid", "hex_nuts", "rail_nut", "screwC", "mast_spigot"]
P_UNDER = {"A (screw from the top)": (13.5, 99, -23), "B (screw from the top)": (65.5, 99, -23),
           "C (screw from below)": (15.5, 15.8, -23), "front motor (mast end)": (24.5, 119.5, -34),
           "rear motor": (54.5, 20.5, -34), "USB cable out": (22.5, 8, -8),
           "rail screw tip": (8.7, 10, -6), "rail nut (4 from edge)": (0.5, 10, -4), "hex nut": (9.3, 63, -4)}
show(UNDER)
shot("under", (0.45, 0.55, 0.75), P_UNDER)               # camera below, looking up and forward-right
show(UNDER)
shot("side", (-1, 0, 0.12), {"rear motor": (54.5, 20.5, -18), "front motor": (24.5, 119.5, -18),
                             "cassette": (40, 70, -12), "deck": (40, 70, 1)})
INSIDE = ["tray", "bms", "charger", "plug", "cable"]
show(INSIDE)
shot("inside", (0.5, 0.65, -0.75), {"BMS 60x45": (40, 75, -15), "charger on edge": (52, 44, -4),
                                     "90-deg USB-C plug": (26, 45, -6), "cable to the rear": (22.5, 12, -9),
                                     "C column + peg": (15.5, 12, 1.6), "A insert": (13.5, 101.5, -2),
                                     "B insert": (65.5, 101.5, -2)})
e = 16
EXP = {"screwA": (0, 0, 3 * e), "screwB": (0, 0, 3 * e), "washerA": (0, 0, 2 * e), "washerB": (0, 0, 2 * e),
       "deck": (0, 0, e), "lid": (0, 0, 0), "tray": (0, 0, -e), "screwC": (0, 0, -2.5 * e)}
show(list(EXP), EXP)
shot("exploded", (0.55, 0.75, -0.55), {"M2x10 (A)": (13.5, 101.5, 3 * e + 2), "M2x10 (B)": (65.5, 101.5, 3 * e + 2),
                                        "key washers": (65.5, 101.5, 2 * e + 3), "deck": (75, 20, e + 2),
                                        "lid": (5.5, 70, 0), "tray": (5.5, 60, -e - 12),
                                        "M2x8 self-tap up into the deck pilot (C)": (15.5, 15.8, -2.5 * e - 6)})
json.dump(shots, open(HERE + "_r_shots.json", "w"), indent=1)
App.Console.PrintMessage("RENDER_DONE\n")
Gui.getMainWindow().close()
os._exit(0)
