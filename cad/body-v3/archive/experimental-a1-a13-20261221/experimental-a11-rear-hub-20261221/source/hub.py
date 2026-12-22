"""A11: A10 with the existing breadboard in a bolt-on box on the rear panel, IMU upright on it.
MODE=build writes breps, MODE=check tests them. Env: A10 (FCStd), OUT, ROOT."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; d=A.openDocument(os.environ["A10"]); g=lambda n:d.getObject(n).Shape.copy()
say=lambda *a: print("GG",*a,flush=True)
ycyl=lambda r,x,y0,y1,z: cyl(r,y1-y0,(x,y0,z),(0,1,0))
# measured: breadboard 35.5 x 46.3 x 9.3, 21.5 with Dupont plugs; IMU 26 x 15
BX0,BX1,BZ0,BZ1=22.0,57.5,1.0,47.3; YF=-2.4; YB=YF-.2-9.3; PLUG=YB+21.5
SW0,SW=56.5,64.1; SZ0,SZ=17.5,30.8; ANT0,ANT=18.0,14.0; TOPS=((25.0,51.6),(54.0,51.6)); EAR=(16.2,21.0)
N={}
def build():
    dx=SW-SW0
    p=g("Rear_Panel"); v0=p.Volume
    p=p.cut(box(50.7,-.05,4.3,62.3,6.2,30.7))
    p=p.fuse([box(51.5,YF,8,61.5,-.05,27),box(10,YF,28,26,-.05,44)]).removeSplitter()
    p=p.fuse([box(SW-5.6,-.5,SZ-13,SW+5.6,6,SZ+13),ycyl(2.9,EAR[0],-.5,3.1,EAR[1])]).removeSplitter()
    c=[box(SW-3.6,-.4,SZ-6.6,SW+3.6,9,SZ+6.6),box(SW-2.4,-4,SZ-3.5,SW+2.4,1,SZ+3.5),ycyl(3.375,ANT,-4,5,36),ycyl(6.9,ANT,-.4,1.6,36).common(box(9.2,-1,20,18.8,3,44))]
    c+=[ycyl(1.4,SW,1.4,6.2,z) for z in (SZ-9.8,SZ+9.8)]+[ycyl(1.4,EAR[0],-3,2.0,EAR[1])]+[ycyl(1.3,x,-4,1,z) for x,z in TOPS]
    c.append(box(BX0+1.2,-4,0,BX1-1.2,1,43.5))                    # window; its edges hold the board in the box
    p=p.cut(c).removeSplitter(); N["Rear_Panel"]=p
    s=g("Spine"); v=s.Volume
    s=s.cut([ycyl(1.4,x,-1,5,z) for x,z in TOPS]).removeSplitter(); say("spine",round(v),"->",round(s.Volume)); assert 40<v-s.Volume<75 and s.isValid(); N["Spine"]=s
    # box: prints on its back
    k=box(BX0-2.25,YB-2,BZ0-2.0,BX1+2.25,YF,BZ1+2.25); y0=YB-2
    def ear(x0,x1,z0,z1,ax):
        return box(x0,y0,z0,x1,YF,z1)
    ears=[]
    for x,z in TOPS:
        t=z+3.2; q=box(x-3.6,y0,BZ1,x+3.6,YF,t)
        import Part as P
        w=P.Face(P.makePolygon([V(0,y0-1,BZ1+2.25),V(0,YF-2.4-(t-BZ1-2.25),BZ1+2.25),V(0,YF-2.4,t),V(0,YF-2.4,t+1),V(0,y0-1,t+1),V(0,y0-1,BZ1+2.25)])).extrude(V(90,0,0))
        ears.append(q.cut(w))
    x,z=EAR; t=x-3.3; q=box(t,y0,z-3.6,BX0,YF,z+3.6); e=BX0-2.25
    w=Part.Face(Part.makePolygon([V(e,y0-1,0),V(e,YF-2.4-(e-t),0),V(t,YF-2.4,0),V(t-1,YF-2.4,0),V(t-1,y0-1,0),V(e,y0-1,0)])).extrude(V(0,0,60))
    ears.append(q.cut(w))
    k=k.fuse(ears).removeSplitter()
    c=[box(BX0-.25,YB,BZ0-.2,BX1+.25,YF+1,BZ1+.25)]
    for x,z in TOPS+(EAR,): c+=[ycyl(1.3,x,-20,1,z),ycyl(2.3,x,-20,YF-2.4,z)]
    k=k.cut(c).removeSplitter(); N["Hub_Box"]=k
    bb=box(BX0,YB,BZ0,BX1,YF-.2,BZ1); cx=(BX0+BX1)/2; zr=[BZ0+2.83+2.54*i for i in range(17)]
    cols=[cx+q*(3.81+2.54*i) for i in range(5) for q in (-1,1)]
    N["Breadboard"]=bb.cut([box(a-.5,YF-1.2,b-.5,a+.5,YF,b+.5) for a in cols for b in zr]+[box(cx-1.6,YF-1.5,BZ0-1,cx+1.6,YF,BZ1+1)])
    ex=cx-3.81; z0=zr[1]-1.57; b0=YF-.2
    N["IMU_Board"]=Part.makeCompound([box(ex-1.4,b0+2.5,z0,ex+13.6,b0+4.1,z0+26),box(ex+4.5,b0+4.1,z0+10,ex+9.5,b0+5.3,z0+15),box(ex-1.25,b0,z0+.3,ex+1.25,b0+2.5,z0+25.7)])
    # plug envelope: every hole except under the IMU and the top row
    N["Plug_Room"]=Part.makeCompound([box(a-1.27,b0,b-1.27,a+1.27,PLUG,b+1.27) for a in cols for i,b in enumerate(zr[:16]) if not (1<=i<=10 and a>ex-1)])
    for n in ("S_Switch_keeper_56p5_8_7p7_C","S_Switch_keeper_56p5_8_27p3_C","I_Switch_keeper_56p5_8_7p7_C","I_Switch_keeper_56p5_8_27p3_C","Switch_Keeper","Switch"): N[n]=g(n).translated(V(dx,0,SZ-SZ0))
    N["Antenna"]=g("Antenna").translated(V(ANT-ANT0,0,0))
    for i,(x,z) in enumerate(TOPS+(EAR,)):
        L=8 if i<2 else 6
        N["S_Hub_box_%d"%(i+1)]=ycyl(1.9,x,YF-4.0,YF-2.4,z).fuse(ycyl(1,x,YF-2.4,YF-2.4+L,z)).removeSplitter()
        y=0 if i<2 else -2.4
        N["I_Hub_box_%d"%(i+1)]=ycyl(1.4,x,y,y+4,z).cut(ycyl(1,x,y-1,y+5,z))
    far=box(-24.6,60,20,5,120,60)
    for n in ("C6_Carrier","C6_Clamp"): N[n]=g(n).cut(far).removeSplitter()
    for n,s in N.items():
        s.exportBrep(OUT+n+".brep")
        if n in("Rear_Panel","Hub_Box","Spine","C6_Carrier","C6_Clamp"): say(n,s.isValid(),"solids",len(s.Solids),"vol %.0f"%s.Volume,"y %.1f..%.1f z %.1f..%.1f"%(s.BoundBox.YMin,s.BoundBox.YMax,s.BoundBox.ZMin,s.BoundBox.ZMax))
    say("old panel vol %.0f"%v0,"plug tips y",round(PLUG,1)); json.dump(sorted(N),open(OUT+"new.json","w"))
def load():
    for n in json.load(open(OUT+"new.json")): s=Part.Shape(); s.importBrep(OUT+n+".brep"); N[n]=s
def near(a,b): return a.distToShape(b)[0]
def check():
    load(); S=allobjs(d); old=dict(S); S.update(N); beams={o.Name:o.Shape for o in d.Objects if o.Name.startswith("Beam_Rear")}
    hits=[]; done=set()
    for n in N:
        for m,s in S.items():
            if m==n or (m,n) in done: continue
            done.add((n,m)); v=vol(N[n],s)
            if v>.05 or v<0: hits.append((n,m,round(v,2)))
    hits=[h for h in hits if not (h[0].startswith("I_") or h[1].startswith("I_")) or h[2]>2.8]
    say("PAIRS",len(done),"OVERLAPS",hits)
    say("SENSOR CONES",[(k,round(vol(N["Hub_Box"],b),1)) for k,b in beams.items()])
    for n in ("Equipment_Tray","Holder","Cells","Spine","Switch","Antenna","Battery_Lid","Deck","Rear_Panel"): say("GAP plugs to",n,round(near(N["Plug_Room"],S[n]),2),"| IMU",round(near(N["IMU_Board"],S[n]),2),"| box",round(near(N["Hub_Box"],S[n]),2))
    unit=("Hub_Box","Breadboard","IMU_Board","Plug_Room"); fixed={k:s for k,s in S.items() if k not in unit and not k.startswith("S_Hub_box") and s.BoundBox.YMin<30 and s.BoundBox.YMax>-60}
    def path(tag,U,F,mv):
        b=[]
        for w in mv:
            for u in U:
                q=S[u].translated(V(*w))
                for k,s in F.items():
                    v=vol(q,s)
                    if v>.1: b.append((w,u,k,round(v,1)))
        say(tag,"free" if not b else b[:6])
    path("BOX comes off straight back",unit,fixed,[(0,-y,0) for y in (1,3,6,9,12,16,22,30)])
    lid=[k for k in S if k.startswith(("Battery_Lid","Equipment_Tray","Power_Board","Cassette_Insert","S_Cassette"))]
    F={k:s for k,s in S.items() if k in unit or k in("Rear_Panel","Antenna","Switch")or k.startswith("S_Hub_box")}
    path("POWER UNIT lift past the box",lid,F,[(0,-1,.6),(0,-2,1.2),(0,-4,2.4),(0,-4,6),(0,-4,15),(0,-4,30),(0,-4,60)])
    for i,(x,z) in enumerate(TOPS+(EAR,)):
        t=ycyl(2.2,x,-94,YF-4.1,z); say("DRIVER hub screw",i+1,[k for k,s in S.items() if vol(t,s)>.1] or "clear")
        host=N["Spine"] if i<2 else N["Rear_Panel"]; y=0 if i<2 else -2.4
        for r in (.8,1.2):
            ring=ycyl(1.4+r,x,y+.3,y+3.9,z).cut(ycyl(1.4,x,y-1,y+6,z)); say("  insert wall %.1f"%r,"%.0f%%"%(100*vol(ring,host)/ring.Volume))
    for z in (52,): 
        for x in (14,65): t=ycyl(2.2,x,-94,-3.3,z); say("DRIVER panel screw",x,z,[k for k,s in S.items() if vol(t,s)>.1 and not k.startswith("S_Rear")] or "clear")
    for x in (5.5,73.5): t=ycyl(2.2,x,-94,-3.3,14); say("DRIVER panel screw",x,14,[k for k,s in S.items() if vol(t,s)>.1 and not k.startswith("S_Rear")] or "clear")
build() if os.environ["MODE"]=="build" else check()
