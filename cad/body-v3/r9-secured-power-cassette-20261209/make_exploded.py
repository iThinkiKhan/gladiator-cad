import FreeCAD as App, Part, os
V = App.Vector
D = os.environ["R9DIR"] + "/"
src = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
ex = App.newDocument("R9_Exploded")
# explode downward (deck side up), layers in assembly order
L = {"carrier": 0, "ina": -14, "bms": -26, "tray": -48, "buck": -66, "cover": -112}
def layer(n):
    if n in ("P01", "P05", "ChargerBounds", "USBPort") or n.startswith(("S_Charger", "S_USB", "USB_Washer")): return "carrier"
    if n == "I2CPlug": return "ina"
    if n.startswith("INA") or "INA" in n and n.startswith(("S_", "W_")): return "ina"
    if n == "BMSModule": return "bms"
    if n == "P02" or (n.startswith(("S_", "W_", "I_")) and "Tray" in n) or n.startswith("I_Buck"): return "tray"
    if n in ("BuckPCB", "BuckParts") or (n.startswith(("S_", "W_")) and "Buck" in n): return "buck"
    if n == "P06" or (n.startswith(("S_", "W_")) and "Cover" in n): return "cover"
    if n.startswith("I_"): return "carrier"
    return None
groups = {k: ex.addObject("App::DocumentObjectGroup", "G_" + k) for k in L}
labels = {"carrier": "1 Carrier (+ charger, USB keeper, inserts)", "ina": "2 INA + 2 x M2x5", "bms": "3 BMS (clamped)",
          "tray": "4 BMS/buck tray + 4 x M2x6 csk", "buck": "5 Buck + 2 x M2x5 + nylon washers", "cover": "6 Outer cover + screws"}
for k, g in groups.items(): g.Label = labels[k]
skipped = []
for o in src.Objects:
    if not hasattr(o, "Shape") or o.TypeId == "App::DocumentObjectGroup" or o.Shape.isNull():
        continue
    k = layer(o.Name)
    if k is None:
        skipped.append(o.Name); continue
    f = ex.addObject("Part::Feature", o.Name)
    f.Shape = o.Shape.translated(V(0, 0, L[k]))
    f.Label = o.Label
    groups[k].addObject(f)
ex.recompute()
ex.saveAs(D + "R9_Exploded.FCStd")
print("EXPLODED saved; not included:", skipped)
