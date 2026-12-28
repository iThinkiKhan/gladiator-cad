"""A23 = A22 FCStd with the middle spine tab of both sponsons eased. Env: M (A22), OUT (breps), NEW. freecad under xvfb-run."""
import os,traceback,FreeCAD as A,FreeCADGui as G,Part
O=os.environ["OUT"]+"/"; log=open(O+"asm.txt","w")
def go():
    d=A.openDocument(os.environ["M"]); n0=len(d.Objects)
    for n in ("Sponson_L","Sponson_R"):
        s=Part.Shape(); s.importBrep(O+n+".brep"); o=d.getObject(n); o.Placement=A.Placement(); o.Shape=s
    d.READ_ME.Text="A23 | MIDDLE JOINT EASED\n\nA22 with the middle spine tab of each sponson made looser, so the front and rear tabs locate the sponson. See README.md in the A23 folder.\n"
    d.recompute(); d.saveAs(os.environ["NEW"]); log.write("ok %d -> %d invalid %s\n"%(n0,len(d.Objects),[o.Name for o in d.Objects if not o.isValid()]))
try: go()
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
