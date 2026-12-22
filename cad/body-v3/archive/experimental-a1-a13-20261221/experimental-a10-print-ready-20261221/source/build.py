"""A10: A9 with a re-spaced lift-out power unit, C6/IMU carrier in the left sponson, flush lids with finger lips,
driver brackets that hold the nose lids. Reads the A9 master, writes breps to $OUT."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import json
A9=os.environ["A9"]; OUT=os.environ["OUT"]+"/"; os.makedirs(OUT,exist_ok=True)
d=A.openDocument(A9); g=lambda n:d.getObject(n).Shape.copy()
def fz(l): r=l[0].fuse(l[1:]); return r.removeSplitter()
def mir(s): return s.mirror(V(39.5,0,0),V(1,0,0))
def turn(s): s=s.copy(); s.rotate(V(39.5,70.5,0),V(0,0,1),180); return s
def rbox(x0,y0,z0,x1,y1,z1,r):
    b=box(x0,y0,z0,x1,y1,z1); return b.makeFillet(r,[e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z)>.99])
N={}      # new or changed shapes
ST=os.environ.get("STAGE","center,L,R,carrier,spine").split(",")
SIDES=[(k,f) for k,f in (("L",lambda s:s),("R",mir)) if k in ST]
def ins(x,y): return cyl(2.25,5,(x,y,62.4)).cut(cyl(1.5,7,(x,y,62)))
def flush(s,old,new,bot=61.4):
    s=s.cut([box(-80,-40,67.5,160,180,80)])
    s=s.fuse([cyl(2.35,.9,(x,y,66.6)) for x,y in old]).removeSplitter()
    s=s.fuse([cyl(4.7,67.5-bot,(x,y,bot)) for x,y in new]).removeSplitter()
    return s
if "center" in ST:   # ---- lift-out power unit and center lid
    FL0,FL1=25.5,27.9            # tray floor
    SEAT=36.1                    # board underside: 8.2 above the floor (6 measured, 8-10 asked)
    BY0=27.75                    # board rear edge
    SH=V(0,BY0-31.75,SEAT-43.0)
    PEG=[(x,y) for x in (21.3,57.7) for y in (22.5,93.0)]
    HEAD=40.2                    # M3 x 25 head seat
    ACC=[(x,y) for x in (19.5,59.5) for y in (33.0,73.0)]     # accessory square, 40 x 40
    clip=box(16.7,18.1,25,62.3,97.3,60.7)
    tray=[box(16.7,18.1,FL0,62.3,97.3,FL1)]+[cyl(4.5,60.7-FL0,(x,y,FL0)).common(clip) for x,y in PEG]
    tray+=[box(16.7,27,FL0,18.3,88.4,FL1+5),box(60.7,27,FL0,62.3,88.4,FL1+5)]                 # stiffening walls
    hol=[(o.Shape.BoundBox.Center+SH) for o in d.Objects if o.Name.startswith("I_Power_board")]
    for p in hol: tray.append(cyl(3.0,SEAT-FL0,(p.x,p.y,FL0)))
    t=fz(tray)
    c=[box(26.2,10,20,52.8,26.6,70)]                                                           # plug well at the rear
    c+=[rbox(x,y,20,x+5,y+2.2,30,.9) for y in (29.2,) for x in (28,37,46)]                     # tie slots at the well
    c+=[cyl(M2,4.6,(p.x,p.y,SEAT-4.5)) for M2 in (1.4,) for p in hol]
    for x,y in PEG: c+=[cyl(1.8,40,(x,y,30)),cyl(3.1,HEAD-20,(x,y,20))]
    t=t.cut(c).cut(box(16,96.4,59.8,63,98,61)).removeSplitter(); N["Equipment_Tray"]=t
    N["Power_Board"]=g("Power_Board").translated(SH)
    for o in d.Objects:
        if o.Name.startswith(("I_Power_board","S_Power_board")): N[o.Name]=o.Shape.translated(SH)
    for i,(x,y) in enumerate(PEG):
        s=cyl(1.5,25,(x,y,HEAD)).fuse(cyl(2.75,3,(x,y,HEAD-3))).removeSplitter(); N["S_Cassette_%d"%(i+1)]=s
        N["Cassette_Insert_%d"%(i+1)]=cyl(2.25,5,(x,y,60.7)).cut(cyl(1.5,7,(x,y,60)))
    # ---------------------------------------------------------------- center lid
    lid=g("Battery_Lid")
    lid=lid.fuse([cyl(2.35,5.8,(x,y,60.8)) for x in (20.5,58.5) for y in (29.15,94.45)]+[cyl(2.35,3.6,(x,y,61)) for x in (20.5,58.5) for y in (34,89)])
    lid=lid.cut([box(12,15,55,67,92.4,64.5)]).removeSplitter()                                 # old bosses and ribs under the roof
    rib=[box(a,28,61.0,a+2,88.5,64.6) for a in (16.7,60.3)]
    lid=lid.fuse(rib+[rbox(27,-9.5,64.5,72,6,67.5,3)]).removeSplitter()
    lid=flush(lid,[(x,y) for x in (14.5,64.5) for y in (26,76)],ACC)
    lid=lid.fuse([cyl(4.5,5,(x,y,60.7)).common(box(16.7,15,60,62.3,97.3,66)) for x,y in PEG]).removeSplitter()
    stud=[cyl(1.85,4,(39.5,y,64)) for y in (4.5,9.2)]+[box(37.65,4.5,64,41.35,9.2,68)]
    lid=lid.cut([cyl(4.8,1.7,(x,y,59.0)) for x,y in PEG]+[box(16,92,59.5,63,97.6,60.7).common(cyl(9,2,(x,93,59.5))) for x in (21.3,57.7)]).cut([cyl(2.3,7.8,(x,y,58.6)) for x,y in PEG]+[cyl(2.3,5.5,(x,y,62.1)) for x,y in ACC]+stud).removeSplitter()
    N["Battery_Lid"]=lid
    for i,(x,y) in enumerate(ACC): N["Battery_Lid_Accessory_Insert_%d"%(i+1)]=ins(x,y)

# ---------------------------------------------------------------- sponson lids
LS=[(x,y) for x in (-55.8,-4.7) for y in (-4.5,98)]
SP=[(x,y) for x in (-49.3,-9.3) for y in (19.5,69.5)]
for side,f in SIDES:
    L=f(g("Main_Lid_"+side))
    L=flush(L,SP,SP); L=L.fuse(rbox(-48,-21.5,64.9,-13,-8,67.5,3)).removeSplitter()
    L=L.fuse([cyl(3.9,1.6,(x,y,63.3)) for x,y in LS]).removeSplitter().cut([cyl(2.3,5.5,(x,y,62.1)) for x,y in SP]+[cyl(1.8,9,(x,y,60)) for x,y in LS]).removeSplitter(); N["Main_Lid_"+side]=f(L)
    for i,(x,y) in enumerate(LS):
        N["S_Main_lid_%s%d"%(side,i+1)]=f(cyl(1.5,6,(x,y,59.15)).fuse(cyl(2.75,2,(x,y,65.15))).removeSplitter()); N["I_Main_lid_%s%d"%(side,i+1)]=f(cyl(2.25,5,(x,y,58.2)).cut(cyl(1.5,7,(x,y,58))))
    for i,(x,y) in enumerate(SP): N["Sponson_%s_Mount_%d"%(side,i+1)]=f(ins(x,y))
# ---------------------------------------------------------------- driver brackets: two solid parts per side, they also hold the nose lid
CX,CY,BT=-27.9,115.0,42.9
FEET=[(-50,118),(-5.8,118),(-49.2,144),(-6.6,144)]
def tilt(q):
    q=q.copy(); q.rotate(V(CX,CY,BT),V(1,0,0),-70); q.translate(V(0,126-CY,92-BT)); return q
def bar(sg,y1):          # clamps the heatsink side only: 39.5 hole pitch, 32 wide sink, room for the solder tails
    q=rb(CX-25.6,sg*16.6,sg*y1,CX+25.6,BT,BT+6.5); c=[rb(CX-15.7,sg*10,sg*(y1+.1 if y1<27 else 27),CX+15.7,BT-1,BT+2.6)]
    for x in (CX-19.75,CX+19.75): c+=[cyl(1.8,9,(x,CY+sg*19.75,BT-1)),cyl(3.2,5,(x,CY+sg*19.75,BT+4.3)),rb(x-3.2,sg*10,sg*19.75,x+3.2,BT+4.3,BT+8)]
    return q.cut(c)
def rb(x0,a,b,x1,z0,z1): return box(x0,CY+min(a,b),z0,x1,CY+max(a,b),z1)
def flange(x,y0,y1): return rbox(x-6.4,y0,67.7,x+6.4,y1,69.1,1.5)
def bracket_low():
    p=[tilt(bar(1,29.5))]
    for x in (-50,-5.8): p+=[box(x-4.3,137.0,64.5,x+4.3,148.8,69.1),flange(x,138.5,150.6)]
    q=fz(p); c=[cyl(4.95,6.5,(x,144,58.0)) for x in (-50,-5.8)]+[tilt(box(CX-25.1,CY-16.4,BT-.0,CX+25.1,CY+16.4,BT+40)),tilt(box(CX-25.3,CY-26,BT-9,CX+25.3,CY+26,BT))]
    c+=[box(-62,130,50,-54.35,160,67.65),box(-1.45,130,50,6,160,67.65)]
    for x,y in FEET[2:]: c+=[cyl(1.8,12,(x,y,60)),cyl(3.0,60,(x,y,69.1))]
    q=q.cut(c); c=[tilt(rb(CX+k*19.75-3.2,10,19.75,CX+k*19.75+3.2,BT+4.3,BT+30)) for k in (-1,1)]+[tilt(cyl(3.2,26,(CX+k*19.75,CY+19.75,BT+4.3))) for k in (-1,1)]
    return max(q.cut(c).removeSplitter().Solids,key=lambda z:z.Volume)
def bracket_high():      # prints lying on its rear face, layers run along the legs
    p=[tilt(bar(-1,28.0)),box(-53.5,109,116.9,-2.3,120,126)]
    for x,o in ((-50,-1),(-5.8,1)):
        xo=x+o*4.3; xi=x+o*1.2
        p+=[box(x-4.3,109,64.5,x+4.3,114.6,96),box(min(xo,xi),109,90,max(xo,xi),114.6,120),Part.Face(Part.makePolygon([V(x-o*4.3,109,95.9),V(xi,109,101.4),V(xo,109,101.4),V(xo,109,95.9),V(x-o*4.3,109,95.9)])).extrude(V(0,5.6,0))]
        p+=[box(x-4.3,109,64.5,x+4.3,122.8,69.1),flange(x,109,124.4),Part.Face(Part.makePolygon([V(x-4.3,114.5,69),V(x-4.3,122.8,69),V(x-4.3,114.5,80),V(x-4.3,114.5,69)])).extrude(V(8.6,0,0))]
    q=fz(p); c=[tilt(box(CX-21.6,CY-25.9,BT-14,CX+21.6,CY+26,BT)),tilt(box(CX-25.3,CY-25.9,BT-2.5,CX+25.3,CY+26,BT)),tilt(box(CX-25.3,CY-16.4,BT-.1,CX+25.3,CY+16.4,BT+40)),box(-60,100,126,5,140,140)]
    c+=[tilt(cyl(3.5,12,(CX+k*19.75,CY-19.75,BT-13))) for k in (-1,1)]
    for x,y in FEET[:2]: c+=[cyl(1.8,12,(x,y,60)),cyl(3.0,31,(x,y,69.1))]
    q=q.cut(c); c=[tilt(cyl(3.2,26,(CX+k*19.75,CY-19.75,BT+4.3))) for k in (-1,1)]
    return max(q.cut(c).removeSplitter().Solids,key=lambda z:z.Volume)
if SIDES: lowb,highb=bracket_low(),bracket_high()
for side,f in SIDES:
    N["Cradle_"+side+"1"]=f(lowb); N["Cradle_"+side+"2"]=f(highb)
    n=f(g("Nose_Lid_"+side)); w=n.BoundBox
    n=n.fuse([box(-54.9,109.0,64.5,-.9,151.5,67.5)]+[cyl(3.4,3,(x,149.2,64.5)) for x in (-55.8,-4.7)]).removeSplitter()                   # fill the old openings
    c=[box(-42.5,111.5,60,-13.3,135,70),box(-54.0,134.3,60,-1.8,143.9,70)]               # wires, lower bar
    c+=[rbox(x-4.7,136.6,60,x+4.7,149.2,70,.5) for x in (-50,-5.8)]+[box(x-4.7,107,60,x+4.7,123.2,70) for x in (-50,-5.8)]
    N["Nose_Lid_"+side]=f(n.cut(c).removeSplitter())
    for i,(x,y) in enumerate(FEET):
        N["S_Driver_bracket_%s%d"%(side,i+1)]=f(cyl(1.5,8,(x,y,61.1)).fuse(cyl(2.75,3,(x,y,69.1))).removeSplitter())
        N["I_Driver_bracket_%s%d"%(side,i+1)]=f(cyl(2.25,5,(x,y,59.5)).cut(cyl(1.5,7,(x,y,59))))
# ---------------------------------------------------------------- tubs
CB=[(-27.95,90.5),(-27.95,103.5)]
for side,f in SIDES:
    s=f(g("Sponson_"+side)); s=s.fuse([cyl(2.35,5.6,(x,149.2,58.9)) for x in (-55.8,-4.7)]+[cyl(2.35,5.75,(x,144,58.75)) for x in (-50,-5.8)]+[cyl(2.35,6.2,(-50,-4.5,58.3))]).removeSplitter()
    s=s.cut([cyl(2.3,5.8,(x,y,58.8)) for x,y in FEET]+[cyl(4.3,1.6,(x,y,63.1)) for x,y in LS]+[cyl(2.3,6.8,(x,y,57.8)) for x,y in LS])
    if side=="L":
        s=s.cut(box(-10.6,93.9,22.4,-5.4,102.1,29)).fuse([cyl(3.55,6.4,(x,y,22)) for x,y in CB]+[box(-10.5,110,22,-5.5,118,28).cut(box(-12,112.6,24.4,-4,115.4,26.2))]).removeSplitter().cut([cyl(2.3,5.6,(x,y,22.9)) for x,y in CB])
    N["Sponson_"+side]=f(s)
# ---------------------------------------------------------------- C6 + IMU carrier (left sponson)
if "carrier" in ST:
    Z0,ZB=28.4,33.0
    C6=(-49.2,83.0,17.9,21.4); IM=(-24.6,81.2,15.4,26.4)            # x, y, width, length with 0.4 play
    car=[rbox(-50.4,80.0,Z0,-8.0,108.6,ZB,1.5)]
    for x,y,w,l in (C6,IM): 
        car+=[box(x-1.2,y,Z0,x,y+l+1.2,36.2),box(x+w,y,Z0,x+w+1.2,y+l+1.2,36.2)]
        car+=[box(x-1.2,y+l,Z0,x+w+1.2,y+l+1.2 if x>-30 else y+l+1.2,36.2),box(x,y+l-1.0,35.0,x+w,y+l+.1,36.2)]
    car.append(cyl(3.0,ZB+2.0-Z0,(-27.95,83.4,Z0)))
    k=fz(car); c=[]
    for x,y,w,l in (C6,IM): c.append(box(x,y+1.6,20,x+w,y+l-1.6,ZB+.01)); c.append(box(x,79,ZB,x+w,y+.1,40))
    c.append(box(C6[0]+3.7,102.8,ZB-1.5,C6[0]+C6[2]-3.7,112,40))       # USB-C plug
    c+=[cyl(1.8,20,(x,y,20)) for x,y in CB]+[cyl(1.4,4.6,(-27.95,83.4,ZB+2-4.5))]+[box(C6[0]+C6[2]-.02,y-3.3,ZB,IM[0]+.02,y+3.3,40) for x,y in CB]
    for x,y,w,l in (C6,IM): c+=[box(x,y+.3,20,x+3.2,y+3,ZB+.01),box(x+w-3.2,y+.3,20,x+w,y+3,ZB+.01)]
    c+=[box(-60,79,ZB+2.0,0,86,40),box(-51,105.1,28,-47.1,109,31.4),box(-51,92,28,-50.05,109,30.9)]
    N["C6_Carrier"]=k.cut(c).removeSplitter()
    bar=fz([box(-47,80.0,ZB+2.0,-10,85.6,ZB+4.4),box(-46.5,83.0,ZB+1.3,-34.5,84.2,ZB+2.1),box(-46.5,81.6,ZB+.3,-34.5,82.95,ZB+2.1),box(-22.7,80.0,ZB+.3,-11,81.1,ZB+2.1)])
    N["C6_Clamp"]=bar.cut(cyl(1.3,9,(-27.95,83.4,30))).removeSplitter()
    cx,cy=C6[0]+.2,C6[1]+.2
    N["C6_Board"]=Part.makeCompound([box(cx,cy,ZB,cx+17.5,cy+21,ZB+1.2),box(cx+3,cy+4,ZB+1.2,cx+14.5,cy+14,ZB+3.6),box(cx+4.3,cy+14.5,ZB+1.2,cx+13.2,cy+22.2,ZB+4.4),box(cx,cy+2,ZB-8.5,cx+2.5,cy+19,ZB),box(cx+15,cy+2,ZB-8.5,cx+17.5,cy+19,ZB)])
    ix,iy=IM[0]+.2,IM[1]+.2
    N["IMU_Board"]=Part.makeCompound([box(ix,iy,ZB,ix+15,iy+26,ZB+1.6),box(ix+5,iy+9,ZB+1.6,ix+10,iy+14,ZB+2.8),box(ix+12.4,iy+2,ZB-8.5,ix+15,iy+24,ZB)])
    for i,(x,y) in enumerate(CB):
        N["S_C6_carrier_%d"%(i+1)]=cyl(1.5,8,(x,y,ZB-8)).fuse(cyl(2.75,3,(x,y,ZB))).removeSplitter()
        N["I_C6_carrier_%d"%(i+1)]=cyl(2.25,5,(x,y,23.4)).cut(cyl(1.5,7,(x,y,23)))
    N["S_C6_clamp"]=cyl(1,5,(-27.95,83.4,ZB-.6)).fuse(cyl(1.9,1.5,(-27.95,83.4,ZB+4.4))).removeSplitter()
    N["I_C6_clamp"]=cyl(1.4,3,(-27.95,83.4,ZB-1.1)).cut(cyl(1,5,(-27.95,83.4,ZB-2)))

# ---------------------------------------------------------------- spine: hub guides out, front pads flush
if "spine" in ST:
    import spine_clean
    s=spine_clean.spine().cut([box(9.02,15.0,16,26,26,38),box(53,15.0,16,69.98,26,38),box(0,100,67.5,80,141,80)])
    FP=[(24.5,130),(54.5,130)]
    PS=[(20.5,122),(58.5,122)]
    pl=s.common(box(0,95,64.5,80,141,67.5)).fuse([cyl(2.6,3,(x,y,64.5)) for x,y in FP+PS]).removeSplitter()
    pl=pl.cut([cyl(1.8,9,(x,y,60)) for x,y in FP+PS]+[cyl(3.1,3,(x,y,65.9)) for x,y in PS]).removeSplitter()
    N["Front_Deck_Plate"]=max(pl.Solids,key=lambda q:q.Volume)
    s=s.cut([box(0,95,64.5,80,141,80)]+[cyl(2.3,5.4,(x,y,59.2)) for x,y in FP]).removeSplitter(); spine_clean.sound("A10",s,117905); N["Spine"]=s
    for i,(x,y) in enumerate(PS):
        N["S_Deck_plate_%d"%(i+1)]=cyl(1.5,6,(x,y,59.9)).fuse(cyl(2.75,2,(x,y,65.9))).removeSplitter(); N["I_Deck_plate_%d"%(i+1)]=cyl(2.25,5,(x,y,59.4)).cut(cyl(1.5,7,(x,y,58.5)))
    for i,(x,y) in enumerate(FP): N["Mast_Front_Mount_%d"%(i+1)]=ins(x,y).translated(V(0,0,-3))

REMOVE=["Hub","Hub_Top","Signal_LiftOut_Bundle","Power_LiftOut_Bundle","Installed_Board_Allowance"]+[o.Name for o in d.Objects if o.Name.startswith(("S_Hub_top","I_Hub_top","Battery_Lid_Gauge","Nose_Lid_L_F","Nose_Lid_R_F","Main_Lid_L_F","Main_Lid_R_F"))]
bad=0
for n,s in N.items():
    b=s.BoundBox; ok=s.isValid() and (len(s.Solids)==1 or n in("Power_Board","C6_Board","IMU_Board"))
    if not n.startswith(("S_","I_")) and "Insert" not in n and "Mount_" not in n or not ok: print("GG %-16s %s solids %d  %.1f:%.1f %.1f:%.1f %.1f:%.1f  %.1f cm3 %s"%(n,s.isValid(),len(s.Solids),b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax,s.Volume/1000,"" if ok else "<<<<< "+str([round(q.Volume,1) for q in s.Solids])))
    s.exportBrep(OUT+n+".brep")
json.dump({"new":list(N),"remove":REMOVE},open(OUT+"parts_%s.json"%"".join(ST),"w"))
