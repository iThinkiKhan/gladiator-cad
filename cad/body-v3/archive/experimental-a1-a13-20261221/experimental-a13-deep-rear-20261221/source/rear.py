"""A13: A12 with one deeper rear panel in place of the flat panel plus hub box. MODE=build|check. Env: BASE (A12 FCStd), OUT, ROOT."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
OUT=os.environ["OUT"]+"/"; d=A.openDocument(os.environ["BASE"]); g=lambda n:d.getObject(n).Shape.copy()
say=lambda *a: print("GG",*a,flush=True)
ycyl=lambda r,x,y0,y1,z: cyl(r,y1-y0,(x,y0,z),(0,1,0))
EXT=10.0; YO=-2.4-EXT; YB=YO+2.0; YR=-.05                       # outer face, breadboard back, rim against the spine
BX0,BX1,BZ0,BZ1=20.0,55.5,1.0,47.3; YF=YB+9.3; PLUG=YB+21.5; Z0,Z1=-1.0,49.5
SW=(65.5,32.0); ANT=(11.0,36.0); TOPS=((25.0,51.6),(54.0,51.6)); LOW=((5.5,14),(73.5,14)); CL=((BX0-2.4,14.0),(BX1+2.4,14.0))
OLDSW=(64.1,30.8); OLDANT=(14.0,36.0); DY=-EXT
SWP=("S_Switch_keeper_56p5_8_7p7_C","S_Switch_keeper_56p5_8_27p3_C","I_Switch_keeper_56p5_8_7p7_C","I_Switch_keeper_56p5_8_27p3_C","Switch_Keeper","Switch")
GONE=["Hub_Box"]+["%s_Hub_box_%d"%(p,i) for p in "SI" for i in (1,2,3)]+["%s_Rear_panel_%s_m1p2_52_C"%(p,x) for p in "SI" for x in ("14","65")]
N={}
def build():
    b=box(2.4,YO,Z0,76.6,YR,Z1); b=b.makeChamfer(1.9,[e for e in b.Edges if abs(e.BoundBox.YMin-YO)<1e-6 and abs(e.BoundBox.YMax-YO)<1e-6])
    b=b.cut([box(17,YB,.75,58.5,1,47.5),box(4.4,YB,2.3,74.6,1,47.5),box(0,-20,-3,17,1,.3),box(58.5,-20,-3,80,1,.3)])   # sides clear the motor brackets
    a=[box(x-3.6 if x>40 else 2.4,YB-.5,z-4,x+3.1 if x>40 else x+3.6,YR,z+4) for x,z in LOW]
    a+=[box(SW[0]-5.6,YB-.5,SW[1]-13,SW[0]+5.6,6+DY,SW[1]+13)]
    a+=[ycyl(3.0,x,YB-.5,YF-.1,z) for x,z in CL]
    a+=[box(BX0-1.2,YB-.5,z-3,BX0-.25,YF-3,z+3) for z in (6,42)]+[box(BX1+.25,YB-.5,z-3,BX1+1.2,YF-3,z+3) for z in (6,42)]    # side stops
    for x,z in TOPS:
        t=z+3.2; q=box(x-3.6,YO+2,Z1-1,x+3.6,YR,t); y1=YR-2.4
        w=Part.Face(Part.makePolygon([V(0,YO-1,Z1),V(0,y1-(t-Z1),Z1),V(0,y1,t),V(0,y1,t+1),V(0,YO-1,t+1),V(0,YO-1,Z1)])).extrude(V(90,0,0)); a.append(q.cut(w))
    p=b.fuse(a).removeSplitter()
    c=[box(SW[0]-3.6,-.4+DY,SW[1]-6.6,SW[0]+3.6,1,SW[1]+6.6),box(SW[0]-2.4,YO-1,SW[1]-3.5,SW[0]+2.4,YB+1,SW[1]+3.5)]
    c+=[ycyl(1.4,SW[0],1.4+DY,6.2+DY,SW[1]+q) for q in(-9.8,9.8)]+[ycyl(3.375,ANT[0],YO-1,YB+1,ANT[1])]
    for x,z in LOW: c+=[ycyl(1.3,x,YO-1,1,z),ycyl(2.3,x,YO-1,-1.2,z)]
    for x,z in TOPS: c+=[ycyl(1.3,x,YO-1,1,z),ycyl(2.3,x,YO-3,YR-2.4,z)]
    c+=[ycyl(1.4,x,YF-4.6,YF+1,z) for x,z in CL]+[box(BX0-.25,YB,BZ0-.25,BX1+.25,1,BZ1+.2)]
    p=p.cut(c).removeSplitter(); N["Rear_Panel"]=p
    s=g("Spine"); v=s.Volume
    s=s.fuse([box(x-7.3,0,53,x+7.3,2.4,64.5) for x in (20,59)]+[ycyl(1.6,x,0,5,52) for x in (14,65)]).removeSplitter()
    s=s.cut([ycyl(1.4,x,-1,6.2,z) for x,z in TOPS]).removeSplitter(); N["Spine"]=s; say("spine",round(v),"->",round(s.Volume)); assert s.isValid() and 120<s.Volume-v<500
    m=V(BX0-22.0,YB+11.9,0)
    for n in("Breadboard","IMU_Board","Plug_Room"): N[n]=g(n).translated(m)
    for n in SWP: N[n]=g(n).translated(V(SW[0]-OLDSW[0],DY,SW[1]-OLDSW[1]))
    N["Antenna"]=g("Antenna").translated(V(ANT[0]-OLDANT[0],DY,ANT[1]-OLDANT[1]))
    for i,(x,z) in enumerate(TOPS):
        N["S_Rear_top_%d"%(i+1)]=ycyl(1.9,x,YR-4,YR-2.4,z).fuse(ycyl(1,x,YR-2.4,YR+5.6-2.4+2.35,z)).removeSplitter(); N["I_Rear_top_%d"%(i+1)]=ycyl(1.4,x,0,4,z).cut(ycyl(1,x,-1,5,z))
    for i,(x,z) in enumerate(CL):
        N["S_Breadboard_%d"%(i+1)]=ycyl(1,x,YF-4.4,YF+.02,z).fuse([ycyl(3,x,YF+.02,YF+.5,z),ycyl(1.9,x,YF+.5,YF+2.1,z)]).removeSplitter(); N["I_Breadboard_%d"%(i+1)]=ycyl(1.4,x,YF-3.2,YF-.2,z).cut(ycyl(1,x,YF-9,YF+3,z))
    for n,q in N.items(): q.exportBrep(OUT+n+".brep"); q.isValid() or say("INVALID",n)
    p=N["Rear_Panel"]; say("panel solids",len(p.Solids),"vol %.0f"%p.Volume,"y %.1f..%.1f z %.1f..%.1f"%(p.BoundBox.YMin,p.BoundBox.YMax,p.BoundBox.ZMin,p.BoundBox.ZMax),"plug tips y %.1f"%N["Plug_Room"].BoundBox.YMax)
    json.dump({"new":sorted(N),"gone":GONE},open(OUT+"new.json","w"))
def check():
    for n in json.load(open(OUT+"new.json"))["new"]: q=Part.Shape(); q.importBrep(OUT+n+".brep"); N[n]=q
    S=allobjs(d); [S.pop(k,None) for k in GONE]; S.update(N); hits=[]; seen=set()
    for n in N:
        for m,s in S.items():
            if m!=n and (m,n) not in seen:
                seen.add((n,m)); v=vol(N[n],s)
                if v>.1 or v<0: hits.append((n,m,round(v,2)))
    isI=lambda h:h[0][:2]=="I_" or h[1][:2]=="I_"
    say("PAIRS",len(seen),"OVERLAPS",[h for h in hits if not isI(h) or h[2]>2.8]); say("insert fits",len([h for h in hits if isI(h) and h[2]<=2.8]))
    beams={o.Name:o.Shape for o in d.Objects if o.Name.startswith("Beam_Rear")}; say("SENSOR CONES panel/antenna",[(k,round(vol(N["Rear_Panel"],b),1),round(vol(N["Antenna"],b),1)) for k,b in beams.items()])
    for n in("Equipment_Tray","Holder","Spine","Switch","Antenna","Deck"): say("GAP plugs to",n,round(N["Plug_Room"].distToShape(S[n])[0],2),"| switch",round(N["Switch"].distToShape(S[n])[0],2))
    for n in("Sponson_L","Sponson_R","Battery_Lid","DriveWheel_L","DriveWheel_R"): say("GAP panel to",n,round(N["Rear_Panel"].distToShape(S[n])[0],2))
    U=["Rear_Panel","Breadboard","IMU_Board","Plug_Room","Antenna","S_Breadboard_1","S_Breadboard_2"]+list(SWP); U=[u for u in U if u in S]
    F={k:s for k,s in S.items() if k not in U and not k.startswith(("S_Rear","I_Breadboard")) and s.BoundBox.YMin<30}
    def path(tag,U,F,mv):
        b=[]
        for w in mv:
            for u in U:
                q=S[u].translated(V(*w))
                for k,s in F.items():
                    v=vol(q,s)
                    if v>.1: b.append((w,u,k,round(v,1)))
        say(tag,b[:6] or "free")
    path("PANEL pulls straight back",U,F,[(0,-y,0) for y in(1,3,6,10,14,20,30)])
    unit=[k for k in S if k.startswith(("Battery_Lid","Equipment_Tray","Power_Board","Cassette_Insert","S_Cassette"))]
    path("POWER UNIT lifts past",unit,{k:S[k] for k in U+["Spine","S_Rear_top_1","S_Rear_top_2"]},[(0,-1,.6),(0,-2,1.2),(0,-4,2.4),(0,-4,6),(0,-4,15),(0,-4,30),(0,-4,60)])
    for x,z,y in [(a,b,YR-4.1) for a,b in TOPS]+[(a,b,-3.3) for a,b in LOW]: t=ycyl(2.2,x,-94,y,z); say("DRIVER",x,z,[k for k,s in S.items() if vol(t,s)>.1 and not k.startswith("S_Rear")] or "clear")
    for n,h,x,z,y0,y1 in [("top","Spine",a,b,.2,3.8) for a,b in TOPS]+[("low","Spine",a,b,.2,3.0) for a,b in LOW]+[("board clamp","Rear_Panel",a,b,YF-3.1,YF-.3) for a,b in CL]+[("switch","Rear_Panel",SW[0],SW[1]+q,2.6+DY,5.8+DY) for q in(-9.8,9.8)]:
        k=[ycyl(1.4+r,x,y0,y1,z).cut(ycyl(1.4,x,y0-9,y1+9,z)) for r in(.8,1.2)]; say("INSERT",n,x,round(z,1),["%.0f%%"%(100*vol(q,S[h])/q.Volume) for q in k])
    lip=[f.BoundBox for f in S["Battery_Lid"].Faces if f.BoundBox.YMin<-9 and f.BoundBox.ZLength<.01]; say("lip undersides z",sorted({round(b.ZMin,1) for b in lip}),"panel top z",Z1,"ears",TOPS[0][1]+3.2)
build() if os.environ["MODE"]=="build" else check()
