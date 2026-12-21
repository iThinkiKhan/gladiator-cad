# Shared parts for the 2026-12-20 ground-up body concepts (Claude). Read-only use of geometry exported from the master.
import FreeCAD as A, FreeCADGui as G, Part, os, json, math, time
V = A.Vector
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
BREP = "/home/buralien/scratch_claude/ground_up/brep/"
T0 = time.time()
# ---- frame of reference (mm): +Y front, +X right, Z0 underside of aluminium deck ----
MAST = (39.5, 113.0)
AXZ = -16.5                                  # motor axis height (R9 chassis reference)
DRIVE = {"L": 120.0, "R": 21.0}              # drive-wheel axes = motor axes (R9 chassis reference)
IDLER = {"L": 14.0, "R": 127.0}              # 106 mm from the drive axle: measured by Jim 2026-12-20
HUBX = -53.0                                 # deck edge to hub face 53: measured by Jim 2026-12-20
R_TRK, FLOOR = 28.5, -45.0                   # deck underside to floor 45: measured by Jim; radius follows from it
HT = 64.5                                    # rail top: r6 was 54.5, raised 10
ARCH = 44.0                                  # arch underside: r6 was 24
FEND = 20.0                                  # sponson floor
OUTX = -62.0                                 # outer face of the left sponson
W = 2.4
COL = dict(frame=(.93,.55,.13), spon=(.42,.50,.32), lid=(.16,.47,.56), enc=(.80,.20,.70), elec=(.15,.15,.17), drv=(.62,.64,.68),
           pwr=(.13,.40,.20), hub=(.35,.25,.65), track=(.13,.13,.14), wheel=(.62,.64,.66), metal=(.74,.76,.80), lock=(.85,.15,.15),
           cell=(.95,.80,.10), hold=(.22,.22,.24), beam=(1.,.62,.20), spk=(.75,.30,.25), cas=(.30,.55,.65), roof=(.30,.36,.24))

def box(x0,y0,z0,x1,y1,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,h,p,d=(0,0,1)): return Part.makeCylinder(r,h,V(*p),V(*d))
def fuse(s):
    r=s[0]
    if len(s)>1: r=r.fuse(list(s[1:]))
    return r.removeSplitter()
def cut(a,b): return a.cut(Part.makeCompound(list(b)))
def prism_x(pts,x0,x1):                       # polygon in (Y,Z), extruded along X
    w=Part.makePolygon([V(x0,y,z) for y,z in pts]+[V(x0,*pts[0])]); return Part.Face(w).extrude(V(x1-x0,0,0))
def prism_y(pts,y0,y1):                       # polygon in (X,Z), extruded along Y
    w=Part.makePolygon([V(x,y0,z) for x,z in pts]+[V(pts[0][0],y0,pts[0][1])]); return Part.Face(w).extrude(V(0,y1-y0,0))
def mir(s): return s.mirror(V(39.5,0,0),V(1,0,0))
def brep(n):
    s=Part.Shape(); s.importBrep(BREP+n+".brep"); return s

