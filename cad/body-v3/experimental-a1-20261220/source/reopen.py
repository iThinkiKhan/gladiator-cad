# reopen.py: opens the saved file like Jim will, takes a picture of the whole FreeCAD window, checks every shape
import sys, os, traceback, time
import FreeCAD as A, FreeCADGui as G
F = os.environ["FILE"]; H = os.path.dirname(os.path.abspath(__file__))+"/"; log = open(H+"reopen.txt", "w")
def say(*a): log.write(" ".join(str(x) for x in a)+"\n"); log.flush()
try:
    mw = G.getMainWindow(); mw.resize(2000, 1300); d = A.openDocument(F); G.updateGui()
    bad = [o.Name for o in d.Objects if hasattr(o, "Shape") and (o.Shape.isNull() or not o.Shape.isValid())]
    loose = [o.Label for o in d.Objects if o.TypeId == "Part::Feature" and not o.InList]
    say("objects", len(d.Objects), "parts", sum(1 for o in d.Objects if o.TypeId == "Part::Feature"), "bad shapes", bad, "not in a group", loose)
    for o in d.Objects:
        if o.TypeId == "App::DocumentObjectGroup": say("  ", o.Label, "|", len(o.Group), "|", "shown" if any(q.ViewObject.Visibility for q in o.Group) else "hidden")
        if o.TypeId == "Spreadsheet::Sheet": say("   sheet", o.Label, len(o.getUsedCells()), "cells")
    G.updateGui()
    try: from PySide import QtWidgets
    except ImportError: from PySide6 import QtWidgets
    for _ in range(10): QtWidgets.QApplication.processEvents(); time.sleep(.1)
    mw.grab().save(H+"pics/window.png")
    say("sheets with errors", [o.Name for o in d.Objects if not o.isValid()])
    v = G.ActiveDocument.ActiveView; v.saveImage(H+"pics/reopened.png", 1700, 1300, "White"); say("ok")
except Exception: say(traceback.format_exc())
log.close(); os._exit(0)
