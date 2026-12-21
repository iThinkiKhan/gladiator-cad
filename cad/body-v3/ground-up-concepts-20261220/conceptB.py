# Concept B "One-piece tub": spine + sponsons + noses printed as ONE hull, one lid over everything. Encoder geared BEHIND the drive wheel.
import sys, traceback; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gulib import *
try:
    D=Doc("ConceptB"); refs(D); TOP=HT+3; OX=-57.0
    prof=[(-10,FEND),(150,FEND),(165,33),(165,42),(146,HT),(-6,HT),(-25,42),(-25,33)]
    shell=prism_x(prof,OX,136).cut(Part.makeCompound([prism_y([(OX-1,HT-9),(OX-1,HT+1),(OX+9,HT+1)],-30,170),mir(prism_y([(OX-1,HT-9),(OX-1,HT+1),(OX+9,HT+1)],-30,170))]))
    cav=prism_y([(OX+W,FEND+W),(0,FEND+W),(0,HT+1),(OX+9.8,HT+1),(OX+W,HT-7.6)],-5,143)
    mid=box(0,-5,FEND-1,79,139,HT+1)
    nf=prism_x([(143,FEND+W+1),(150,FEND+W+1),(162.5,34),(162.5,41),(146,HT-5),(143,HT-5)],-48,127).cut(box(-1,140,0,80,142,90)); nb=nf.mirror(V(0,70,0),V(0,1,0))
    hull=shell.cut(Part.makeCompound([cav,mir(cav),mid]))
    hull=hull.cut(Part.makeCompound([nf.common(box(-60,142.9,0,140,170,90)),nb.common(box(-60,-40,0,0,-4.9,90)),nb.common(box(79,-40,0,140,-4.9,90)),box(9,-30,FEND-1,70,-2.4,44)]))
    fr=frame(D); hull=hull.fuse([fr,box(0,0,ARCH,2.1,140,HT),box(76.9,0,ARCH,79,140,HT),box(0,0,FEND,2.1,17.5,ARCH),box(76.9,0,FEND,79,17.5,ARCH),box(0,100,FEND,2.1,140,ARCH),box(76.9,100,FEND,79,140,ARCH),
                        box(-2.4,-5,FEND,0,143,HT),box(79,-5,FEND,81.4,143,HT)]).removeSplitter()
    c=[box(-3,8,26,10,14,38),box(69,8,26,82,14,38),box(-3,101,26,10,107,40),box(69,101,26,82,107,40)]
    for s in "LR": c+=tof(D,s,158.5,33,1)+tof(D,s,-18.5,33,-1)
    # geared encoder behind the drive wheel: 28T on the shaft coupler -> 28T idler with the magnet, sensor pocket in the rail leg
    gy,gz=131.5,14.2; d0=DRIVE["L"]
    c1=[cyl(18.2,6.2,(-6.4,gy,gz),(1,0,0)),box(-.4,gy-12,gz-11.9,4.4,gy+12,gz+12)]
    hull=hull.cut(Part.makeCompound(c+c1+[turn(x) for x in c1])); sol=sorted(hull.Solids,key=lambda s:-s.Volume); hull=sol[0]; D.P("tub solids",[round(x.Volume) for x in sol])
    D.add("Tub",hull,"spon",label="B1 one-piece hull")
    g1=gear(-5.6,-1.6,d0,AXZ,28,1.162,6.2); g2=gear(-5.6,-1.6,gy,gz,28,1.162,1.5); mg=cyl(2,1.6,(-2.2,gy,gz),(1,0,0)); br=Part.makeCompound([box(1.2,gy-11.5,gz-11,2.8,gy+11.5,gz+11.5),box(.4,gy-2.5,gz-3,1.2,gy+2.5,gz+3)]); cp=cyl(6,7.5,(-7,d0,AXZ),(1,0,0))
    for t,f in (("L",lambda s:s),("R",turn)):
        D.add("Gear1_"+t,f(g1),"enc",kind="deco"); D.add("Gear2_"+t,f(g2),"enc",kind="deco"); D.add("GearMag_"+t,f(mg),"lock",kind="deco"); D.add("AS5600_"+t,f(br),"hub",kind="elec"); D.add("Coupler_"+t,f(cp),"metal",kind="deco")
    bL,fL=driver(-28.2,116,41); bR,fR=driver(107.2,25,41)
    D.add("DrvBoardL",bL,(.12,.35,.70),kind="elec"); D.add("DrvFinsL",fL,"drv",kind="elec"); D.add("DrvBoardR",bR,(.12,.35,.70),kind="elec"); D.add("DrvFinsR",fR,"drv",kind="elec")
    D.add("S3",s3(-52,9,25),"elec",kind="elec"); D.add("PDB",pdb(88,56,25),"pwr",kind="elec"); D.add("HubBoard",hub(9.8,8.5,24),"hub",kind="elec")
    D.add("Speaker",Part.makeCompound([box(96,122,24,127,137,52)]),"spk",kind="elec")
    lid=prism_y([(OX+9,HT),(OX+12,TOP),(124,TOP),(127,HT)],-5.5,145.5)
    x,y=MAST; lid=lid.cut(Part.makeCompound([box(-51,98,HT-1,-7,134,TOP+1),box(86,7,HT-1,130-44+44,43,TOP+1),cyl(18.2,9,(x,y,HT-2)),box(x-18.2,y,HT-2,x+18.2,160,TOP+1),box(x-26,y-8.5,HT-2,x+26,160,TOP+1)]+[cyl(1.8,9,(xx,-1.5,HT-3)) for xx in (-30,109)]+[box(-46+k*9,82,HT-1,-42.5+k*9,94,TOP+1) for k in range(5)]+[box(90+k*8,48,HT-1,93.5+k*8,54,TOP+1) for k in range(5)]+[cyl(2.1,9,(a,b,HT-3)) for a in (-40,-13,92,119) for b in (72,)]))
    lid=lid.fuse(prism_y([(8,TOP),(12,TOP+3),(67,TOP+3),(71,TOP)],2,92)).removeSplitter()
    D.add("Lid",lid,"lid",label="B2 one lid"); D.add("ThumbScrew",Part.makeCompound([cyl(5,6,(-30,-1.5,TOP)),cyl(5,6,(109,-1.5,TOP))]),"metal",kind="elec")
    col,v,scr=twistlock(D,HT); m=D.items["Mast"]; m["s"]=m["s"].cut(groove(HT+1,HT+16)); m["o"].Shape=m["s"]
    D.add("LockCollar",col,"lock"); D.add("LockShoe",v,"hub",kind="elec"); D.add("LockScrew",scr,"metal",kind="elec")
    D.add("Switch",box(52.4,-27,46,65.6,-12,58),"lock",kind="deco"); D.add("Antenna",fuse([cyl(5,14,(-30,12,TOP)),cyl(4,100,(-30,12,TOP+14))]),(.12,.12,.13),kind="deco")
    lift=fuse([box(.6,26,4,19.2,91.3,43.4),box(.6,26,25,28.6,91.3,43.4),box(9.4,26,25,28.6,91.3,120)])
    for k in ("Tub","HubBoard","LockCollar"): D.P("outer cell lift path vs",k,round(lift.common(D.items[k]["s"]).Volume,1))
    D.P("INTERIOR sponsons cm3",round(2*cav.common(box(-60,-5,0,0,143,HT)).Volume/1000))
    bad=D.clash(ignore=(("Tub","ToF"),("Cell","Holder"),("Tub","Mast"),("LockCollar","LockScrew"),("LockShoe","LockScrew"),("Holder","Deck"),("ThumbScrew","Lid")))
    bd=D.bed()
    D.pts={"lid":(-30,60,TOP),"lidC":(40,45,TOP+3),"fins":(-29.5,110,71),"finsR":(108.5,25,71),"tofF":(106,160,30),"tofB":(106,-20,30),"tofBL":(-27,-20,30),"sponR":(136,90,40),"glacis":(40,158,50),"lock":(39.5,130,HT+12),"s3":(-30,45,40),"pdb":(108,86,40),"hub":(40,10,60),"spk":(112,130,50),"drvR":(108,25,55),"drvL":(-30,116,55),"thumb":(-30,-1.5,TOP+6),"g1":(-3.6,112,-22),"g2":(-3.6,136,20),"g2s":(-1.6,122,18),"board":(2,131.5,18),"cells":(40,60,22),"wheel":(-50,120,AXZ),"tubL":(OX,60,40),"rail":(73.5,70,HT)}
    D.shot("B_front",(-1,-1.25,-.55),hide=("Beam_",),focus=(39.5,70,108),height=400)
    D.shot("B_rear",(1,1.2,-.75),hide=("Head_",),focus=(39.5,62,30),height=290)
    D.shot("B_open",(-.35,.55,-1),hide=("Head_","Beam_","Lid","ThumbScrew","Antenna","Mast"),focus=(39.5,62,30),height=265)
    enc=("Gear1_L","Gear2_L","GearMag_L","AS5600_L","Coupler_L","DriveWheel_L","Track_L","R9_LeftMotor","Deck")
    D.shot("B_encoder",(1,-.55,-.25),only=enc,trans={"Track_L":78,"DriveWheel_L":60},focus=(-10,122,0),height=100)
    D.shot("B_encsec",(0,-1,0),only=enc+("Tub",),sect=box(-200,-50,-100,300,124.5,300),focus=(-14,120,8),height=110)
    D.finish(dict(bad=bad,bed=bd))
except Exception:
    open(HERE+"ConceptB.err","w").write(traceback.format_exc()); os._exit(1)
