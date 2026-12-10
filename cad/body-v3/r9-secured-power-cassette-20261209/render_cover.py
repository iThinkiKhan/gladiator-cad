import FreeCAD as App, FreeCADGui as Gui, os
V = App.Vector
D = os.environ["R9DIR"] + "/"
src = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
gd = Gui.getDocument(src.Name); view = gd.activeView()
show = os.environ.get("SHOW", "P06").split(",")
for o in src.Objects:
    if hasattr(o, "ViewObject") and o.ViewObject and o.TypeId != "App::DocumentObjectGroup":
        o.ViewObject.Visibility = o.Name in show or any(o.Name.startswith(p) for p in show if p.endswith("_"))
src.P06.ViewObject.ShapeColor = (.25, .54, .74)
src.P01.ViewObject.ShapeColor = (.40, .73, .77)
for tag, d in (("top", (0.45, -0.6, 0.65)), ("top2", (-0.5, 0.55, 0.65)), ("under", (0.45, -0.6, -0.65)), ("plan", (0, 0, 1))):
    z = V(*d).normalize(); x = V(0, 0, 1).cross(z)
    if x.Length < 1e-6: x = V(1, 0, 0)
    x.normalize()
    view.setCameraOrientation(App.Rotation(x, z.cross(x).normalize(), z, "ZXY").Q)
    view.fitAll(); Gui.updateGui()
    view.saveImage(D + "cov_%s_%s.png" % (os.environ.get("TAG", "r9"), tag), 1400, 1100, "White")
os._exit(0)