class Doc:
    def __init__(self,name):
        self.name=name; self.d=A.newDocument(name); self.items={}; self.pts={}; self.shots={}; self.log=[]
        G.getMainWindow().resize(1900,1450)
    def add(self,n,s,col,tr=0,kind="piece",label=None,lines=True):
        o=self.d.addObject("Part::Feature",n); o.Shape=s
        if label: o.Label=label
        v=o.ViewObject; c=COL[col] if isinstance(col,str) else col
        m=A.Material(); m.DiffuseColor=tuple(c)+(0.,) if len(c)==3 else c; m.AmbientColor=(.25,.25,.25,0.); m.SpecularColor=(0.,0.,0.,0.); m.Shininess=0.0; m.Transparency=tr/100.0
        try: v.ShapeAppearance=(m,)
        except Exception: v.ShapeColor=c
        v.LineColor=tuple(x*.45 for x in c); v.Transparency=tr; v.DisplayMode="Flat Lines" if lines else "Shaded"
        self.items[n]=dict(o=o,s=s,kind=kind); return s
    def P(self,*a):
        s=" ".join(str(x) for x in a); self.log.append(s); print("GG",s,flush=True)
    def view(self):
        return G.getDocument(self.d.Name).activeView()
    def shot(self,name,dirv,hide=(),only=None,focus=None,height=None,sect=None,moves=None,size=(1700,1300),trans=None,force=False):
        """hide = name prefixes; sect = half-space box to keep; moves = {prefix:(dx,dy,dz)}"""
        back=[]
        for n,it in self.items.items():
            o=it["o"]; vis=not any(n.startswith(h) for h in hide) and (only is None or any(n.startswith(h) for h in only))
            vis=vis and not (only is not None and any(n.startswith(h) for h in hide))
            o.ViewObject.Visibility=vis
            if not vis: continue
            s=it["s"]; ch=False
            if sect is not None and not (it["kind"]=="deco") and not n.startswith("NOSEC"):
                b=s.BoundBox; kb=sect.BoundBox
                if not b.intersect(kb): o.ViewObject.Visibility=False; continue
                if force or not kb.isInside(b):
                    try: s=Part.makeCompound([x.common(sect) for x in s.Solids]); ch=True
                    except Exception as e: self.P("sect",n,e)
            for k,m in (moves or {}).items():
                if n.startswith(k): s=s.copy(); s.translate(V(*m)); ch=True
            if trans and any(n.startswith(k) for k in trans): back.append((o,"T",o.ViewObject.Transparency)); o.ViewObject.Transparency=trans[[k for k in trans if n.startswith(k)][0]]
            if ch: o.Shape=s; back.append((o,"S",it["s"]))
        vw=self.view(); d=V(*dirv).normalize(); up=V(0,0,1) if abs(d.z)<.99 else V(0,1,0)
        r=d.cross(up).normalize(); u=r.cross(d).normalize()
        vw.setCameraType("Orthographic"); vw.setCameraOrientation(A.Rotation(r,u,d*-1,"ZXY")); vw.fitAll()
        if focus:
            c=vw.getCameraNode(); c.position.setValue(focus[0]-d.x*900,focus[1]-d.y*900,focus[2]-d.z*900); c.focalDistance.setValue(900); c.height.setValue(height)
        G.updateGui(); vw.redraw(); G.updateGui(); w,h=vw.getSize(); fn=HERE+name+".png"; vw.saveImage(fn,w,h,"White")
        self.shots[name]=dict(file=name+".png",size=[w,h],pts={k:list(vw.getPointOnScreen(V(*p))) for k,p in self.pts.items()})
        for o,k,val in back:
            if k=="S": o.Shape=val
            else: o.ViewObject.Transparency=val
        self.P("shot",name,"%.0fs"%(time.time()-T0))
    def clash(self,ignore=()):
        ks=[k for k in self.items if self.items[k]["kind"] in("piece","ref","elec")]; bad=[]
        ig=lambda a,b: any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p,q in ignore)
        for i,a in enumerate(ks):
            for b in ks[i+1:]:
                if self.items[a]["kind"]=="ref" and self.items[b]["kind"]=="ref" or ig(a,b): continue
                sa,sb=self.items[a]["s"],self.items[b]["s"]
                if not sa.BoundBox.intersect(sb.BoundBox): continue
                v=0
                for x in sa.Solids:
                    for y in sb.Solids:
                        if x.BoundBox.intersect(y.BoundBox): v+=x.common(y).Volume
                if v>1: bad.append((a,b,round(v)))
        self.P("CLASH",bad or "none")
        for k,it in self.items.items():
            if it["kind"]!="beam": continue
            hit=[]
            for q,jt in self.items.items():
                if jt["kind"] in("piece","ref") and jt["s"].BoundBox.intersect(it["s"].BoundBox):
                    v=sum(x.common(it["s"]).Volume for x in jt["s"].Solids if x.BoundBox.intersect(it["s"].BoundBox))
                    if v>1: hit.append((q,round(v)))
            self.P("BEAM",k,"blocked by",hit or "nothing")
        return bad
    def bed(self):
        r={}
        for k,it in self.items.items():
            if it["kind"]!="piece": continue
            b=it["s"].BoundBox; dims=(b.XLength,b.YLength,b.ZLength); s=sorted(dims)
            r[k]=dict(dims=[round(x,1) for x in dims],ok=s[2]<=220 or (s[2]<=250 and s[1]<=220),solids=len(it["s"].Solids),valid=it["s"].isValid(),cm3=round(it["s"].Volume/1000,1))
            self.P("bed",k,r[k])
        return r
    def finish(self,extra):
        extra.update(shots=self.shots,log=self.log); json.dump(extra,open(HERE+self.name+".json","w"),indent=1)
        self.d.recompute()
        for it in self.items.values(): it["o"].ViewObject.Visibility=True
        self.d.saveAs(HERE+self.name+".FCStd"); self.P("saved %.0fs"%(time.time()-T0)); os._exit(0)

