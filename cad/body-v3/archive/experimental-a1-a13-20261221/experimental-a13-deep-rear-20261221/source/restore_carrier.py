# SRC -> DST: put the original R9 carrier (pocket over the INA terminals open) back. Run in the FreeCAD GUI so colours are kept.
import os,traceback
import FreeCAD as A
def say(*a): open(os.environ["LOG"],"a").write(" ".join(map(str,a))+"\n")
try:
    r=A.openDocument(os.environ["R9"],True); s=r.getObject("P01").Shape.copy()
    d=A.openDocument(os.environ["SRC"]); o=d.getObject("R9_P01"); v=o.ViewObject; look=(v.ShapeColor,v.Transparency,v.Visibility,v.LineWidth); pl=o.Placement
    col={x.Name:(x.ViewObject.ShapeColor,x.ViewObject.Visibility) for x in d.Objects if hasattr(x.ViewObject,"ShapeColor")}
    o.Shape=s; o.Label="01 R9 carrier | original R9 geometry"; v.ShapeColor,v.Transparency,v.Visibility,v.LineWidth=look
    d.recompute(); d.saveAs(os.environ["DST"])
    say("placement before",pl,"after",o.Placement,"look changed",[n for n,c in col.items() if (d.getObject(n).ViewObject.ShapeColor,d.getObject(n).ViewObject.Visibility)!=c],"objects",len(d.Objects)); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
