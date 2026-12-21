# Concept C "Casemate": low fender bins with flat tops + one hinged electronics box behind the mast. Encoder roller rides the track top.
import sys, traceback; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gulib import *
try:
    D=Doc("ConceptC"); refs(D); OX=-54.0; FT=42.0
    fr=frame(D); D.add("Frame",cut(fr,[cyl(2.3,7,(x,y,HT-6.5)) for x in (5.5,73.5) for y in (104,134)]),"frame",label="C1 spine")
    prof=[(-10,FEND),(150,FEND),(166,30),(166,36),(152,FT),(-12,FT),(-26,36),(-26,30)]
    s=prism_x(prof,OX,0); cav=box(OX+W,-5,FEND+W,-W,145,FT+1)
    n1=prism_x([(147.4,FEND+W+1),(150,FEND+W+1),(163,31),(163,35),(147.4,FT-3)],OX+8,-8); s=s.cut(Part.makeCompound([cav,n1,n1.mirror(V(0,70,0),V(0,1,0))]))
    s=s.fuse([box(-.1,y-7,FT-12,2,y+7,FT) for y in (10,108,128)]).removeSplitter()
    ry,rz=90.0,19.6                                         # track roller
    rc=[box(-33,ry-13,FEND-1,-21,ry+13,FEND+W+1)]
    cutsL,cutsR=list(rc),[turn(x) for x in rc]
    for q,c in (("L",cutsL),("R",cutsR)): c+=tof(D,q,159.5,31.5,1)+tof(D,q,-19.5,31.5,-1)
    cutsL+=[box(-W-1,y,24,3,y+10,36) for y in (5,104)]; cutsR+=[mir(box(-W-1,y,24,3,y+10,36)) for y in (5,104)]
    fl=s.cut(Part.makeCompound(cutsL)); frr=mir(s).cut(Part.makeCompound(cutsR))
    D.add("FenderL",max(fl.Solids,key=lambda q:q.Volume),"spon",label="C2 left fender bin"); D.add("FenderR",max(frr.Solids,key=lambda q:q.Volume),"spon",label="C3 right fender bin")
    lid=box(OX,-12,FT,0,152,FT+3).cut(Part.makeCompound([cyl(2.1,9,(x,y,FT-3)) for x in (-44,-27,-10) for y in (5,35,65)]+[cyl(1.7,9,(x,y,FT-3)) for x,y in ((-27,-9),(-27,148))]))
    D.add("FenderLidL",lid,"lid",label="C4 fender lid"); D.add("FenderLidR",mir(lid),"lid",label="C4 fender lid")
    # roller encoder in each bin (left front-ish, right rear-ish), on a short sprung rocker INSIDE the bin
    teeth=[cyl(9.6,8,(-31,ry,rz),(1,0,0))]
    for k in range(9):
        b=box(-30,-1.4,9,-24,1.4,12.3); b.rotate(V(0,0,0),V(1,0,0),k*40); b.translate(V(0,ry,rz)); teeth.append(b)
    roll=Part.makeCompound(teeth+[cyl(2.5,12,(-33,ry,rz),(1,0,0))])
    rock=fuse([box(-36,ry-34,rz-4,-33,ry+5,rz+4),box(-22,ry-34,rz-4,-19,ry+5,rz+4),cyl(4,17,(-36,ry-32,rz),(1,0,0))]); rock=rock.common(box(-60,0,FEND+W+.2,0,200,60))
    br=Part.makeCompound([box(-17.2,ry-11.5,FEND+W+.5,-15.6,ry+11.5,FEND+W+21.5),box(-18.2,ry-2.5,rz-3+3,-17.2,ry+2.5,rz+3)])
    for t,f in (("L",lambda q:q),("R",turn)): D.add("Roller_"+t,f(roll),"enc",kind="deco"); D.add("Rocker_"+t,f(rock),"lock",kind="deco"); D.add("AS5600_"+t,f(br),"hub",kind="deco")
    # drivers in open air on the front fenders
    for t,cx in (("L",-27.5),("R",106.5)):
        b,f=driver(cx,120,60); D.add("DrvBoard"+t,b,(.12,.35,.70),kind="elec"); D.add("DrvFins"+t,f,"drv",kind="elec")
        D.add("DrvStand"+t,Part.makeCompound([fuse([box(cx-24.7,y0,FT+3,cx+24.7,y0+3,60),box(cx-24.7,y0-(5 if y0<110 else -3),FT+3,cx+24.7,y0+(0 if y0<110 else 8),FT+6)]).cut(box(cx-18,y0-9,FT+7,cx+18,y0+9,61)) for y0 in (95.2,142)]),"roof",label="C6 driver stands")
    # casemate: tilts back on a rear hinge, wiring loops past the hinge
    B0,B1=HT+.4,HT+42; X0,X1,Y0,Y1=-34,113,-16,92
    def loft(x0,x1,y0,y1,z0,z1,t):
        a=Part.makePolygon([V(x0,y0,z0),V(x1,y0,z0),V(x1,y1,z0),V(x0,y1,z0),V(x0,y0,z0)]); b=Part.makePolygon([V(x0+t,y0+t*.6,z1),V(x1-t,y0+t*.6,z1),V(x1-t,y1-t*.6,z1),V(x0+t,y1-t*.6,z1),V(x0+t,y0+t*.6,z1)]); return Part.makeLoft([a,b],True)
    case=loft(X0,X1,Y0,Y1,B0,B1,14).cut(loft(X0+W,X1-W,Y0+W,Y1-W,B0+W,B1-W,14))
    vents=[box(X1-30,15+k*8,B0+12,X1+5,18.5+k*8,B0+28) for k in range(8)]+[box(X0-5,15+k*8,B0+12,X0+30,18.5+k*8,B0+28) for k in range(8)]
    case=case.cut(Part.makeCompound(vents))
    base=case.common(box(-100,-100,B0,200,200,B0+12)); cover=case.common(box(-100,-100,B0+12,200,200,200))
    E={"CaseBase":(base,"lid","piece"),"CaseCover":(cover,"roof","piece"),"CaseS3":(s3(-25,6,B0+6),"elec","elec"),"CasePDB":(pdb(64,16,B0+4),"pwr","elec"),
       "CaseHub":(Part.makeCompound([box(27,12,B0+6,64,72,B0+7.6),box(33,20,B0+7.6,51,41,B0+12),box(33,48,B0+7.6,59,63,B0+11)]),"hub","elec"),"CaseSpk":(box(28,74,B0+3,59,83,B0+27),"spk","elec")}
    def tilt(q): q=q.copy(); q.rotate(V(0,Y0,B0),V(1,0,0),78); return q
    for k,(q,c,kd) in E.items(): D.add(k,q,c,kind=kd)
    D.add("HingeLugs",Part.makeCompound([box(2,-19,HT-12,9,0,HT),box(70,-19,HT-12,77,0,HT)]),"frame",kind="deco"); D.add("HingePin",cyl(1.5,83,(-2,-16,HT-4),(1,0,0)),"metal",kind="deco")
    col,v,scr=twistlock(D,HT); m=D.items["Mast"]; m["s"]=m["s"].cut(groove(HT+1,HT+16)); m["o"].Shape=m["s"]
    D.add("LockCollar",col,"lock"); D.add("LockShoe",v,"hub",kind="elec"); D.add("LockScrew",scr,"metal",kind="elec")
    D.add("RearPanel",box(9.2,.2,6,69.8,2.6,43.8),"roof"); D.add("Switch",box(52.4,-4,24.4,65.6,0,37.6),"lock",kind="deco"); D.add("FrontPanel",box(17,137.4,24,62,139.8,54),"roof"); D.add("Antenna",fuse([cyl(5,14,(-20,4,B1)),cyl(4,100,(-20,4,B1+14))]),(.12,.12,.13),kind="deco")
    D.P("INTERIOR bins cm3",round(2*cav.common(box(-60,-5,0,0,145,FT)).Volume/1000),"casemate cm3",round(loft(X0+W,X1-W,Y0+W,Y1-W,B0+W,B1-W,14).Volume/1000))
    bad=D.clash(ignore=(("Fender","ToF"),("Cell","Holder"),("Frame","Mast"),("LockCollar","LockScrew"),("LockShoe","LockScrew"),("Holder","Deck")))
    bd=D.bed()
    D.pts={"case":(100,40,HT+25),"caseT":(40,40,B1),"fender":(130,60,30),"fins":(-27,116,90),"finsR":(106,120,90),"shelfR":(106,40,FT+3),"shelfL":(-40,30,FT+3),"tofF":(106,160,30),"tofB":(106,-20,30),"tofBL":(-27,-20,30),"lock":(39.5,130,HT+12),"cells":(40,60,23),"hinge":(5,-16,HT-4),"roller":(-27,90,20),"rocker":(-34.5,66,24),"board":(-16,90,32),"trk":(-27,40,9),"floor":(-50,30,FEND+W),"s3":(-1,-30,90),"rail":(73.5,70,HT),"stand":(131,98,52)}
    D.shot("C_front",(-1,-1.25,-.55),hide=("Beam_",),focus=(39.5,70,108),height=400)
    D.shot("C_rear",(1,1.2,-.75),hide=("Head_",),focus=(39.5,62,42),height=310)
    keep={k:D.items[k]["s"] for k in E}
    for k in E:
        if k!="CaseCover": D.items[k]["o"].Shape=tilt(keep[k]); D.items[k]["s"]=tilt(keep[k])
    D.shot("C_open",(-.75,-.75,-.85),hide=("Head_","Beam_","CaseCover","Antenna","FenderLidL","FenderLidR"),focus=(39.5,45,55),height=330)
    for k in E: D.items[k]["o"].Shape=keep[k]; D.items[k]["s"]=keep[k]
    D.shot("C_encoder",(.9,-.6,-.8),hide=("FenderLid",),only=("Roller_L","Rocker_L","AS5600_L","Track_L","FenderL","DriveWheel_L"),sect=box(-44,-100,-100,50,300,300),focus=(-28,84,18),height=85)
    D.finish(dict(bad=bad,bed=bd))
except Exception:
    open(HERE+"ConceptC.err","w").write(traceback.format_exc()); os._exit(1)