def track(side):
    d,i=DRIVE["L"],IDLER["L"]; r=R_TRK-2
    y0,y1=min(d,i),max(d,i)
    def stad(rr,x0,x1): return fuse([box(x0,y0,AXZ-rr,x1,y1,AXZ+rr),cyl(rr,x1-x0,(x0,y0,AXZ),(1,0,0)),cyl(rr,x1-x0,(x0,y1,AXZ),(1,0,0))])
    belt=stad(r,-51,-6).cut(stad(r-2.2,-52,-5)); L=y1-y0; per=2*L+2*math.pi*r; n=46; cl=[]
    for k in range(n):
        s=k*per/n
        if s<L: p,a=(y0+s,AXZ+r),0
        elif s<L+math.pi*r: t=(s-L)/r; p,a=(y1+r*math.sin(t),AXZ+r*math.cos(t)),-t
        elif s<2*L+math.pi*r: p,a=(y1-(s-L-math.pi*r),AXZ-r),math.pi
        else: t=(s-2*L-math.pi*r)/r; p,a=(y0-r*math.sin(t),AXZ-r*math.cos(t)),math.pi-t
        c=box(-51,-1.3,0,-6,1.3,2.0); c.rotate(V(0,0,0),V(1,0,0),math.degrees(a)); c.translate(V(0,p[0],p[1])); cl.append(c)
    dw=[cyl(24,3.5,(-53,d,AXZ),(1,0,0)).cut(cyl(18.5,5,(-54,d,AXZ),(1,0,0))), cyl(11.1,17,(-53,d,AXZ),(1,0,0)).cut(cyl(5.65,10.6,(-53,d,AXZ),(1,0,0)))]
    for k in range(9):
        b=box(-52.5,-2.2,10.5,-50,2.2,19.5); b.rotate(V(0,0,0),V(1,0,0),k*40); b.translate(V(0,d,AXZ)); dw.append(b)
    for k in range(19):
        b=box(-52.5,-1.7,23.5,-50,1.7,27.2); b.rotate(V(0,0,0),V(1,0,0),k*360/19); b.translate(V(0,d,AXZ)); dw.append(b)
    iw=[cyl(24,4,(-52.5,i,AXZ),(1,0,0)).cut(cyl(5,6,(-53,i,AXZ),(1,0,0))),cyl(5,3,(-49.5,i,AXZ),(1,0,0))]
    t=Part.makeCompound([belt]+cl); w=Part.makeCompound(dw); u=Part.makeCompound(iw)
    if side=="R":                              # right side: drive wheel at the rear
        m=A.Matrix(); 
        def rr(s): s=s.copy(); s.rotate(V(39.5,70.5,0),V(0,0,1),180); s.translate(V(0,0.0,0)); return s
        t,w,u=rr(t),rr(w),rr(u); 
    return t,w,u

