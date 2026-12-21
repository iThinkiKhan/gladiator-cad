"""A14 styling pass on A13: one continuous deck, one chamfer rule, one grille slot, corner bumpers, status lenses, end modules.
Env: BASE (A13 FCStd or folder of breps), OUT. STAGE = lids,end,panels (run side by side)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; BR=os.environ["BR"]+"/"; ST=os.environ.get("STAGE","lids,end,panels").split(",")
def g(n): s=Part.Shape(); s.importBrep(BR+n+".brep"); return s
def fz(l): return l[0].fuse(l[1:]).removeSplitter()
def bake(s):                             # FreeCAD 1.0 mirrors a shape that carries a placement to the wrong spot
    s=s.copy(); m=s.Placement.toMatrix(); s.Placement=A.Placement(); return s.transformed(m,True)
mir=lambda s: bake(s).mirror(V(39.5,0,0),V(1,0,0)); fwd=lambda s: bake(s).mirror(V(0,70.5,0),V(0,1,0))
def prism(p,vec): return Part.Face(Part.makePolygon([V(*q) for q in p]+[V(*p[0])])).extrude(V(*vec))
N={}
# ---- the rules
OUTER,SEAM=1.6,.8                        # outside edges, seam edges (45 degrees)
SW,SP_,LEAN=3.0,6.0,30                   # grille slot: width, pitch, lean
TOP,BOT=67.5,64.5; YR,YS,YS2,YF=-12.35,108.0,108.4,152.75       # deck rectangle and the one cross seam
def wedge(p,q,c,top=TOP):                # chamfer cutter along p>q, solid on the left side of the walk
    a,b=V(*p,0),V(*q,0); u=(b-a).normalize(); n=V(u.y,-u.x,0); a=a-u*6; L=(b-a).Length+6; e=.5
    P=[a+n*e+V(0,0,top-c-e),a+n*e+V(0,0,top+e),a-n*(c+e)+V(0,0,top+e)]
    return prism([tuple(k) for k in P],tuple(u*L))
def slab(pts,cs,z0=BOT):                 # convex, counter-clockwise
    s=prism([(x,y,z0) for x,y in pts],(0,0,TOP-z0)); m=len(pts)
    return s.cut([wedge(pts[i],pts[(i+1)%m],cs[i]) for i in range(m)])
def tab(x): return slab([(x-13,YR+8),(x-13,-19.5),(x-11,-21.5),(x+11,-21.5),(x+13,-19.5),(x+13,YR+8)],[OUTER]*5+[0],64.9)
def line(x0,x1,y=58.0): return prism([(x0,y-1.0,TOP),(x0,y,TOP-1.0),(x0,y+1.0,TOP),(x0,y+1,TOP+1),(x0,y-1,TOP+1)],(x1-x0,0,0))
def slot(L): 
    q=fz([box(-SW/2,-L/2,-10,SW/2,L/2,10),cyl(SW/2,20,(0,-L/2,-10)),cyl(SW/2,20,(0,L/2,-10))]); q.rotate(V(0,0,0),V(0,0,1),-LEAN); return q
def row(n,L): q=slot(L); return [q.translated(V((i-(n-1)/2)*SP_,0,0)) for i in range(n)]
FEET=[(-50,118),(-5.8,118),(-49.2,144),(-6.6,144)]
if "lids" in ST:
    LS=[(x,y) for x in (-55.8,-4.7) for y in (-4.5,98)]; SP=[(x,y) for x in (-49.3,-9.3) for y in (19.5,69.5)]
    X0,X1=-59.75,1.6
    L=slab([(X0+2,YR),(X1,YR),(X1,YS),(X0,YS),(X0,YR+2)],[OUTER,SEAM,SEAM,OUTER,OUTER])
    low=g("Main_Lid_L").common(box(-80,-40,50,20,120,BOT))
    L=fz([L,low,tab(-13)]).cut([cyl(2.3,5.6,(x,y,62.1)) for x,y in SP]+[cyl(1.8,9,(x,y,60)) for x,y in LS]+[cyl(3.15,3,(x,y,65.15)) for x,y in LS]+[line(-70,10)]).removeSplitter()
    n=slab([(X0,YS2),(X1,YS2),(X1,YF),(X0+2,YF),(X0,YF-2)],[SEAM,SEAM,OUTER,OUTER,OUTER])
    c=[box(-42.5,111.5,60,-13.3,135,70),box(-54.0,134.3,60,-1.8,143.9,70)]
    rb=lambda x0,y0,x1,y1: (lambda b:b.makeFillet(.5,[e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z)>.99]))(box(x0,y0,60,x1,y1,70))
    c+=[rb(x-4.7,136.6,x+4.7,149.2) for x in (-50,-5.8)]+[box(x-4.7,107,60,x+4.7,123.2,70) for x in (-50,-5.8)]
    n=n.cut(c).removeSplitter()
    b1,b2=[g("Cradle_L"+k).cut([cyl(1.8,12,(x,y,60)) for x,y in f]+[cyl(3.05,5,(x,y,66.1)) for x,y in f]) for k,f in (("1",FEET[2:]),("2",FEET[:2]))]
    for s,f in (("L",lambda q:q),("R",mir)):
        N["Main_Lid_"+s]=f(L); N["Nose_Lid_"+s]=f(n); N["Cradle_%s1"%s]=f(b1); N["Cradle_%s2"%s]=f(b2)
        for i,(x,y) in enumerate(FEET): N["S_Driver_bracket_%s%d"%(s,i+1)]=f(cyl(1.5,6,(x,y,60.1)).fuse(cyl(2.75,3,(x,y,66.1))).removeSplitter())
    # center lid: skin runs over the spine beam to the cross seam and back to the rear edge
    old=g("Battery_Lid"); C0,C1=2.2,76.8
    PEG=[(x,y) for x in (21.3,57.7) for y in (22.5,93.0)]; ACC=[(x,y) for x in (19.5,59.5) for y in (33.0,73.0)]
    let=[q for q in box(12,38,66,67,64,TOP).cut(old).Solids if q.BoundBox.ZMax>TOP-.01]; print("GG letters",len(let),[round(min(q.BoundBox.YMin for q in let),1),round(max(q.BoundBox.YMax for q in let),1),round(min(q.BoundBox.ZMin for q in let),2)])
    sk=slab([(C0,YR),(C1,YR),(C1,YS),(C0,YS)],[OUTER,SEAM,SEAM,SEAM]).cut(box(0,98.2,60,80,120,64.8))
    k=fz([sk,old.common(box(-5,-40,50,90,120,BOT)),tab(39.5)])
    k=k.cut([cyl(10.9,20,(39.5,113,55)),box(28.6,YS-.0,60,50.4,120,70)]+[cyl(2.3,7.8,(x,y,58.6)) for x,y in PEG]+[cyl(2.3,5.6,(x,y,62.1)) for x,y in ACC]+[cyl(1.85,6,(39.5,y,63)) for y in (4.5,9.2)]+[box(37.65,4.5,63,41.35,9.2,69)]+let+[line(-5,90)]).removeSplitter()
    N["Battery_Lid"]=k
    # front deck plate: slot open to the rear, so it lifts and slides off with the mast fitted
    PS=[(20.5,122),(58.5,122)]; FP=[(24.5,130),(54.5,130)]
    p=slab([(C0,YS2),(C1,YS2),(C1,YF),(C0,YF)],[SEAM,SEAM,OUTER,SEAM])
    N["Front_Deck_Plate"]=p.cut([cyl(10.4,9,(39.5,113,60)),box(29.1,100,60,49.9,113,70)]+[cyl(1.8,9,(x,y,60)) for x,y in FP+PS]+[cyl(3.1,3,(x,y,65.5)) for x,y in PS]).removeSplitter()
    for i in (1,2): N["S_Deck_plate_%d"%i]=g("S_Deck_plate_%d"%i).translated(V(0,0,-.4))
if "end" in ST:
    s=g("Sponson_L"); ENDS=(lambda q:q,fwd)
    # -- corner bumper: L that sits 2.5 in, stands 2.5 out; same part on all four corners
    ZB0,ZB1,LEG,D=41.6,51.0,16.0,2.5; CX,CY=-61.5,-25.5; SC=11.0; ZM=46.3
    def ell(d,o,e,z0,z1): return fz([box(CX-o,CY-o,z0,CX+LEG+e,CY+d,z1),box(CX-o,CY-o,z0,CX+d,CY+LEG+e,z1)])
    bk=[prism([(CX+2,CY+d,ZB0-4.5),(CX+2,CY+d,53),(CX+2,CY+d,53)],(1,0,0)) for d in ()]
    side=prism([(-59.5,0,41.5),(-59.5,0,52),(-51.3,0,52),(-51.3,0,45),(-55.8,0,40.6),(-58.4,0,40.6)],(0,15.0,0)).translated(V(0,-22.8,0))
    end=prism([(0,-23,41.6),(0,-23,52),(0,-15.2,52),(0,-15.2,43.6),(0,-17.2,41.6)],(14.0,0,0)).translated(V(-59.5,0,0))
    # -- end module: one opening, takes a grille, lens or port plate
    MX,MW,MH=-26.9,35.0,8.5; MZ=46.15; SEAT=CY+4.1; MS=(MX-14.6,MX+14.6); UZ=45.3; S3D=V(2,-4.9,.5)     # S3 slid back so its two USB ports line up with the opening
    pad=prism([(0,-23,41.9),(0,-22.8,52.6),(0,-14.6,52.6),(0,-14.6,44.4),(0,-17.1,41.9)],(MW+2,0,0)).translated(V(MX-MW/2-1,0,0))
    # -- status lens on the 45 degree face
    LU,LC=-42.0,V(-42.0,-17.486,59.364)
    def loc(q): return q.transformed(A.Placement(LC,A.Rotation(V(1,0,0),45)).toMatrix(),True)      # local x along the edge, y up the slope, z out
    lpad=loc(box(-17.5,-6.6,-8.4,15.5,6.6,-1.5)).cut([box(-80,-40,64.3,0,20,80),prism([(-60.65,-40,60.5),(-56.65,-40,64.5),(-56.65,-40,66),(-66,-40,66),(-66,-40,60.5)],(0,60,0))])
    add=[side,end,pad,lpad]; post=[cyl(4.5,33.0-20.5,(x+S3D.x,y+S3D.y,20.5)) for x,y in PO] if 0 else None
    cutb=[ell(D,3,.0,ZB0,ZB1)]
    cutb+=[cyl(2.3,5.7,(CX+SC,CY+D-.1,ZM),(0,1,0)),cyl(2.3,5.7,(CX+D-.1,CY+SC,ZM),(1,0,0))]
    cutm=[box(MX-MW/2,CY-1,MZ-MH/2,MX+MW/2,SEAT,MZ+MH/2),box(MX-12.1,CY,UZ-3.4,MX+12.1,-1,UZ+3.4)]+[cyl(1.4,4.4,(x,SEAT-.1,MZ),(0,1,0)) for x in MS]
    PO=[(-49,10.4),(-49,74.4),(-8.8,10.4),(-8.8,74.4)]                                              # old and new S3 posts
    s=s.cut([cyl(4.55,10.2,(x,y,22.4)) for x,y in PO]).removeSplitter()
    cutl=[loc(q) for q in [box(-14.6,-4.6,-2.6,14.6,4.6,3),box(-7,-3,-8,7,3,0),box(-8.6,-5.2,-9,8.6,5.2,-4.0)]+[cyl(1.4,4.4,(x,0,-7.0)) for x in (-11.6,11.6)]]
    v0=s.Volume; s=s.fuse([box(-61.5,99,44.9,-59.0,133,58.2)]).removeSplitter()                    # old rectangular vents closed
    s=s.fuse([f(q) for f in ENDS for q in add]).removeSplitter()
    vent=[]                                                                                       # family grille in the side wall
    M=A.Placement(V(-60.2,116,51.6),A.Rotation(V(0,-1,0),V(0,0,1),V(-1,0,0),"ZXY")).toMatrix()
    vent=[q.transformed(M,True).common(box(-64,90,40,-58.5,140,62)) for q in row(6,9.0)]
    print("GG vent box",vent[0].BoundBox)
    inside=box(-60,-30,22.3,0,150,40)
    s=s.fuse([cyl(4.5,33.0-22.3,(x+S3D.x,y+S3D.y,22.3)) for x,y in PO]).removeSplitter()
    s=s.cut([f(q) for f in ENDS for q in cutb+cutm+cutl]+vent+[cyl(2.3,6.5,(x+S3D.x,y+S3D.y,26.5)) for x,y in PO]).removeSplitter()
    for n in os.listdir(BR):
        if n.startswith(("S3","S_S3_board","I_S3_board")): N[n[:-5]]=g(n[:-5]).translated(S3D)
    N["ToF_Rear_L"]=Part.makeCompound(g("ToF_Rear_L").Solids[:3])          # soldered leads, no upright pins under the USB plugs
    N["USB_Plug_Room"]=Part.makeCompound([box(x-5.8,2.5-25,UZ-3.3,x+5.8,2.5,UZ+3.3) for x in (-32.9,-20.9)])
    print("GG sponson volume",round(v0),round(s.Volume),len(s.Solids))
    N["Sponson_L"]=s
    # right tub differs inside, so it gets the same operations on its own solid
    r=mir(g("Sponson_R")); vent_r=[fwd(q) for q in vent]
    r=r.fuse([fwd(box(-61.5,99,44.9,-59.0,133,58.2))]).removeSplitter().fuse([f(q) for f in ENDS for q in add]).removeSplitter()
    N["Sponson_R"]=mir(r.cut([f(q) for f in ENDS for q in cutb+cutm+cutl]+vent_r).removeSplitter())
    # bumper part
    c=.15; b=ell(D-c,2.5,-c,ZB0+c,ZB1-.4)      # more room on top: that ledge prints as a 2.5 overhang
    b=b.cut([box(CX+D-c,CY+D-c,30,0,0,60)])
    Z0,Z1=ZB0+c,ZB1-.4; O=CX-2.5; P=CY-2.5; E=.5
    k=[prism([(O-E,P-E,30),(O+4,P-E,30),(O-E,P+4,30)],(0,0,30))]                                    # corner
    for z,sg in ((Z0,1),(Z1,-1)):                                                                 # long edges, 1.6
        k+=[prism([(-70,P-E,z-sg*E),(-70,P+OUTER+E,z-sg*E),(-70,P-E,z+sg*(OUTER+E))],(40,0,0)),prism([(O-E,-40,z-sg*E),(O+OUTER+E,-40,z-sg*E),(O-E,-40,z+sg*(OUTER+E))],(0,40,0))]
    xe,ye=CX+LEG-c,CY+LEG-c
    k+=[prism([(xe+E,P-E,30),(xe+E,P+OUTER+E,30),(xe-OUTER-E,P-E,30)],(0,0,30)),prism([(O-E,ye+E,30),(O+OUTER+E,ye+E,30),(O-E,ye-OUTER-E,30)],(0,0,30))]
    k+=[cyl(1.8,12,(CX+SC,P-1,ZM),(0,1,0)),cyl(3.1,4.1,(CX+SC,P-1,ZM),(0,1,0)),cyl(1.8,12,(O-1,CY+SC,ZM),(1,0,0)),cyl(3.1,4.1,(O-1,CY+SC,ZM),(1,0,0))]
    b=b.cut(k).removeSplitter()
    bs=[cyl(1.5,6,(CX+SC,P+3.1,ZM),(0,1,0)).fuse(cyl(2.75,3,(CX+SC,P+.1,ZM),(0,1,0))).removeSplitter(),cyl(1.5,6,(O+3.1,CY+SC,ZM),(1,0,0)).fuse(cyl(2.75,3,(O+.1,CY+SC,ZM),(1,0,0))).removeSplitter()]
    bi=[cyl(2.25,5,(CX+SC,CY+D,ZM),(0,1,0)).cut(cyl(1.5,9,(CX+SC,CY,ZM),(0,1,0))),cyl(2.25,5,(CX+D,CY+SC,ZM),(1,0,0)).cut(cyl(1.5,9,(CX,CY+SC,ZM),(1,0,0)))]
    # module plates, 2.6 thick, 1.5 below the face so ports and slots sit recessed
    pl=box(MX-MW/2+c,SEAT-2.6,MZ-MH/2+c,MX+MW/2-c,SEAT,MZ+MH/2-c)
    sc=[cyl(1.3,9,(x,SEAT-6,MZ),(0,1,0)) for x in MS]+[cyl(2.1,5,(x,SEAT-6,MZ),(0,1,0)) for x in MS]
    ed=[prism([(-60,SEAT-2.6-E,MZ+sg*(MH/2-c+E)),(-60,SEAT-2.6-E,MZ+sg*(MH/2-c-SEAM-E)),(-60,SEAT-2.6+SEAM+E,MZ+sg*(MH/2-c+E))],(80,0,0)) for sg in (1,-1)]
    pl=pl.cut(sc+ed).removeSplitter()
    gr=[]
    for q in row(4,2.6): gr.append(q.transformed(A.Placement(V(MX,SEAT,MZ),A.Rotation(V(1,0,0),90)).toMatrix(),True))
    usb=lambda x: [box(x-4.75,SEAT-9,MZ-1.9,x+4.75,SEAT+9,MZ+1.9),box(x-6.2,SEAT-1.4,MZ-3.3,x+6.2,SEAT+9,MZ+3.3)]
    grille=pl.cut(gr).removeSplitter(); one=pl.cut(usb(MX)).removeSplitter(); two=pl                                 # USB cover: solid, take it off to plug the S3 in
    ms=[cyl(1,5,(x,SEAT-1.0,MZ),(0,1,0)).fuse(cyl(1.9,1.5,(x,SEAT-2.5,MZ),(0,1,0))).removeSplitter() for x in MS]; mi=[cyl(1.5,3,(x,SEAT,MZ),(0,1,0)).cut(cyl(1,9,(x,SEAT-3,MZ),(0,1,0))) for x in MS]
    ln=box(-14.45,-4.45,-2.6,14.45,4.45,0).fuse(box(-6.85,-2.85,-3.9,6.85,2.85,-2.5)).removeSplitter().cut([cyl(1.3,9,(x,0,-6)) for x in (-11.6,11.6)]+[cyl(2.1,5,(x,0,-1.6)) for x in (-11.6,11.6)])
    ln=loc(ln); ls=[loc(cyl(1,5,(x,0,-6.6)).fuse(cyl(1.9,1.5,(x,0,-1.6))).removeSplitter()) for x in (-11.6,11.6)]; li=[loc(cyl(1.5,3,(x,0,-5.6)).cut(cyl(1,9,(x,0,-9)))) for x in (-11.6,11.6)]
    led=loc(box(-8.3,-5,-4.4,8.3,5,-4.05).fuse(box(-2.5,-2.5,-4.1,2.5,2.5,-4.0)).removeSplitter()) if 0 else loc(box(-8.3,-5,-6.2,8.3,5,-5.8)).fuse(loc(box(-2.5,-2.5,-5.8,2.5,2.5,-4.2))).removeSplitter()
    for sd,f in (("L",lambda q:q),("R",mir)):
        for en,h in (("Rear",ENDS[0]),("Front",ENDS[1])):
            t=lambda q: f(h(q)); w=en+"_"+sd
            N["Bumper_"+w]=t(b); N["Status_Lens_"+w]=t(ln); N["Status_LED_"+w]=t(led)
            N[("Grille_Plate_" if en=="Front" else "Port_Plate_")+w]=t(grille if en=="Front" else two if sd=="L" else one)
            for i in (0,1): 
                for nm,A_,B_ in (("Bumper",bs,bi),("Module",ms,mi),("Lens",ls,li)): N["S_%s_%s_%d"%(nm,w,i+1)]=t(A_[i]); N["I_%s_%s_%d"%(nm,w,i+1)]=t(B_[i])
if "panels" in ST:
    fp=g("Front_Panel"); fp=fp.common(box(-5,130,-5,90,160,64.4)).removeSplitter()
    v0=fp.Volume; b0=fp.BoundBox
    H=[]
    for f in fp.Faces:
        if f.Surface.TypeId=="Part::GeomCylinder" and abs(f.Surface.Axis.y)>.9 and f.Surface.Radius<1.6 and 22<f.Surface.Center.x<56 and f.BoundBox.YMax>150.5: H.append(f)
    H=[cyl(f.Surface.Radius,1.9,(f.Surface.Center.x,149.1,f.Surface.Center.z),(0,1,0)) for f in H]
    print("GG speaker holes",len(H),[round(k,1) for k in (min(q.BoundBox.XMin for q in H),max(q.BoundBox.XMax for q in H),min(q.BoundBox.ZMin for q in H),max(q.BoundBox.ZMax for q in H),min(q.BoundBox.YMin for q in H))])
    x0,x1,z0,z1=min(q.BoundBox.XMin for q in H),max(q.BoundBox.XMax for q in H),min(q.BoundBox.ZMin for q in H),max(q.BoundBox.ZMax for q in H)
    plug=[cyl(q.BoundBox.XLength/2+.05,1.9,(q.BoundBox.Center.x,149.1,q.BoundBox.Center.z),(0,1,0)) for q in H]
    fp=fp.fuse(plug).removeSplitter(); cx,cz=(x0+x1)/2,(z0+z1)/2; sl=[]
    for zz in (cz+7.6,cz-7.6):
        for q in row(5,9.0): sl.append(q.transformed(A.Placement(V(cx,152,zz),A.Rotation(V(1,0,0),90)).toMatrix(),True).common(box(0,146,0,80,156,70)))
    fp=fp.cut(sl+[prism([(x,151.5,-5),(x,151-SEAM-.5,-5),(x-sg*(SEAM+1),151.5,-5)],(0,0,80)) for x,sg in ((76.6+.5,1),(2.4-.5,-1))]).removeSplitter()
    N["Front_Panel"]=max(fp.Solids,key=lambda q:q.Volume); print("GG front panel",round(v0),round(fp.Volume),len(fp.Solids))
    rp=g("Rear_Panel"); Y=-12.4; Z=49.5; e=.5
    fr=box(2.4,Y,1,76.6,Y+1.9,Z).cut(box(4.3,Y-1,-2,74.7,Y+3,Z-1.9)); rp=rp.fuse(fr).removeSplitter()
    rp=rp.cut([prism([(2.4-e,Y-e,-3),(2.4+SEAM+e,Y-e,-3),(2.4-e,Y+SEAM+e,-3)],(0,0,60)),prism([(76.6+e,Y-e,-3),(76.6-SEAM-e,Y-e,-3),(76.6+e,Y+SEAM+e,-3)],(0,0,60)),prism([(0,Y-e,Z+e),(0,Y+OUTER+e,Z+e),(0,Y-e,Z-OUTER-e)],(80,0,0))]).removeSplitter(); N["Rear_Panel"]=rp
    # skirt screws: M3 x 6 button head, seat 0.4 deeper, so the head ends 0.35 under the skirt face
    for s_,x,sg in (("L",-60.0,1),("R",139.0,-1)):
        k=g("Skirt_"+s_); N["Skirt_"+s_]=k.cut([cyl(3.05,3,(x,y,26),(-sg,0,0)) for y in (43,98)]).removeSplitter()
        for y in (43,98): N["S_Skirt_m60p4_%d_26_%s"%(y,s_)]=cyl(1.5,6,(x,y,26),(sg,0,0)).fuse(cyl(2.75,1.65,(x,y,26),(-sg,0,0))).removeSplitter()
for n,s in N.items():
    b=s.BoundBox; ok=s.isValid() and (len(s.Solids)==1 or n.startswith(("S3","ToF","USB")))
    if not n.startswith(("S_","I_")) or not ok: print("GG %-26s %s solids %d  %.1f:%.1f %.1f:%.1f %.1f:%.1f  %.1f cm3 %s"%(n,s.isValid(),len(s.Solids),b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax,s.Volume/1000,"" if ok else "<<<<< "+str([round(q.Volume,2) for q in s.Solids])),flush=True)
    s.exportBrep(OUT+n+".brep")
json.dump({"new":list(N),"remove":[]},open(OUT+"parts_%s.json"%"".join(ST),"w"))
