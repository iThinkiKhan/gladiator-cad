import FreeCAD as App, FreeCADGui as Gui, Part, os
V = App.Vector
D = os.environ.get("R9DIR") + "/"
src = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
doc = App.newDocument("Zoom")
view = Gui.getDocument("Zoom").activeView()
R = [("cover_RR_post", "P06", (64, 76, 42, 54, -31, -14)), ("cover_FL_post", "P06", (3, 15, 92, 104, -31, -14)),
     ("cover_USB_end", "P06", (64, 76, 132, 143, -31, -14)), ("cover_I2C_pocket", "P06", (12, 25, 3, 14, -15, -9)),
     ("cover_INA_pocket", "P06", (8, 36, 30, 50, -23, -14)),
     ("carrier_RL_post", "P01", (3, 16, 42, 55, -31, -2)), ("carrier_RR_post", "P01", (62, 75, 42, 55, -31, -2)),
     ("carrier_rear_tray_posts", "P01", (28, 60, 42, 52, -13, -2)), ("carrier_E_pad_edge", "P01", (3, 16, 44, 64, -8, 0)),
     ("carrier_front_bosses", "P01", (44, 70, 94, 106, -12, -2)), ("tray_rear_csk", "P02", (28, 60, 45, 52, -15, -10)),
     ("tray_vent_notch", "P02", (34, 44, 62, 72, -15, -10))]
dirs = [(0.6, -0.5, 0.6), (0.6, -0.5, -0.6)]
for name, part, b in R:
    sh = src.getObject(part).Shape.common(Part.makeBox(b[1]-b[0], b[3]-b[2], b[5]-b[4], V(b[0], b[2], b[4])))
    for o in doc.Objects: doc.removeObject(o.Name)
    f = doc.addObject("Part::Feature", "Z"); f.Shape = sh
    f.ViewObject.ShapeColor = (.40, .73, .77) if part == "P01" else ((.30, .55, .85) if part == "P02" else (.25, .54, .74))
    for k, d in enumerate(dirs):
        z = V(*d).normalize(); x = V(0, 0, 1).cross(z); x.normalize()
        view.setCameraOrientation(App.Rotation(x, z.cross(x).normalize(), z, "ZXY").Q)
        view.fitAll(); Gui.updateGui()
        view.saveImage(D + "zoom_%s_%s.png" % (name, "top" if k == 0 else "under"), 900, 700, "White")
os._exit(0)