def refs(D,head=True,cells=True):
    for s in "LR":
        t,w,u=track(s); D.add("Track_"+s,t,"track",kind="ref"); D.add("DriveWheel_"+s,w,"wheel",kind="ref"); D.add("Idler_"+s,u,(.45,.46,.48),kind="ref")
        D.P("drive wheel",s,"axis Y %.1f"%w.BoundBox.Center.y)
    D.add("Deck",brep("Ref_ChassisDeck"),"metal",kind="ref")
    for n in ("R9_LeftMotor","R9_RightMotor"): D.add(n,brep(n),"metal",kind="ref")
    for n in ("R9_P01","R9_P06","R9_USBPort"): D.add(n,brep(n),"cas",kind="ref",label=n+" power cassette, unchanged")
    h=box(0,21,2,79,96.5,21.5)
    for k in range(4): h=h.cut(box(.6+19.7*k,24,4,19.1+19.7*k,93.5,30))
    D.add("Holder",h,"hold",kind="ref")
    for k in range(4): D.add("Cell_%d"%k,cyl(9.2,65,(9.9+19.73*k,26.2,13.2),(0,1,0)),"cell",kind="ref")
    D.add("Mast",brep("Mast_Tube_v2"),"metal",kind="ref")
    if head:
        for n,c in (("Neck_Main",(.55,.57,.60)),("Pan_Servo_Carriage",(.55,.57,.60)),("SG90_Pan_Reference",(.2,.3,.85)),("Pan_Drive_Pulley",(.55,.57,.60)),
                    ("Pan_Rotor",(.62,.64,.67)),("Pan_Raised_Pedestal",(.55,.57,.60)),("Tilt_Yoke",(.55,.57,.60)),("SG90_Tilt_Reference",(.2,.3,.85)),
                    ("GH44_Tilt_Receiver",(.62,.64,.67)),("GH44_Dual_Carrier",(.4,.42,.45)),("Rear_Display_Frame",(.4,.42,.45)),("Camera_Cover",(.4,.42,.45)),("ToF_Sensor_Frame",(.4,.42,.45))):
            D.add("Head_"+n,brep(n),c,kind="deco")

def driver(cx,cy,zb):                          # BTS7960 flat, fins up: board 49.5 x 51, terminals under, fins 28 over
    p=[box(cx-24.75,cy-25.5,zb,cx+24.75,cy+25.5,zb+1.6)]
    f=[box(cx-20,cy-16,zb+1.6,cx+20,cy+16,zb+5)]+[box(cx-20+k*5.5,cy-16,zb+5,cx-18.5+k*5.5,cy+16,zb+29.6) for k in range(8)]
    t=[box(cx-18,cy-25,zb-11,cx+18,cy-15,zb),box(cx-12,cy+18,zb-9,cx+12,cy+24,zb)]
    return Part.makeCompound(p+t),Part.makeCompound(f)
def s3(x0,y0,z0):
    p=[box(x0,y0,z0,x0+48,y0+74,z0+1.6),box(x0+10,y0+6,z0+9,x0+38,y0+68,z0+10.6),box(x0+14,y0+48,z0+10.6,x0+34,y0+68,z0+14),
       box(x0+2,y0+8,z0+1.6,x0+9,y0+66,z0+12),box(x0+39,y0+8,z0+1.6,x0+46,y0+66,z0+12),box(x0+14,y0+2,z0+10.6,x0+22,y0+10,z0+14),box(x0+26,y0+2,z0+10.6,x0+34,y0+10,z0+14)]
    return Part.makeCompound(p)
def pdb(x0,y0,z0,a=40,b=60):
    return Part.makeCompound([box(x0,y0,z0,x0+a,y0+b,z0+1.6)]+[box(x0+3,y0+4+k*11,z0+1.6,x0+11,y0+13+k*11,z0+12) for k in range(5)]+[box(x0+a-11,y0+4+k*11,z0+1.6,x0+a-3,y0+13+k*11,z0+12) for k in range(5)]+[cyl(5,16,(x0+a/2,y0+14,z0+1.6)),cyl(5,16,(x0+a/2,y0+34,z0+1.6))])
def hub(x0,y0,z0,up=True):                    # 37 x 60 board: C6 + BNO085; standing upright across the rear bay
    if up: return Part.makeCompound([box(x0,y0,z0,x0+60,y0+1.6,z0+37),box(x0+6,y0+1.6,z0+12,x0+27,y0+6,z0+30),box(x0+36,y0+1.6,z0+8,x0+51,y0+5,z0+34)])

