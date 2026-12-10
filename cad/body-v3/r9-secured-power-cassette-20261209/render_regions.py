import FreeCAD as App, FreeCADGui as Gui, Part, os
V = App.Vector
D = os.environ["R9DIR"] + "/"
d = App.newDocument("RR"); gd = Gui.getDocument("RR"); view = gd.activeView()
src = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
App.setActiveDocument("RR")
for reg in os.environ["REG"].split(";"):
    name, nums = reg.split(":"); x0, x1, y0, y1, z0, z1 = map(float, nums.split(","))
    bx = Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
    objs = []
    for n, col in (("P06", (.25, .54, .74)), ("P01", (.40, .73, .77)), ("P02", (.85, .55, .3))):
        sh = src.getObject(n).Shape.common(bx)
        if sh.isNull() or sh.Volume < 1e-3: continue
        o = d.addObject("Part::Feature", n); o.Shape = sh; o.ViewObject.ShapeColor = col; objs.append(o)
    for nm in os.environ.get("EXTRA", "").split(","):
        if nm and src.getObject(nm):
            sh = src.getObject(nm).Shape.common(bx)
            if not sh.isNull() and sh.Volume > 1e-3:
                o = d.addObject("Part::Feature", nm); o.Shape = sh; o.ViewObject.ShapeColor = (.9, .2, .2); o.ViewObject.Transparency = 50; objs.append(o)
    for tag, dv in (("top", (0.45, -0.6, 0.65)), ("under", (-0.45, 0.6, -0.65))):
        z = V(*dv).normalize(); x = V(0, 0, 1).cross(z); x.normalize()
        view.setCameraOrientation(App.Rotation(x, z.cross(x).normalize(), z, "ZXY").Q)
        view.fitAll(); Gui.updateGui()
        view.saveImage(D + "reg_%s_%s.png" % (name, tag), 900, 700, "White")
    for o in objs: d.removeObject(o.Name)
os._exit(0)
