# final.py: writes the single organized FreeCAD file (run in the FreeCAD GUI so colors and the opening view are saved)
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCADGui as G
from asm import *
log = open(HERE+"final.txt", "w")
def say(*a): log.write(" ".join(str(x) for x in a)+"\n"); log.flush()
OLD = "/home/buralien/projects/gladiator-cad/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd"
OLD = os.environ.get("OLDMASTER", OLD)
README = """GLADIATOR EXPERIMENTAL - new body, concept A with full track skirts (2026-12-20)

HOW TO LOOK AROUND
Select a group in the tree and press the space bar to hide or show it.
Hide "2 Lids" to see the electronics. Hide "3 Track skirts" to see the encoders.
Two groups are hidden at the start: sensor view cones, and setup tools with the test plate.

WHAT IS NEW
- Spine frame: one print on the deck. It carries the mast, the two sponsons, the battery lid and the front and rear panels.
- Sponson: the same part printed twice. It drops onto three dovetail hooks on the spine, with 3 x M3 per side.
- Track skirt: the same part printed twice. Two M3 screws out, then it comes off down and outward.
- Encoder behind the drive wheel, no arm. Uses the 4 x 2 mm magnets in hand. Magnet to chip gap 0.8 mm.
- Four floor sensor pods, all the same part, looking 22 degrees forward (front) or back (rear) of straight down.
- Motor drivers lie flat with the heatsink up under a vented grille, held only on the heatsink side.
- Battery lid: one thumb knob, no wires on it.
- Mast: V-groove twist lock, 10 mm screwdriver holes in the pedestal, window and gutter for the pan wires, real tilt axle.

UNCHANGED
- Power cassette under the deck (R9), chassis, motors, the head's boards and covers.

CHECK BEFORE PRINTING THE BIG PARTS
1. Print "Spine foot check plate" first (1 mm, in group 10). It shows if the deck holes and the mast line up.
2. Distance between the outside faces of the two drive wheel hubs. This model expects 185 mm.
3. Idler axle nut: how far it sticks out of the wheel. This model allows 7 mm.
4. Floor sensor boards and the speaker amp have not been measured. The pods assume a 25 x 13 mm board.

Screws marked M3 nut under the deck use the same bolts as the V2 rails. The rear left foot shares bolt A with the power cassette.
Wiring sheets in group 13 are copied from the old master as plain values. Wire routes through the new body are not drawn yet.
"""
NOTE = {"Spine": "Print 1, rails down (upside down). No supports planned.", "Sponson": "Print 2, floor down. No supports planned.", "Skirt": "Print 2, outside face down.", "Bay_Lid": "Print 2, top face down.", "Grille": "Print 2, top face down.", "Battery_Lid": "Print 1, top face down.", "Driver_Bar_Front": "Print 2, flat face down.", "Driver_Bar_Rear": "Print 2, flat face down.", "Encoder_Mount": "Print 2, wheel side down.", "Magnet_Plug": "Print 2, magnet end up. Presses into the 11.3 mm wheel hub hole.", "Pod": "Print 4, outside face down.", "Speaker_Box": "Print 1, grille down.", "Front_Panel": "Print 1, flat.", "Rear_Panel": "Print 1, outside face down.", "Hub_Top": "Print 1, top face down.", "Foot_Check": "Print this first, 1 mm thick."}
try:
    t0 = time.time(); d = A.newDocument("Gladiator_Experimental"); G.getMainWindow().resize(1900, 1450)
    txt = d.addObject("App::TextDocument", "READ_ME"); txt.Label = "READ ME FIRST (double-click)"; txt.Text = README
    def grp(n, label):
        g = d.addObject("App::DocumentObjectGroup", n); g.Label = label; return g
    GR = {k: grp(k, l) for k, l in (("G01_Body", "1 Body: spine, sponsons, panels"), ("G02_Lids", "2 Lids"), ("G03_Skirts", "3 Track skirts"), ("G04_Encoders", "4 Wheel encoders"), ("G05_Electronics", "5 Electronics"), ("G06_Mast", "6 Mast and head: changed parts"), ("G07_Head", "7 Head: unchanged parts"), ("G08_Chassis", "8 Chassis, tracks, motors, battery"), ("G09_Power", "9 Power cassette under the deck (unchanged)"), ("G10_Tools", "10 Setup tools and test plate"), ("G11_Beams", "11 Floor sensor view cones"), ("G12_Screws", "12 Screws, nuts and inserts"))}
    def which(i):
        n = i.name
        if i.group == "BEAMS": return "G11_Beams"
        if i.group == "TOOLS": return "G10_Tools"
        if i.group == "SCREWS": return "SCREWS"
        if n.startswith(("Bay_Lid", "Grille", "Battery_Lid", "Lid_Knob")): return "G02_Lids"
        if n.startswith("Skirt"): return "G03_Skirts"
        if n.startswith(("Encoder_Mount", "Magnet", "AS5600")): return "G04_Encoders"
        return {"BODY": "G01_Body", "MAST": "G06_Mast", "HEAD": "G07_Head", "CHASSIS": "G08_Chassis", "POWER": "G09_Power", "ELEC": "G05_Electronics"}[i.group]
    # screws follow the part they hold, so hiding a group leaves nothing floating
    def screwgroup(n):
        n = n[2:]
        for p, g_ in (("Bay_lid", "G02_Lids"), ("Grille", "G02_Lids"), ("Battery_lid", "G02_Lids"), ("Skirt", "G03_Skirts"), ("Encoder", "G04_Encoders"), ("Tilt", "G06_Mast"), ("Mast", "G06_Mast")):
            if n.startswith(p): return g_
        return "G12_Screws"
    cnt = {}; hid = []; EX = os.environ.get("EXPLODE") == "1"; IT = items()
    if EX:
        # exploded copy: parts moved apart along the way they come off; right side mirrors the left
        P = [("Sponson", (-30, 0, 50)), ("S3", (-30, 0, 95)), ("Power_Tray", (30, 0, 85)), ("Power_Board", (30, 0, 105)), ("Driver_Bar", (-30, 0, 128)), ("Driver", (-30, 0, 100)), ("Heatsink", (-30, 0, 100)),
             ("Bay_Lid", (-30, 0, 170)), ("Grille", (-30, 0, 170)), ("Battery_Lid", (0, 0, 120)), ("Lid_Knob", (0, 0, 140)), ("Skirt", (-80, 0, -5)), ("Encoder_Mount", (-45, 0, 0)), ("AS5600", (-52, 0, 0)), ("Magnet", (-20, 0, 0)),
             ("Pod_Front", (-30, 22, 28)), ("ToF_Front", (-30, 28, 22)), ("Beam_Front", (-30, 28, 22)), ("Pod_Rear", (-30, -22, 28)), ("ToF_Rear", (-30, -28, 22)), ("Beam_Rear", (-30, -28, 22)),
             ("Speaker_Strap", (0, 10, 0)), ("Speaker_Box", (0, 65, 0)), ("Speaker", (0, 25, 0)), ("Front_Panel", (0, 45, 0)), ("Rear_Panel", (0, -40, 0)), ("Switch_Keeper", (0, -22, 0)), ("Switch", (0, -32, 0)), ("Antenna", (0, -40, 0)),
             ("Hub_Foot", (0, 0, 20)), ("Hub_Top", (0, 0, 100)), ("Hub", (0, 0, 60)), ("Cells", (0, 0, 70)), ("Mast_Lock", (0, 0, 75)), ("Lock_Shoe", (0, 8, 75)), ("H_Tilt_Axle", (18, 0, 150))]
        PJ = {"Sponson_to_spine": "Sponson", "Bay_lid": "Bay_Lid", "Bay_lid_front": "Bay_Lid", "Grille": "Grille", "Driver_bar": "Driver_Bar", "Driver_board": "Driver", "S3_board": "S3", "Power_tray": "Power_Tray", "Power_board": "Power_Board",
              "Skirt": "Skirt", "Encoder_mount": "Encoder_Mount", "Sensor_pod_front": "Pod_Front", "Sensor_pod_rear": "Pod_Rear", "Battery_lid": "Lid_Knob", "Hub_foot": "Hub_Foot", "Mast_lock_base": "Mast_Lock", "Hub_top": "Hub_Top",
              "Rear_panel": "Rear_Panel", "Front_panel": "Front_Panel", "Switch_keeper": "Switch_Keeper", "Speaker": "Speaker_Strap", "Mast_lock_screw": "Mast_Lock", "Tilt_axle": "H_Tilt_Axle"}
        HOST = {"Driver_Bar_Rear": "Driver_Bar", "Driver_Bar_Front": "Driver_Bar", "Tilt_Yoke": "HEADUP"}
        def base(key, side):
            if key == "HEADUP": v = V(0, 0, 150)
            else:
                v = V(0, 0, 0)
                for k_, w in P:
                    if key.startswith(k_): v = V(*w); break
            if side == "R": v.x = -v.x
            return v
        def off(i):
            n = i.name; side = "R" if n.endswith("_R") else "L"
            if i.kind in ("screw", "insert"):
                d_ = V(*i.dirv); pj = PJ.get(i.joint); s_ = i.side
                if i.kind == "insert" and i.host: return base(HOST.get(i.host, i.host), s_)
                v = base(pj, s_) if pj else V(0, 0, 0)
                pull = d_*(-18) if i.kind == "screw" else d_*12
                if s_ == "R": pull.x = -pull.x
                return v+pull
            if i.group in ("HEAD", "MAST") and not n.startswith(("Mast_Lock", "Lock_Shoe", "H_Tilt_Axle")): return V(0, 0, 150)
            return base(n, side)
        for i in IT:
            if i.kind == "tool": continue
            v = off(i)
            if v.Length > 0: i.shape = i.shape.translated(v)
        README = "EXPLODED COPY, for looking only. Parts are pulled apart in the direction they come off.\nThe real model is MASTER MODEL/Experimental/Gladiator_Experimental.FCStd. Do not take positions from this copy.\n\n" + README
    for i in IT:
        k = which(i); ins = i.kind == "insert"
        if k == "SCREWS": k = screwgroup(i.name) if not ins else ("G06_Mast" if i.name[2:].startswith(("Tilt", "Mast_lock_screw")) else "G12_Screws")
        nm = i.name[2:] if i.name.startswith("H_") else i.name
        o = d.addObject("Part::Feature", nm); s = i.shape
        if s.ShapeType == "Compound" and len(s.Solids) == 1: s = s.Solids[0]
        o.Shape = s; o.Label = i.label; GR[k].addObject(o); cnt[k] = cnt.get(k, 0)+1
        key = [q for q in NOTE if i.name.startswith(q)]
        if key: o.addProperty("App::PropertyString", "Note", "Gladiator", "How to print it"); o.Note = NOTE[key[0]]
        v = o.ViewObject; m = A.Material(); m.DiffuseColor = tuple(i.col)+(0.,); m.AmbientColor = (.25, .25, .25, 0.); m.SpecularColor = (.1, .1, .1, 0.); m.Shininess = .1; m.Transparency = i.tr/100.0
        v.ShapeAppearance = (m,); v.LineColor = tuple(x*.45 for x in i.col); v.Transparency = i.tr; v.DisplayMode = "Flat Lines"; v.LineWidth = 1.0
        if i.kind in ("beam", "tool"): v.Visibility = False; hid.append(o.Name)
    gw = grp("G13_Wiring", "13 Wiring sheets (copied from the old master)"); old = A.openDocument(OLD, True)
    for n in ("Wire_Mapping", "Contact_Survey", "Remaining_Questions"):
        o = old.getObject(n); q = d.addObject("Spreadsheet::Sheet", n); q.Label = o.Label; gw.addObject(q); miss = 0
        for c in o.getUsedCells():
            t = o.getContents(c)
            if t.startswith("="):
                try: t = str(o.get(c))
                except Exception: miss += 1; t = ""
            if t: q.set(c, t if t.startswith("'") else "'"+t)
        for c in "ABCDEFGHIJKLMNOP": q.setColumnWidth(c, o.getColumnWidth(c))
        say("sheet", n, len(o.getUsedCells()), "cells copied, formulas without a value:", miss)
    A.closeDocument(old.Name); A.setActiveDocument(d.Name); G.ActiveDocument = G.getDocument(d.Name)
    d.Comment = "Gladiator Experimental, body concept A with track skirts, 2026-12-20. Built by cad/body-v3/experimental-a1-20261220/source/final.py"
    d.recompute(); say("objects", len(d.Objects), cnt, "%.0fs" % (time.time()-t0))
    vw = G.getDocument(d.Name).activeView(); dd = V(1, -1.25, -.55).normalize(); r_ = dd.cross(V(0, 0, 1)).normalize(); u = r_.cross(dd).normalize()
    vw.setCameraType("Orthographic"); vw.setCameraOrientation(A.Rotation(r_, u, dd*-1, "ZXY")); vw.fitAll(); G.updateGui()
    if EX: vw.saveImage(HERE+"pics/exploded_full.png", 1700, 1300, "White")
    out = HERE+("Gladiator_Experimental_Exploded.FCStd" if EX else "Gladiator_Experimental.FCStd")
    if EX: d.Label = "Gladiator Experimental | EXPLODED copy"
    if os.path.exists(out): os.remove(out)
    d.saveAs(out); say("saved", os.path.getsize(out), "%.0fs" % (time.time()-t0))
except Exception: say(traceback.format_exc())
log.close(); os._exit(0)