TOFH=13.5
def tof(D,side,yf,zf,sgn,tilt=20.0):
    cx=-27.0 if side=="L" else 106.0; a=math.radians(tilt); ax=V(0,sgn*math.sin(a),-math.cos(a)); f=V(cx,yf,zf)
    pl=A.Placement(f,A.Rotation(V(0,0,-1),ax))
    b=box(-12.5,-6.5,0,12.5,6.5,1.6).fuse([box(-2.5,-1.5,-1,2.5,1.5,0)]); b.Placement=pl
    s=box(-13.3,-7.3,-2,13.3,7.3,9); s.Placement=pl
    w=Part.makeCone(6,6+26*math.tan(math.radians(TOFH+3)),26,V(0,0,1),V(0,0,-1)); w.Placement=pl
    c=Part.makeCone(0,300*math.tan(math.radians(TOFH)),300,f,ax).common(box(-400,-400,FLOOR,500,600,200))
    k=side+("F" if sgn>0 else "B")
    D.add("ToF_"+k,b,"enc",kind="elec"); D.add("Beam_"+k,c,"beam",tr=68,kind="beam",lines=False)
    fb=c.common(box(-400,-400,FLOOR,500,600,FLOOR+.5)).BoundBox; D.P("ToF",k,"tilt",tilt,"spot Y %.0f..%.0f X %.0f..%.0f"%(fb.YMin,fb.YMax,fb.XMin,fb.XMax))
    return [s,w]

def frame(D,wide=False,name="Frame"):
    """raised spine: two arch rails + low mast socket + top shelf. Feet at the proven V2 holes."""
    H=HT; parts=[box(2,0,2,9,140,H),box(70,0,2,77,140,H)]
    parts+=[box(2,0,ARCH,77,7,H),                      # rear cross beam
            box(2,98.5,H-10,77,140,H),                 # mast shelf
            cyl(17,20,(*MAST,2)),box(2,108,2,77,118,9), # low socket + tie across
            cyl(16,H-2,(*MAST,2)).common(box(0,0,H-30,79,140,H))]
    for x,y in ((8.7,10),(10.3,127),(70.3,10),(68.7,127)): parts.append(cyl(6.2,6,(x,y,2)))
    f=fuse(parts)
    c=[]
    for x0 in (1,69.5):
        c.append(prism_x([(17.5,1),(17.5,ARCH-7),(24.5,ARCH),(93,ARCH),(100,ARCH-7),(100,1)],x0,x0+8.5))
    c+=[cyl(10.2,80,(*MAST,4)),box(-5,20.4,1,84,97,22.4)]
    for x,y in ((8.7,10),(10.3,127),(70.3,10),(68.7,127)): c+=[cyl(1.7,12,(x,y,-1)),cyl(3.6,80,(x,y,8))]
    c+=[cyl(1.7,90,(-5,113,13),(1,0,0)),cyl(4,25,(-5,113,13),(1,0,0)),cyl(4,25,(59,113,13),(1,0,0))]
    c+=[cyl(5,30,(20,106,H-15)),cyl(5,30,(59,106,H-15))]   # wire passes beside the mast
    f=cut(f,c)
    sol=sorted(f.Solids,key=lambda s:-s.Volume)
    if len(sol)>1: D.P("frame loose bits dropped",[round(s.Volume) for s in sol[1:]])
    return sol[0]

def twistlock(D,zb):
    """V-groove in the FRONT of the mast + a V shoe pushed by one M3 from the front: no play left. zb = deck top."""
    x,y=MAST; col=fuse([cyl(17,17,(x,y,zb)),box(x-9,y+6,zb,x+9,y+25,zb+17),box(x-25,y-7,zb,x+25,y+7,zb+5)])
    col=cut(col,[cyl(10.2,40,(x,y,zb-5)),box(x-4.1,y+5,zb+3,x+4.1,y+17,zb+14),cyl(1.7,40,(x,y+1,zb+8.5),(0,1,0)),box(x-2.9,y+19,zb+5.7,x+2.9,y+21.8,zb+30),
                 cyl(1.7,20,(x-21,y,zb-5)),cyl(1.7,20,(x+21,y,zb-5)),cyl(3.2,20,(x-21,y,zb+3.5)),cyl(3.2,20,(x+21,y,zb+3.5))])
    v=prism_z([(x-3.9,y+16.5),(x+3.9,y+16.5),(x+3.9,y+10.3),(x+2,y+9.9),(x,y+8.0),(x-2,y+9.9),(x-3.9,y+10.3)],zb+3.3,zb+13.7)
    scr=fuse([cyl(1.5,13,(x,y+16.5,zb+8.5),(0,1,0)),cyl(2.75,3,(x,y+28,zb+8.5),(0,1,0))])
    return col,v,scr
