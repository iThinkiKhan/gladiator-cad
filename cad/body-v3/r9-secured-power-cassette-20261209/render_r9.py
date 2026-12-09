import FreeCAD as App, FreeCADGui as Gui, os
V = App.Vector
D = os.environ.get("R9DIR", os.getcwd()) + "/"
doc = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
view = Gui.getDocument(doc.Name).activeView()
COL = {"P01": (.40, .73, .77), "P02": (.30, .55, .85), "P05": (.40, .73, .77), "P06": (.25, .54, .74),
       "BMSModule": (.21, .62, .36), "BuckPCB": (.15, .35, .75), "BuckParts": (.24, .46, .85), "ChargerBounds": (.21, .62, .36),
       "INABoard": (.21, .62, .36), "INALowSide": (.21, .62, .36), "INATerminals": (.10, .45, .25), "INAHeader": (.2, .2, .2),
       "FrontMotor": (.64, .68, .73), "RearMotor": (.64, .68, .73), "USBPort": (.6, .6, .6)}
for o in doc.Objects:
    if hasattr(o, "ViewObject") and o.ViewObject and o.Name in COL:
        o.ViewObject.ShapeColor = COL[o.Name]
    if o.Name.startswith("I_"):
        o.ViewObject.ShapeColor = (.91, .66, .27)
    if o.Name.startswith(("S_", "W_")):
        o.ViewObject.ShapeColor = (.74, .76, .79)
def show(names, prefixes=()):
    for o in doc.Objects:
        if hasattr(o, "ViewObject") and o.ViewObject and o.TypeId != "App::DocumentObjectGroup":
            o.ViewObject.Visibility = o.Name in names or o.Name.startswith(tuple(prefixes))
def cam(d):
    z = V(*d).normalize(); x = V(0, 0, 1).cross(z)
    if x.Length < 1e-6: x = V(1, 0, 0)
    x.normalize()
    view.setCameraOrientation(App.Rotation(x, z.cross(x).normalize(), z, "ZXY").Q)
def shot(name, names, d, prefixes=(), w=1600, h=1200):
    show(names, prefixes); cam(d); view.fitAll(); Gui.updateGui(); view.saveImage(D + name, w, h, "White")
boards = ["BMSModule", "BuckPCB", "BuckParts", "ChargerBounds", "USBPort", "INABoard", "INALowSide", "INATerminals", "INAHeader"]
shot("R9_Assembly_Cover_Off.png", ["P01", "P02", "P05"] + boards, (0.5, -0.4, -0.75), ("I_", "S_", "W_"))
shot("R9_Carrier.png", ["P01"], (0.45, -0.35, -1))
shot("R9_Tray_Underside.png", ["P02", "BuckPCB", "BuckParts"], (0.45, -0.55, -0.7), ("I_Buck", "S_Buck", "W_Buck"))
shot("R9_Tray_Only.png", ["P02"], (0.45, -0.55, -0.7), ("I_Buck",))
shot("R9_INA_Detail.png", ["P01", "INABoard", "INALowSide", "INATerminals", "INAHeader"], (0.55, -0.45, -0.7), ("I_INA", "S_INA", "W_INA"))
shot("R9_Side_Section.png", ["P01", "P02", "P06", "BMSModule", "BuckPCB", "BuckParts", "FrontMotor", "RearMotor"], (1, 0, 0))
shot("R9_Installed.png", ["P01", "P02", "P05", "P06", "FrontMotor", "RearMotor"], (0.5, -0.4, -0.75))
os._exit(0)
