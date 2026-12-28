"""A22 = A21 FCStd with the lid-mount supports joined to the wall in both sponsons. Env: M (A21), OUT (breps), NEW. freecad under xvfb-run."""
import os,traceback,FreeCAD as A,FreeCADGui as G,Part
O=os.environ["OUT"]+"/"; log=open(O+"asm.txt","w")
def go():
    d=A.openDocument(os.environ["M"]); n0=len(d.Objects)
    for n in ("Sponson_L","Sponson_R"):
        s=Part.Shape(); s.importBrep(O+n+".brep"); o=d.getObject(n); o.Placement=A.Placement(); o.Shape=s
    d.READ_ME.Text="A22 | LID SUPPORTS JOINED\n\nA21 with the slopes under three lid screw mounts in each sponson joined to the outer wall, so they no longer start in mid-air. See README.md in the A22 folder.\n"
    d.recompute(); d.saveAs(os.environ["NEW"]); log.write("ok %d -> %d invalid %s\n"%(n0,len(d.Objects),[o.Name for o in d.Objects if not o.isValid()]))
try: go()
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