def prism_z(pts,z0,z1):
    w=Part.makePolygon([V(x,y,z0) for x,y in pts]+[V(pts[0][0],pts[0][1],z0)]); return Part.Face(w).extrude(V(0,0,z1-z0))
def groove(z0,z1):
    x,y=MAST; return prism_z([(x-2.6,y+10.6),(x+2.6,y+10.6),(x,y+7.9)],z0,z1)

def cheek(side):
    """encoder option 1: sensor facing the drive hub from outside, on a plate hung from the sponson. Built for L, mirrored through the centre for R."""
    d=DRIVE["L"]; 
    pl=fuse([box(OUTX,d-16,-18,OUTX+3,d+16,34),cyl(16,3,(OUTX,d,AXZ),(1,0,0))])
    rim=cyl(16,3.2,(OUTX+3,d,AXZ),(1,0,0)).cut(box(OUTX,d-12.2,AXZ-12.2,OUTX+9,d+12.2,AXZ+12.2))
    p=fuse([pl,rim]).cut(Part.makeCompound([box(OUTX-1,d-9.7,24.0,OUTX+4,d-6.3,31),box(OUTX-1,d+6.3,24.0,OUTX+4,d+9.7,31),box(OUTX+2,d-3,AXZ+11,OUTX+4,d+3,30)]))
    br=Part.makeCompound([box(OUTX+3.2,d-11.5,AXZ-11.5,OUTX+4.8,d+11.5,AXZ+11.5),box(OUTX+4.8,d-2.5,AXZ-3,OUTX+5.8,d+2.5,AXZ+3)])
    mg=Part.makeCompound([cyl(5.6,11.3,(-51.8,d,AXZ),(1,0,0)),cyl(2,0.4,(-52.2,d,AXZ),(1,0,0))])
    sc=Part.makeCompound([cyl(2.75,2.2,(OUTX-2.2,d-8,27.5),(1,0,0)),cyl(2.75,2.2,(OUTX-2.2,d+8,27.5),(1,0,0))])
    r=[p,br,mg,sc]
    if side=="R": r=[turn(s) for s in r]
    return r
def turn(s): s=s.copy(); s.rotate(V(39.5,70.5,0),V(0,0,1),180); return s

def gear(x0,x1,y,z,n,m,bore,hubr=0):
    r=n*m/2; g=[cyl(r-1.1*m,x1-x0,(x0,y,z),(1,0,0)).cut(cyl(bore,x1-x0+2,(x0-1,y,z),(1,0,0)))]
    for k in range(n):
        b=box(x0,-m*.75,r-1.3*m,x1,m*.75,r+.9*m); b.rotate(V(0,0,0),V(1,0,0),k*360/n); b.translate(V(0,y,z)); g.append(b)
    return Part.makeCompound(g)
def panels(D,antenna=(-30,-12,67.5)):
    """front + rear closures, switch, antenna: placeholders"""
    D.add("RearPanel",cut(box(9.2,.2,6,69.8,2.6,43.8),[box(52,-1,24,66,4,38),cyl(3,6,(20,-1,30),(0,1,0))]),"roof",label="rear panel")
    D.add("Switch",box(52.4,-4,24.4,65.6,8,37.6),"lock",kind="elec")
    D.add("FrontPanel",cut(box(17,137.4,24,62,139.8,54),[cyl(1.6,6,(30+6.3*i,136,32+6*j),(0,1,0)) for i in range(4) for j in range(3)]),"roof",label="front panel")
    x,y,z=antenna; D.add("Antenna",fuse([cyl(5,14,(x,y,z)),cyl(4,100,(x,y,z+14))]),(.12,.12,.13),kind="elec")


