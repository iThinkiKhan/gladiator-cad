"""A24 = A23 FCStd with all three spine tabs of both sponsons eased. Env: M (A23), OUT (breps), NEW. freecad under xvfb-run."""
import os,traceback,FreeCAD as A,FreeCADGui as G,Part
O=os.environ["OUT"]+"/"; log=open(O+"asm.txt","w")
def go():
    d=A.openDocument(os.environ["M"]); n0=len(d.Objects)
    for n in ("Sponson_L","Sponson_R"):
        s=Part.Shape(); s.importBrep(O+n+".brep"); o=d.getObject(n); o.Placement=A.Placement(); o.Shape=s
    d.READ_ME.Text="A24 | FINGER FIT\n\nA23 with all three spine tabs of each sponson looser, so the sponsons go on and off by hand. The spine is unchanged. See README.md in the A24 folder.\n"
    d.recompute(); d.saveAs(os.environ["NEW"]); log.write("ok %d -> %d invalid %s\n"%(n0,len(d.Objects),[o.Name for o in d.Objects if not o.isValid()]))
try: go()
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
