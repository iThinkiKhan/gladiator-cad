"""A21 = A20 FCStd with the new BNO stand, its screws and the looser rail lips. Env: M (A20), OUT (breps), NEW. freecad under xvfb-run."""
import os,traceback,FreeCAD as A,FreeCADGui as G,Part
O=os.environ["OUT"]+"/"; log=open(O+"asm.txt","w")
def go():
    d=A.openDocument(os.environ["M"]); n0=len(d.Objects)
    def br(n): s=Part.Shape(); s.importBrep(O+n+".brep"); return s
    def put(o,n): o.Placement=A.Placement(); o.Shape=br(n)
    ch=["Sponson_L","S3_Tray","BNO_Stand"]+["%s_BNO_stand_%d"%(p,i) for p in "SI" for i in (1,2)]
    for n in ch: put(d.getObject(n),n)
    for i in (1,2): d.getObject("S_BNO_stand_%d"%i).Label="BNO stand M3 x 8 | beside the BNO"
    d.BNO_Stand.Label="BNO stand, lifts straight out with the BNO on it (print 1)"
    d.READ_ME.Text="A21 | LIFT-OUT LEFT SPONSON\n\nA20 with the BNO stand screwed beside the BNO, so it lifts straight out with the BNO on it. See README.md in the A21 folder.\n"
    d.recompute(); d.saveAs(os.environ["NEW"]); log.write("ok %d -> %d invalid %s\n"%(n0,len(d.Objects),[o.Name for o in d.Objects if not o.isValid()]))
try: go()
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