# ---------------- revision 2: plain skirt that hooks on, encoder on its own fixed cheek ----------------
SKO, SKI, SK_BOT, SK_TOP = -61.5, -58.2, -30.0, 38.0
SKY = (43.0, 98.0)                                       # the only two skirt screws
def skirt2():
    """one flat print, same part both sides. Tongue on top goes up into the sponson, two M3 hold it. No ledge inside to catch dirt."""
    d,i=DRIVE["L"],IDLER["L"]; h=lambda y:141-y
    p=prism_x([(-17,SK_TOP),(h(-17),SK_TOP),(h(-22),30),(h(-22),4),(h(6),SK_BOT),(6,SK_BOT),(-22,4),(-22,30)],SKO,SKI)
    tg=prism_y([(-59.8,SK_TOP-1),(SKI,SK_TOP-1),(SKI,SK_TOP+4),(-59.2,SK_TOP+4),(-59.8,SK_TOP+3)],0,141)
    caps=[cyl(19,.5,(SKO-.5,y,AXZ),(1,0,0)).common(box(-80,-60,SK_BOT,0,220,60)) for y in (d,i)]
    p=fuse([p,tg]+caps); c=[]
    c.append(box(-59.5,d-16,SK_BOT-1,SKI+1,d+16,23))      # room for the encoder cheek
    c.append(cyl(13,3,(-59.5,i,AXZ),(1,0,0)))            # room for the idler axle nut
    for y in SKY: c+=[cyl(1.7,9,(SKO-1,y,26),(1,0,0)),cyl(3.2,2.0,(SKO-.1,y,26),(1,0,0))]
    for y in (38.5,70.5,102.5): c.append(box(SKO-.1,y-.5,SK_BOT-1,SKO+.8,y+.5,16))
    c.append(box(SKO-.1,-30,15.5,SKO+.8,171,16.5))
    for y in (d,i): c.append(cyl(14.5,1,(SKO-.6,y,AXZ),(1,0,0)).cut(cyl(13.5,3,(SKO-1,y,AXZ),(1,0,0))))
    return p.cut(Part.makeCompound(c))
def cheek2():
    """encoder cheek: bolts into a pocket in the sponson wall (2 x M3, about 1 mm of adjustment), stays put when the skirt comes off.
    The AS5600 board slides in sideways under two lips: no small screws."""
    d=DRIVE["L"]; z=AXZ
    p=fuse([box(-58,d-14.5,21,-53,d+14.5,36),box(-58,d-14,z-13.4,-55.5,d+14,22),prism_y([(-55.6,16.5),(-55.6,21.5),(-53,21.5),(-53,19.1)],d-14,d+14),
            box(-59.1,d-14,z+10.1,-57.9,d+14,z+13.4),box(-59.1,d-14,z-13.4,-57.9,d+14,z-10.1)])
    c=[box(-58.15,d-11.7,z-11.65,-56.5,d+20,z+11.65),cyl(11.8,3,(-57,d,z),(1,0,0))]
    for y in (d-9.2,d+9.2): c+=[cyl(2.7,9,(-59,y,28.5),(1,0,0)),cyl(4.6,2.6,(-58.1,y,28.5),(1,0,0))]
    c+=[cyl(2.4,9,(-59,d,28.5),(1,0,0)),box(-58.1,d-2.2,z+13,-57.0,d+2.2,28.5)]          # sensor lead: groove up the strap, hole into the bay
    p=p.cut(Part.makeCompound(c))
    return p.fuse(box(-56.9,d+12.4,z-9,-56.2,d+13.4,z+9)).removeSplitter()             # small bump that keeps the board in
def as5600():
    d=DRIVE["L"]; return Part.makeCompound([box(-58.1,d-11.5,AXZ-11.5,-56.5,d+11.5,AXZ+11.5),box(-56.5,d-2.5,AXZ-3,-55.5,d+2.5,AXZ+3)])
def magnet():
    d=DRIVE["L"]; m=cyl(3,2.5,(-54.5,d,AXZ),(1,0,0)); return cyl(5.6,11.6,(-54.4,d,AXZ),(1,0,0)).cut(m),m
def centretool():
    d=DRIVE["L"]; pl=box(-58.05,d-11.55,AXZ-11.55,-56.55,d+26,AXZ+11.55).cut(cyl(5.65,4,(-59,d,AXZ),(1,0,0)))
    return pl,fuse([cyl(5.6,20,(-66,d,AXZ),(1,0,0)),cyl(9,5,(-71,d,AXZ),(1,0,0))])
KEYS=((40,46),(80,46),(112,24))                          # drop-in dovetail keys, sponson wall to rail: (Y, lowest Z)
def key(y,z0,z1,g=0.0): return prism_z([(-.5,y-4-g),(2,y-4-g),(4.8+g,y-6-g),(4.8+g,y+6+g),(2,y+4+g),(-.5,y+4+g)],z0,z1)
