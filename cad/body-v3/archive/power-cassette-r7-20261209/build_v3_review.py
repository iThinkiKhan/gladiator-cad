"""Overlay the R7 cassette in a derivative of the V3 whole-robot FreeCAD file."""

import json
import os
from pathlib import Path

import FreeCAD as App
import Part


V = App.Vector
OUT = Path(os.environ["GLADIATOR_R7_OUTPUT"])
MASTER = Path(os.environ["GLADIATOR_V3_MASTER"])
MODEL = OUT / "Gladiator_V3_R7_Power_Cassette.FCStd"


def clean(shape):
    copy = Part.Shape()
    copy.importBrepFromString(shape.exportBrepToString())
    return copy


def copy_features(source, names, group, color=None, visible=True):
    result = {}
    for name in names:
        original = source.getObject(name)
        feature = group.Document.addObject("Part::Feature", "R7_"+name)
        feature.Label = original.Label
        feature.Shape = clean(original.Shape)
        group.addObject(feature)
        result[name] = feature
        if App.GuiUp:
            feature.ViewObject.ShapeColor = color or original.ViewObject.ShapeColor
            feature.ViewObject.Transparency = original.ViewObject.Transparency
            feature.Visibility = visible
    return result


doc = App.openDocument(str(MASTER))
source = App.openDocument(str(MODEL))
doc.Label = "Gladiator V3 experimental — R7 cassette review"
parts = doc.addObject("App::DocumentObjectGroup", "R7_Power_Cassette")
parts.Label = "R7 lower power cassette"
modules = doc.addObject("App::DocumentObjectGroup", "R7_Power_Boards")
modules.Label = "R7 board and connector envelopes"
clearance = doc.addObject("App::DocumentObjectGroup", "R7_Lead_and_Harness")
clearance.Label = "R7 lead, harness and clamp envelopes"

case = copy_features(source, ["P%02d" % i for i in range(1,7)], parts)
boards = copy_features(source, ("ChargerBounds", "USBPort", "INABoard", "INALowSide", "INATerminals",
                                "INAHeader", "BMSModule", "BuckPCB", "BuckParts"), modules)
copy_features(source, ("FrontLead", "RearLead", "LeadSweepTrial", "IdlerAxles", "USBInsertion", "I2CPlug",
                        "INATurnedWireRoute", "ServoReturnEnvelope", "ChargerOutputenvelope",
                        "ClampA", "ClampE", "ClampF", "ClampK"), clearance, visible=False)
App.closeDocument(source.Name)

# The old power CAD and its electrical registry stay available in the tree.
legacy = [o for o in doc.Objects if o.Name.startswith("Cassette_")]
legacy.extend(doc.getObject(n) for n in ("Ref_BMS_U11", "Ref_Charger_U12", "Ref_INA226_v3_envelope"))
if App.GuiUp:
    for obj in legacy:
        obj.Visibility = False

report = {}
for name in ("Ref_ChassisDeck", "Motor_Front_Left_ref", "Motor_Rear_Right_ref",
             "Encoder_Front_motor_envelope", "Encoder_Rear_motor_envelope"):
    obstacle = clean(doc.getObject(name).Shape)
    overlaps = {}
    for obj in (*case.values(), *boards.values()):
        volume = obj.Shape.common(obstacle).Volume
        if volume > .001:
            overlaps[obj.Label] = round(volume,3)
    report[name] = overlaps
(OUT/"v3-assembly-overlay-check.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

doc.recompute()
if App.GuiUp:
    view = Gui.getDocument(doc.Name).activeView()
    z = V(1, -.6, -.74).normalize()
    x = V(0,0,1).cross(z).normalize()
    view.setCameraOrientation(App.Rotation(x,z.cross(x).normalize(),z,"ZXY").Q)
    view.fitAll()
doc.saveAs(str(OUT/"Gladiator_V3_Experimental_R7_Review.FCStd"))
print("V3_OVERLAY", report, flush=True)
if App.GuiUp and os.environ.get("GLADIATOR_R7_BATCH") == "1":
    App.closeDocument(doc.Name)
    Gui.getMainWindow().close()
