"""A20 = A19 FCStd with the cleared sponsons, S3 tray, BNO stand and their hardware. Env: M (A19), OUT (breps), NEW. freecad under xvfb-run."""
import os,traceback,FreeCAD as A,FreeCADGui as G,Part
O=os.environ["OUT"]+"/"; log=open(O+"asm.txt","w")
def go():
    d=A.openDocument(os.environ["M"]); n0=len(d.Objects)
    def br(n): s=Part.Shape(); s.importBrep(O+n+".brep"); return s
    def put(o,n): o.Placement=A.Placement(); o.Shape=br(n)
    put(d.Sponson_L,"Sponson_L")
    d.Sponson_L.Label="Left tub | plain floor, mounts for the S3 tray and BNO stand"
    body=d.Sponson_L.InList[0]; hw=d.getObject("S_Bus_rail_1").InList[0]; cs=d.getObject("S_Bus_rail_1").ViewObject.ShapeColor; ci=d.getObject("I_Bus_rail_1").ViewObject.ShapeColor
    vis=d.getObject("S_Bus_rail_1").ViewObject.Visibility
    for o in [o.Name for o in d.Objects if o.Name.startswith(("S_Bus_rail","I_Bus_rail","S_S3_board","I_S3_board"))]: d.removeObject(o)
    def new(n,l,g,c,v=True): o=d.addObject("Part::Feature",n); o.Shape=br(n); o.Label=l; g.addObject(o); o.ViewObject.ShapeColor=c; o.ViewObject.Visibility=v
    dark=d.Pi_Tray.ViewObject.ShapeColor
    new("S3_Tray","S3 tray, lifts out with the S3 on it (print 1)",body,dark); new("BNO_Stand","BNO stand, also holds the front of the rail (print 1)",body,dark)
    for i in range(1,5): new("S_S3_board_%d"%i,"S3 board M3 x %d"%(12 if i==2 else 6)+(" | also holds the tray" if i==2 else ""),hw,cs,vis); new("I_S3_board_%d"%i,"S3 board M3 heat-set insert | "+("in the tub" if i==2 else "in the tray"),hw,ci,vis)
    new("S_S3_tray","S3 tray M3 x 8",hw,cs,vis); new("I_S3_tray","S3 tray M3 heat-set insert | in the tub",hw,ci,vis)
    for i in (1,2): new("S_BNO_stand_%d"%i,"BNO stand M3 x 8 | under the BNO",hw,cs,vis); new("I_BNO_stand_%d"%i,"BNO stand M3 heat-set insert | in the tub",hw,ci,vis)
    d.READ_ME.Text="A20 | LIFT-OUT LEFT SPONSON\n\nA19 with the S3, I2C rail and BNO on two lift-out parts instead of posts molded into the left sponson. The right sponson is unchanged. See README.md in the A20 folder.\n"
    d.recompute(); d.saveAs(os.environ["NEW"]); log.write("ok %d -> %d invalid %s\n"%(n0,len(d.Objects),[o.Name for o in d.Objects if not o.isValid()]))
try: go()
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
