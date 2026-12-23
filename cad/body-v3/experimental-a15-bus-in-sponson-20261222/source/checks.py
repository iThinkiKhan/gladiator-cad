"""A15 checks. PART = over | panel | lid | sponson | inserts | beams. Env: BR (A14 breps), OUT."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; BR=os.environ["BR"]+"/"; PT=os.environ["PART"]; J=json.load(open(OUT+"parts_a15.json")); t0=time.time()
def rd(p): s=Part.Shape(); s.importBrep(p); return s
S={f[:-5]:rd(BR+f) for f in os.listdir(BR) if f.endswith(".brep")}; [S.pop(n,None) for n in J["remove"]]
N={n:rd(OUT+n+".brep") for n in J["new"]}; S.update(N); ROOM=("Bus_Plug_Room","IMU_Plug_Room","USB_Plug_Room","Pi_Plug_Room","S3_Plugs")
say=lambda *a: print("GG",PT,*a,flush=True)
def near(b): return {k:s for k,s in S.items() if s.BoundBox.intersect(b)}
def hits(q,ex=(),F=None,lim=.1): return [(k,round(vol(q,s),2)) for k,s in (F or S).items() if k not in ex and not k.startswith(tuple(x[:-1] for x in ex if x.endswith("*"))) and vol(q,s)>lim]
BUS=[n for n in N if n.startswith(("Bus_","IMU_","S_Bus","S_IMU"))]; PAN=[n for n in N if n.startswith(("Rear_Panel","Switch","Antenna","S_Switch","I_Switch"))]
if PT=="over":
    k=0
    i,m=map(int,os.environ.get("SHARD","0/1").split("/"))
    for a in sorted(N)[i::m]:
        for b in S:
            if a==b or (b in N and b<a): continue
            v=vol(N[a],S[b]); k+=1; ins=a[:2]=="I_" or b[:2]=="I_"
            if v<0 or v>(2.8 if ins else .1): say("OVERLAP",a,b,round(v,2))
    say("pairs",k)
if PT=="panel":
    F={k:s for k,s in S.items() if k not in PAN and not k.startswith("S_Rear") and s.BoundBox.YMin<30}
    for y in (1,3,6,10,20,30): say("pull back",y,[(u,h) for u in PAN for h in hits(S[u].translated(V(0,-y,0)),F=F)] or "free")
    for x,z,y in ((25,51.6,-4.1),(54,51.6,-4.1),(5.5,14,-3.3),(73.5,14,-3.3)): say("driver",x,z,hits(cyl(2.2,90,(x,y-90,z),(0,1,0)),("S_Rear*",)) or "clear")
    for a in ("Switch","Antenna","Rear_Panel"):
        for b in ("Spine","Battery_Lid","Equipment_Tray","Holder","Sponson_L","Sponson_R","Cells"): say("gap",a,b,round(S[a].distToShape(S[b])[0],2))
if PT=="lid":                            # nothing else around the center lid changed since A14, so only the new parts can get in the way
    U=[k for k in S if k in("Battery_Lid","Equipment_Tray","Power_Board") or k.startswith(("S_Power_board","I_Power_board","Cassette_Insert","S_Cassette","Battery_Lid_Accessory"))]
    F={k:N[k] for k in N}; say("power unit out, A14 path",[((dy,z),u)+h for dy,z in ((1,.6),(2,1.2),(4,2.4),(4,6),(4,15),(4,30),(4,60)) for u in U for h in hits(S[u].translated(V(0,-dy,z)),F=F)] or "free")
    say("left lid off",[(w,h) for w in ((0,0,1),(0,0,5),(0,-8,6),(0,-14,14),(-25,-14,22)) for h in hits(S["Main_Lid_L"].translated(V(*w)),F={k:v for k,v in F.items() if k!="Sponson_L"})] or "free")
    o=rd(BR+"Rear_Panel.brep"); q=N["Rear_Panel"]; say("rear panel outside A14 panel: %.2f mm3, material removed %.0f mm3"%(q.cut(o).Volume,o.cut(q).Volume),[[round(k,1) for k in (z.BoundBox.XMin,z.BoundBox.YMin,z.BoundBox.ZMin,z.BoundBox.XMax,z.BoundBox.YMax,z.BoundBox.ZMax)] for z in q.cut(o).Solids if z.Volume>.05])
    for n in N:
        if n.startswith(("Switch","Antenna","S_Switch","I_Switch")): say("unmoved",n,(N[n].BoundBox.Center-rd(BR+n+".brep").BoundBox.Center).Length<1e-6)
if PT=="sponson":
    F=near(box(-62,60,20,8,135,70).BoundBox); L=("Main_Lid_L","S_Main_lid_L*","Sponson_L_Mount*")
    say("plug rooms",[(r,hits(S[r],("Bus_Rail","IMU_Board","IMU_Plug_Room","Bus_Plug_Room"),F)) for r in ("Bus_Plug_Room","IMU_Plug_Room")])
    say("gap plugs to lid %.1f | BNO to lid %.1f | rail plugs to BNO plugs %.1f | BNO to S3 %.1f | rail to S3 %.1f"%tuple(S[a].distToShape(S[b])[0] for a,b in (("Bus_Plug_Room","Main_Lid_L"),("IMU_Board","Main_Lid_L"),("Bus_Plug_Room","IMU_Plug_Room"),("IMU_Board","S3"),("Bus_Rail","S3"))))
    for n in ("S_Bus_rail_1","S_Bus_rail_2","S_IMU_1","S_IMU_2"):
        b=S[n].BoundBox; say("driver",n,hits(cyl(1.6,90,(b.Center.x,b.Center.y,b.ZMax+.05)),L+("Bus_Plug_Room",),F) or "clear"); say("head over plugs",n,hits(S[n],("I_*",n),F) or "clear")
    for n in ("S_IMU_1","S_Bus_rail_2"): b=S[n].BoundBox; say(n,"nose lid on: hex key 30 long",hits(cyl(1.0,30,(b.Center.x,b.Center.y,b.ZMax+.05)),L,F) or "clear","| motor driver board z %.1f"%S["Driver_L"].BoundBox.ZMin,"| driver length that fits",[l for l in (15,20,25,30,40,50,60) if not hits(cyl(1.6,l,(b.Center.x,b.Center.y,b.ZMax+.05)),L,F)])
    say("rail out: up 25, back 12, up",[(w,h) for w in ((0,0,10),(0,0,25),(0,-6,25),(0,-12,25),(0,-12,40),(0,-12,60)) for h in hits(S["Bus_Rail"].translated(V(*w)),L+("S_Bus*","Bus_Plug_Room","Bus_Rail"),F)] or "free")
    for n,ex in (("Bus_Rail",("S_Bus*","Bus_Plug_Room")),("IMU_Board",("S_IMU*","IMU_Plug_Room"))): say(n,"lifts out",[(z,h) for z in (.5,3,10,25,45) for h in hits(S[n].translated(V(0,0,z)),L+ex+(n,"Bus_Plug_Room","IMU_Plug_Room"),F)] or "free")
    for z in (2,12,40): say("S3 up",z,hits(S["S3"].translated(V(0,0,z)),L+("S3","S3_Plugs","S_S3*","USB_Plug_Room"),F) or "free")
    for i in range(12): 
        y=77+3+i*2.54+(i//5)*2.54; q=box(-42.2,y-1.27,43.9,-32.3,y+1.27,64); h=hits(q,L,F,.5); 
        if h: say("row",i+1,"y %.1f"%y,"above it",h)
if PT=="inserts":
    for n in [k for k in N if k.startswith(("I_Bus","I_IMU"))]: b=N[n].BoundBox; say("soldering iron 7 mm wide, lids off",n,hits(cyl(3.5,60,(b.Center.x,b.Center.y,b.ZMax+2)),("Main_Lid_L","Nose_Lid_L","Cradle_L*","Driver_L","Heatsink_L*","S_*","I_*","Sponson_L_Mount*","Bus_*","IMU_*","S3*")) or "clear")
    for n in N:
        if n[:2]!="I_": continue
        c=max((f for f in N[n].Faces if f.Surface.TypeId=="Part::GeomCylinder"),key=lambda f:f.Surface.Radius); u=c.Surface.Axis; e=[v.Point.dot(u) for v in N[n].Vertexes]; L=max(e)-min(e); b0=c.CenterOfMass-u*(L/2); H=N["Rear_Panel" if "Switch" in n else "Sponson_L"]
        cy=lambda r,l,o: Part.makeCylinder(r,l,b0+u*o,u); r=[]
        for w in (.4,.8,1.2): q=cy(1.4+w,L-.2,.1).cut(cy(1.42,L+2,-1)); r.append("%d%%"%(100*vol(q,H)/q.Volume))
        say(n,"wall .4/.8/1.2",*r,"blocked %.2f"%vol(cy(1.35,L-.1,.05),H),"screw in plastic %.2f"%vol(S["S_"+n[2:]],H))
say("done %.0fs"%(time.time()-t0))
