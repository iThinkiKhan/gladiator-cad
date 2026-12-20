"""FreeCAD GUI renders of charge cassette v3 (2026-12-05, Claude).
Run on cad-lab from this folder: xvfb-run -a -s "-screen 0 2000x1400x24" freecad render_v3_gui.py ; python3 compose_v3.py
"""
import json, math, os
import FreeCAD as App, FreeCADGui as Gui, Mesh
HERE = "/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v3-20261205/"
CTX = HERE + "context/"
V = App.Vector
doc = App.newDocument("R")
view = Gui.getDocument(doc.Name).activeView()
COL = dict(tray=(0.30, 0.50, 0.92), lid=(0.62, 0.80, 1.0), deck=(0.80, 0.80, 0.83), motor_front=(0.55, 0.58, 0.64),
           motor_rear=(0.55, 0.58, 0.64), bms=(0.15, 0.55, 0.30), charger=(0.12, 0.12, 0.12), plug=(0.95, 0.55, 0.10),
           hex_nuts=(0.85, 0.15, 0.15), rail_nut_and_screw=(0.85, 0.15, 0.15), mast_base_screw_tips=(0.85, 0.15, 0.15),
           washerA=(0.85, 0.15, 0.15), washerB=(0.85, 0.15, 0.15), screwA=(0.1, 0.1, 0.1), screwB=(0.1, 0.1, 0.1),
           screwC=(0.1, 0.1, 0.1), mast_spigot=(0.4, 0.4, 0.4), pads=(0.95, 0.75, 0.1))
objs = {}
for n, c in COL.items():
    o = doc.addObject("Mesh::Feature", n)
    o.Mesh = Mesh.Mesh(CTX + n + ".stl")
    o.ViewObject.ShapeColor = c
    objs[n] = o
doc.recompute(); Gui.updateGui()


def show(names, offs=None):
    offs = offs or {}
    for n, o in objs.items():
        o.ViewObject.Visibility = n in names
        o.Placement = App.Placement(V(*offs.get(n, (0, 0, 0))), App.Rotation())
    doc.recompute()


def cam(d):
    L = math.sqrt(sum(x * x for x in d)); d = V(d[0] / L, d[1] / L, d[2] / L)
    r = d.cross(V(0, 0, 1)); r.normalize(); u = r.cross(d); u.normalize()
    view.setCameraOrientation(App.Rotation(r, u, d * -1, "ZXY"))
    view.setCameraType("Orthographic"); view.fitAll(); Gui.updateGui()


shots = {}


def shot(name, d, pts):
    cam(d)
    fn = HERE + "_r_" + name + ".png"
    view.saveImage(fn, 1800, 1250, "White")
    shots[name] = {"file": fn, "size": list(view.getSize()),
                   "pts": {k: list(view.getPointOnScreen(V(*p))) for k, p in pts.items()}}


UNDER = ["deck", "motor_front", "motor_rear", "tray", "lid", "charger", "plug", "hex_nuts", "rail_nut_and_screw",
         "mast_base_screw_tips", "screwC", "mast_spigot"]
show([n for n in UNDER if n != "plug"])
shot("front", (-0.35, -0.9, 0.28), {"USB-C port faces FORWARD": (54.8, 140.3, -11.4), "charger fin": (49, 125, -18),
                                    "BMS box, 12.6 deep": (70, 80, -12.6), "front motor": (20, 140, -20),
                                    "free: right of the fin": (66, 125, -16), "deck front edge": (75, 140, 1)})
show(UNDER)
shot("under", (0.45, 0.55, 0.75), {"A (screw from top)": (13.5, 99, -12.6), "B (screw from top)": (65.5, 99, -12.6),
                                   "C (screw from below)": (15.5, 15.8, -12.6), "rear motor": (54.5, 20.5, -33),
                                   "free: rear motor to box": (40, 43, -6), "charger fin": (49, 125, -22.3)})
INSIDE = ["tray", "bms", "pads", "lid", "charger"]
show(INSIDE, {"lid": (0, 0, 55), "charger": (0, 0, 55)})
shot("inside", (0.35, 0.75, -0.6), {"BMS 60x45, 3.2 thick": (40, 66, -7),
                                    "lid with charger fin, lifted": (10, 60, 55),
                                    "charger slides into the fin from the back": (53.9, 101.8, 44),
                                    "notch for the charger wires": (55.5, 100.5, -4),
                                    "lead windows": (25.5, 95, 55), "web to C": (15.5, 30, -2)})
show(["lid", "charger"])
shot("lid_under", (-0.62, -0.6, 0.5), {"closed cup over each hex nut": (10, 63, -5.2),
                                      "other nut cup": (68, 62, -5.2),
                                      "USB-C port through the front plate": (55, 140.3, -11.4),
                                      "open end: charger wires leave here": (56.7, 103, -17),
                                      "LED window (the taller slot)": (58.3, 111.5, -18.5)})
json.dump(shots, open(HERE + "_r_shots.json", "w"), indent=1)
App.Console.PrintMessage("RENDER_DONE\n")
os._exit(0)
