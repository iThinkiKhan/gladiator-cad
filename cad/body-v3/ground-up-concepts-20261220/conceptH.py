# Mast + head details on the real current parts: bigger pedestal tool holes, straight pan-wire path, mast twist lock, tilt axle
import sys, traceback; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gulib import *
def pipe(pts,r,n=36):
    c=Part.BSplineCurve(); c.interpolate([V(*p) for p in pts]); a,b=c.FirstParameter,c.LastParameter
    q=[c.value(a+(b-a)*k/n) for k in range(n+1)]
    return Part.makeCompound([Part.makeCylinder(r,(q[k+1]-q[k]).Length,q[k],q[k+1]-q[k]) for k in range(n)]+[Part.makeSphere(r,p) for p in q])
try:
    D=Doc("ConceptH"); x,y=MAST; PK=(.80,.45,.45); SV=(.2,.3,.85); GR=(.55,.72,.55)
    ped,yoke,tube,neck,recv=[brep(n) for n in ("Pan_Raised_Pedestal","Tilt_Yoke","Mast_Tube_v2","Neck_Main","GH44_Tilt_Receiver")]
    # ---------- 1 pedestal ----------
    holes=[cyl(5.0,30,(x+sx*13.3,y+sy*13.3,180.0)) for sx in(1,-1) for sy in(1,-1)]
    ped2=cut(ped,holes); yoke1=cut(yoke,holes)
    # wall left round the new holes in the pedestal flange
    ring=[cyl(6.0,3.0,(x+sx*13.3,y+sy*13.3,197.3)).cut(cyl(5.0,3.0,(x+sx*13.3,y+sy*13.3,197.3))) for sx in(1,-1) for sy in(1,-1)]
    D.P("pedestal flange: material left round each 10 mm hole, 1 mm ring, %",[round(100*r.common(ped2).Volume/r.Volume) for r in ring])
    belt=brep("Pan_Belt_Reference"); D.P("10 mm tool vs belt mm3",round(sum(h.common(belt).Volume for h in holes),1)," 12 mm tool vs belt",round(sum(cyl(6,30,(h.BoundBox.Center.x,h.BoundBox.Center.y,180)).common(belt).Volume for h in holes),1))
    D.P("pedestal valid",ped2.isValid(),len(ped2.Solids),"yoke",yoke1.isValid(),len(yoke1.Solids))
    scr=brep("Pan_M2x20_Screws")
    def tool(p,r,z0): return fuse([cyl(1.6,14,(p[0],p[1],181.0)),cyl(r,60,(p[0],p[1],z0)),cyl(9,40,(p[0],p[1],245))])
    tp=(x-13.3,y-13.3)
    # ---------- 2 pan wire ----------
    a=math.radians(225); ux,uy=math.cos(a),math.sin(a)
    def rz(s,ang=225): s=s.copy(); s.rotate(V(0,0,0),V(0,0,1),ang); s.translate(V(x,y,0)); return s
    def prism_rz(pts,w):                                             # (r,z) polygon, width w, local +X = radial
        return Part.Face(Part.makePolygon([V(r,-w/2,z) for r,z in pts]+[V(pts[0][0],-w/2,pts[0][1])])).extrude(V(0,w,0))
    t2=cyl(10,144,(0,0,6)).cut(cyl(6,146,(0,0,5)))
    t2.translate(V(x,y,0)); t2=cut(t2,[cyl(1.8,40,(x-20,y,13),(1,0,0)),cyl(1.8,40,(x-20,y,123),(1,0,0)),box(x-5.5,y+4,24,x+5.5,y+11,36),
          rz(prism_rz([(11,111),(11,96),(9,93.5),(4,88.5),(4,104)],9.5)),groove(HT+1,HT+16)])
    win=t2.common(cyl(11,1,(x,y,100))); D.P("tube wall left beside the new window, % of full ring",round(100*win.Volume/(math.pi*(100-36))))
    ribs=[rz(prism_rz([(12,112.5),(20.5,112.5),(20.5,132),(12,132)],2.4).translated(V(0,s*6.2,0))) for s in(1,-1)]
    neck2=fuse([neck]+[r.cut(cyl(10.25,80,(x,y,100))) for r in ribs]); D.P("neck with wire gutter: valid",neck2.isValid(),"solids",len(neck2.Solids),"dims",[round(v,1) for v in (neck2.BoundBox.XLength,neck2.BoundBox.YLength,neck2.BoundBox.ZLength)])
    P=lambda r,z,ang=225:(x+r*math.cos(math.radians(ang)),y+r*math.sin(math.radians(ang)),z)
    old=pipe([P(31,150),P(24,138),P(18.5,124,215),P(18.5,112,185),P(17,104,150),P(15.5,99,118),P(13,97,96),P(8,96,90),P(3,93,90),P(1,86,90),P(1,70,90)],1.6)
    new=pipe([P(31,150),P(22,138),P(17.6,128),P(16.8,118),P(13.5,109),P(8,100.5),P(3,91.5),P(1.2,82),P(1,70)],1.6)
    # ---------- 4 tilt axle ----------
    zt=247.5; X0=72.5                                                  # outer face of the yoke arm
    yf=yoke1.fuse(cyl(5,6,(66.5,y,zt),(1,0,0))); sc=[(-6,240.2),(6,252.8)]
    yoke2=cut(yf,[cyl(4.15,12,(64,y,zt),(1,0,0))]+[cyl(1.4,5,(X0-5,y+a_,z_),(1,0,0)) for a_,z_ in sc])
    r2=recv.fuse(cyl(7,6.5,(60,y,zt),(1,0,0))).cut(cyl(4.15,12,(58,y,zt),(1,0,0)))
    axle=fuse([box(X0,y-9,236.6,X0+3,y+9,255.4),cyl(4.0,13,(X0-12.5,y,zt),(1,0,0))]).cut(Part.makeCompound([cyl(1.25,8,(X0-2,y+a_,z_),(1,0,0)) for a_,z_ in sc]+[cyl(2.3,3,(X0+1.6,y+a_,z_),(1,0,0)) for a_,z_ in sc]))
    asc=Part.makeCompound([fuse([cyl(1,6,(X0-4.4,y+a_,z_),(1,0,0)),cyl(2,1.4,(X0+1.6,y+a_,z_),(1,0,0))]) for a_,z_ in sc]); insr=Part.makeCompound([cyl(1.6,4,(X0-4,y+a_,z_),(1,0,0)).cut(cyl(1,5,(X0-4.5,y+a_,z_),(1,0,0))) for a_,z_ in sc])
    ts=brep("SG90_Tilt_Reference")
    for n,s in (("yoke2",yoke2),("receiver2",r2),("axle",axle)): D.P(n,"valid",s.isValid(),"solids",len(s.Solids))
    D.P("axle vs yoke/receiver/servo mm3",[round(axle.common(q).Volume,2) for q in (yoke2,r2,ts)],"receiver2 vs yoke2/servo",[round(r2.common(q).Volume,1) for q in (yoke2,ts)],"as today: receiver vs yoke/servo",[round(recv.common(q).Volume,1) for q in (yoke,ts)])
    # tilt sweep: new receiver + new boss against the new yoke
    sw=[]
    for ang in (-30,-15,15,30):
        q=r2.copy(); q.rotate(V(0,y,zt),V(1,0,0),ang); o=recv.copy(); o.rotate(V(0,y,zt),V(1,0,0),ang); sw.append((ang,round(q.common(yoke2).Volume,1),round(o.common(yoke).Volume,1)))
    D.P("tilt sweep deg, new clash, today's clash mm3",sw)
    # ---------- scene ----------
    for n,s,c in (("O_Ped",ped,"lid"),("O_Yoke",yoke,PK),("O_Tube",tube,"metal"),("O_Neck",neck,"frame"),("O_Recv",recv,GR),("N_Ped",ped2,"lid"),("N_Yoke1",yoke1,PK),("N_Yoke2",yoke2,PK),("N_Tube",t2,"metal"),("N_Neck",neck2,"frame"),("N_Recv",r2,GR),
                  ("N_Axle",axle,"lock"),("N_AxScr",asc,"elec"),("N_AxIns",insr,"cell"),("O_Bolt",brep("Tilt_Pivot_Bolt"),"lock"),("O_Nut",cyl(3.2,2.4,(66.8,y,zt),(1,0,0)).cut(cyl(1.5,5,(66,y,zt),(1,0,0))),"cell"),
                  ("C_Servo",ts,SV),("C_Pan",brep("SG90_Pan_Reference"),SV),("C_Carr",brep("Pan_Servo_Carriage"),"hub"),("C_Rotor",brep("Pan_Rotor"),"spon"),("C_Scr",scr,"elec"),("C_Pul",brep("Pan_Drive_Pulley"),(.75,.70,.35)),("C_Belt",belt,"track"),
                  ("O_Wire",old,"lock"),("N_Wire",new,(.1,.7,.25)),("O_Tool",tool(tp,3.3,187),(.95,.75,.1)),("N_Tool",tool(tp,4.8,187),(.95,.75,.1))):
        D.add(n,s,c,lines="Wire" not in n,kind="deco" if n[0]!="N" or n in("N_Wire","N_Tool","N_AxScr","N_AxIns") else "piece")
    v1=(.9,.75,-1.15)
    D.shot("H_ped_old",v1,only=("O_Ped","O_Yoke","C_Scr","C_Rotor"),focus=(x,y,200),height=82)
    D.shot("H_ped_new",v1,only=("N_Ped","N_Yoke1","C_Scr","C_Rotor"),focus=(x,y,200),height=82)
    pl=box(0,-200,0,300,200,400); pl.rotate(V(0,0,0),V(0,0,1),-45); pl.translate(V(x,y,0)); dv=(math.cos(math.radians(-45)),math.sin(math.radians(-45)),0)
    for it in D.items.values(): it["kind"]="x"
    D.items["O_Wire"]["kind"]="deco"; D.items["N_Wire"]["kind"]="deco"; D.items["O_Tool"]["kind"]=D.items["N_Tool"]["kind"]="deco"
    pl2=box(0,-200,0,300,200,400); pl2.rotate(V(0,0,0),V(0,0,1),-45); pl2.translate(V(x,y,0))
    D.shot("H_tool_new",dv,only=("N_Ped","N_Yoke1","C_Scr","C_Rotor","N_Tool"),sect=pl2,force=True,focus=(x-6,y-6,205),height=85)
    D.shot("H_wire_old",(1,-.75,-.12),only=("O_Neck","O_Tube","O_Wire","C_Pan","C_Carr","C_Rotor"),focus=(x,y-6,128),height=110)
    D.shot("H_wire_new",dv,only=("N_Neck","N_Tube","N_Wire","C_Pan","C_Carr","C_Rotor"),sect=pl,force=True,focus=(x-10,y-10,122),height=110)
    D.shot("H_wire_new2",(1,.45,-.12),only=("N_Neck","N_Tube","N_Wire","C_Pan","C_Carr","C_Rotor"),focus=(x,y-6,128),height=110)
    tb=box(0,y,0,200,300,400)
    D.shot("H_tilt_old",(0,1,0),only=("O_Yoke","O_Recv","O_Bolt","O_Nut","C_Servo"),sect=tb,force=True,focus=(x+14,y,246),height=56)
    D.P("old tilt parts",[(k,D.items[k]["kind"],round(D.items[k]["s"].BoundBox.YMin,1),D.items[k]["s"].isValid()) for k in ("O_Yoke","O_Recv","O_Bolt","O_Nut")])
    for k in ("N_AxScr","N_AxIns","N_Axle"): D.items[k]["kind"]="deco" if k!="N_Axle" else "x"
    D.shot("H_tilt_new",(0,1,0),only=("N_Yoke2","N_Recv","N_Axle","C_Servo"),sect=tb,focus=(x+14,y,246),height=56)
    D.shot("H_tilt_exp",(-1,.75,-.45),only=("N_Yoke2","N_Recv","N_Ax","C_Servo"),moves={"N_Axle":(24,0,0),"N_AxScr":(38,0,0),"N_AxIns":(7,0,0)},focus=(x+26,y,244),height=74)
    # ---------- 3 twist lock ----------
    col,sh,sk=twistlock(D,HT); fr=frame(D)
    for n,s,c in (("L_Col",col,"lock"),("L_Shoe",sh,"hub"),("L_Screw",sk,"metal"),("L_Nut",box(x-2.75,y+19.2,HT+5.9,x+2.75,y+21.6,HT+11.4),"cell"),("L_Frame",fr,"frame")): D.add(n,s,c,kind="deco")
    D.shot("H_lock_exp",(-.75,-1,-.6),only=("L_Col","L_Shoe","L_Screw","L_Nut","L_Frame","N_Tube"),moves={"L_Col":(0,0,34),"L_Shoe":(0,34,34),"L_Nut":(0,30,34),"L_Screw":(0,46,34)},focus=(x,y+14,86),height=125)
    for k in ("L_Col","L_Shoe","L_Screw","L_Nut"): D.items[k]["kind"]="x"
    D.shot("H_lock_sec",(0,0,-1),only=("L_Col","L_Shoe","L_Screw","L_Nut","N_Tube"),sect=box(-50,0,0,200,300,HT+8.5),focus=(x,y+8,80),height=62)
    D.P("shoe vs groove play: shoe 45-deg flanks touch both flanks; screw load 1 M3")
    D.finish({})
except Exception:
    open(HERE+"ConceptH.err","w").write(traceback.format_exc()); os._exit(1)
