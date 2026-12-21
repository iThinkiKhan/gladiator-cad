# Concept A "Broadside": raised spine + two wide equipment sponsons + wire-free battery lid. Encoder faces the drive hub.
import sys, traceback; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gulib import *
try:
    D=Doc("ConceptA"); refs(D)
    fr=frame(D); TOP=HT+3                                  # flange/lids 3 thick on the rail tops
    ins=[(5.5,12),(5.5,60),(5.5,104),(73.5,12),(73.5,60),(73.5,104)]
    fr=cut(fr,[cyl(2.3,7,(x,y,HT-6.5)) for x,y in ins])
    D.add("Frame",fr,"frame",label="A1 Spine: raised rails + mast socket")
    prof=[(-10,FEND),(150,FEND),(165,31),(165,47),(149,HT),(-9,HT),(-25,47),(-25,31)]
    def sponson(side):
        o=prism_x(prof,OUTX,0)
        o=o.cut(prism_y([(OUTX-1,HT-9),(OUTX-1,HT+1),(OUTX+9,HT+1)],-30,170))
        cav=prism_y([(OUTX+W,FEND+W),(-W,FEND+W),(-W,HT+1),(OUTX+9.8,HT+1),(OUTX+W,HT-7.6)],-5,145)
        n1=prism_x([(147.4,FEND+W+1),(150,FEND+W+1),(162.5,32),(162.5,46),(147.4,HT-4)],OUTX+11,-W-8)
        n2=n1.mirror(V(0,70,0),V(0,1,0))
        s=o.cut(Part.makeCompound([cav]))
        s=s.cut(Part.makeCompound([n1,n2]))
        fl=box(-W,-5,HT,9,145,TOP)                          # hook-over flange on the rail top
        s=s.fuse([fl]+[box(-W-4.5,y-5,HT-6,-W,y+5,HT) for y in (12,60,104)]).removeSplitter()
        # wire windows to the spine (front, rear), flange screws, battery arch relief not needed (wall stays closed)
        c=[cyl(1.7,10,(5.5,y,HT-2)) for y in (12,60,104)]+[cyl(3.3,1.6,(5.5,y,TOP-1.5)) for y in (12,60,104)]
        c+=[box(-W-1,8,26,1,22,38),box(-W-1,100,26,1,112,40)]
        return s.cut(Part.makeCompound(c))
    spL=sponson("L"); spR=mir(spL)
    cut_n={"L":[],"R":[]}
    for s in "LR":
        cut_n[s]+=tof(D,s,158.5,33,1); cut_n[s]+=tof(D,s,-18.5,33,-1)
    # full track skirts; lower sponson wall steps in 3 mm so the skirt sits flush, pads carry the M3 heat-sets
    for s in "LR":
        for k,v in skirt(s).items(): D.add(k+"_"+s,v,{"Skirt":"spon","HatchSensor":"enc","HatchBlank":"roof","AS5600":"hub","MagnetPlug":"lock","SkirtScrew":"metal"}[k],kind="piece" if k[:2] in("Sk","Ha") and k!="SkirtScrew" else "elec",label="A6 "+k)
    step=box(OUTX-1,-40,FEND-1,SK_IN+.15,181,SK_TOP+.3); wall=box(SK_IN+.15,-5.5,FEND,SK_IN+2.6,146.5,SK_TOP+3)
    pads=[box(SK_IN+.15,y-6,FEND,SK_IN+7.5,y+6,24.6) for y in (10,70.5,131)]; pc=[cyl(2.3,6.5,(SK_IN,y,21),(1,0,0)) for y in (10,70.5,131)]
    ww=[box(OUTX,117,17.5,SK_IN+8,123,24)]                  # sensor lead into the bay
    lip=box(OUTX+.6,-5.5,SK_TOP+.3,SK_IN+2.6,146.5,SK_TOP+3)
    def fit(sp,f): return sp.cut(f(step)).fuse([f(wall),f(lip)]+[f(q) for q in pads]).cut(Part.makeCompound([f(q) for q in pc+ww]))
    spL=fit(spL,lambda q:q).cut(Part.makeCompound(cut_n["L"])); spR=fit(spR,turn).cut(Part.makeCompound(cut_n["R"]))
    spL=max(spL.Solids,key=lambda s:s.Volume); spR=max(spR.Solids,key=lambda s:s.Volume)
    D.add("SponsonL",spL,"spon",label="A2 left sponson"); D.add("SponsonR",spR,"spon",label="A3 right sponson")
    # electronics inside
    bL,fL=driver(-29.5,116,41); bR,fR=driver(108.5,25,41)
    D.add("DrvBoardL",bL,(.12,.35,.70),kind="elec"); D.add("DrvFinsL",fL,"drv",kind="elec"); D.add("DrvBoardR",bR,(.12,.35,.70),kind="elec"); D.add("DrvFinsR",fR,"drv",kind="elec")
    D.add("S3",s3(-51.6,12,26),"elec",kind="elec"); D.add("PDB",pdb(88,56,25),"pwr",kind="elec"); D.add("HubBoard",hub(9.8,8.5,24),"hub",kind="elec")
    D.add("Speaker",Part.makeCompound([box(96,125,24,127,140,52),cyl(11,1.5,(111.5,140,38),(0,1,0))]),"spk",kind="elec")
    # lids
    def lid(side):
        l=prism_y([(OUTX+9,HT),(-W-.4,HT),(-W-.4,TOP),(OUTX+12,TOP)],-8.5,148.5)
        dy=116 if side=="L" else 25; cx=-29.5
        c=[box(cx-22,dy-18,HT-1,cx+22,dy+18,TOP+1)]+[cyl(1.7,9,(x,y,HT-3)) for x,y in ((-12,-7.0),(-12,147))]+([cyl(2.1,9,(x,y,HT-3)) for x in (-45,-13) for y in (20,60)] if side=="L" else [cyl(2.1,9,(x,y,HT-3)) for x in (-45,-13) for y in (75,125)])
        if side=="L": c+=[box(-50+k*9,82,HT-1,-46.5+k*9,94,TOP+1) for k in range(5)]
        else: c+=[box(-50+k*9,48,HT-1,-46.5+k*9,60,TOP+1) for k in range(5)]
        l=l.cut(Part.makeCompound(c)); return l if side=="L" else mir(l)
    # lid R is built in mirrored X so its driver window must sit at Y 25
    D.add("SideLidL",lid("L"),"lid",label="A5 left lid"); D.add("SideLidR",lid("R"),"lid",label="A5 right lid")
    cen=fuse([box(-1,-1,TOP,80,94,TOP+3),box(10.5,8,HT+.5,68.5,93,TOP)]).cut(Part.makeCompound([box(13,10.5,HT-1,66,90.5,TOP+.01),cyl(1.8,10,(39.5,3.5,HT))]))
    D.add("BatteryLid",cen,"roof",label="A4 battery lid, no wires")
    D.add("ThumbScrew",Part.makeCompound([cyl(5,7,(39.5,3.5,TOP+3))]),"metal",kind="elec")
    col,v,scr=twistlock(D,HT); g0=groove(HT+1,HT+16)
    D.items["Mast"]["s"]=D.items["Mast"]["s"].cut(g0); D.items["Mast"]["o"].Shape=D.items["Mast"]["s"]
    D.add("LockCollar",col,"lock",label="A7 mast twist lock"); D.add("LockShoe",v,"hub",kind="elec"); D.add("LockScrew",scr,"metal",kind="elec")
    panels(D,(-30,8,TOP))
    # battery lift path: outer cell straight up 21, in 10, then up and out
    lift=fuse([box(.6,26,4,19.2,91.3,43.4),box(.6,26,25,28.6,91.3,43.4),box(9.4,26,25,28.6,91.3,120)])
    for k in ("Frame","SponsonL","HubBoard","LockCollar"): D.P("outer cell lift path vs",k,round(lift.common(D.items[k]["s"]).Volume,1))
    D.P("lid opening between rails 61 wide x 79 long")
    cav=prism_y([(OUTX+W,FEND+W),(-W,FEND+W),(-W,HT),(OUTX+9.8,HT),(OUTX+W,HT-7.6)],-5,145)
    D.P("INTERIOR sponsons cm3",round((2*cav.Volume-4*0-2*(SK_IN+2.6-OUTX-W)*(SK_TOP+3-FEND-W)*150)/1000)," spine bay above the cells cm3",round(61*96*(HT-22)/1000))
    for s in "LR":
        D.P("SKIRT",s,"gap to track %.1f, to drive wheel %.1f mm; bottom edge %.0f mm above the estimated floor"%(D.items["Skirt_"+s]["s"].distToShape(D.items["Track_"+s]["s"])[0],D.items["Skirt_"+s]["s"].distToShape(D.items["DriveWheel_"+s]["s"])[0],SK_BOT-FLOOR),
            "| hatch gap to wheel %.1f"%D.items["HatchSensor_"+s]["s"].distToShape(D.items["DriveWheel_"+s]["s"])[0],"| chip to magnet %.2f"%D.items["AS5600_"+s]["s"].distToShape(D.items["MagnetPlug_"+s]["s"])[0])
    low=min(D.items[k]["s"].BoundBox.ZMin for k in D.items if k.startswith(("Skirt","Hatch","AS5600"))); D.P("lowest point of skirt, hatch, sensor: %.1f mm above the estimated floor"%(low-FLOOR))
    for s in "LR":
        q=D.items["Skirt_"+s]["s"]; d0=DRIVE["L"]; i0=IDLER["L"]; f=(lambda z:z) if s=="L" else turn
        w=[f(cyl(2.4,4,(OUTX+2,y+20.8*math.cos(math.radians(k)),AXZ+20.8*math.sin(math.radians(k))),(1,0,0)).cut(cyl(1.4,4,(OUTX+2,y+20.8*math.cos(math.radians(k)),AXZ+20.8*math.sin(math.radians(k))),(1,0,0)))) for y in (d0,i0) for k in HATCH_ANG]
        D.P("hatch heat-sets",s,"1 mm wall solid %",[round(100*x.common(q).Volume/x.Volume) for x in w])
    bb=[D.items["Skirt_"+s]["s"].BoundBox for s in "LR"]; D.P("overall width %.1f"%(bb[1].XMax-bb[0].XMin))
    bad=D.clash(ignore=(("Sponson","ToF"),("HatchSensor","AS5600"),("Skirt_","SkirtScrew"),("Hatch","SkirtScrew"),("Cell","Holder"),("Frame","Mast"),("LockCollar","LockScrew"),("LockShoe","LockScrew"),("Holder","Deck"),("RearPanel","Switch"),("Head_","Lock"),("ThumbScrew","BatteryLid")))
    bd=D.bed()
    D.pts=dict(lidL=(-30,60,TOP),lidR=(115,100,TOP),lidC=(40,45,TOP+3),fins=(-29.5,110,71),finsR=(108.5,25,71),skL=(OUTX,60,-8),skR=(138,80,-8),hatL=(OUTX,120,AXZ),hatR=(138,21,AXZ),idlL=(OUTX,11,AXZ),idlR=(138,130,AXZ),tofF=(106,160,30),tofL=(-27,160,30),tofB=(106,-20,30),tofBL=(-27,-20,30),
               sponR=(138,90,40),sponL=(OUTX,60,40),lock=(39.5,96,HT+12),s3=(-30,45,40),pdb=(108,86,40),hub=(40,10,60),spk=(112,132,50),cell=(40,60,23),frame=(73.5,60,HT),frameX=(5.5,60,55),cells=(10,60,13),mast=(39.5,113,95),cas=(40,60,-20),sock=(39.5,100,15),drvR=(108,25,55),drvL=(-30,116,55),rail=(73.5,90,HT))
    headh=("Head_","Beam_")
    D.shot("A_front",(-1,-1.25,-.55),hide=("Beam_",),focus=(39.5,70,108),height=400)
    D.shot("A_rear",(1,1.2,-.75),hide=("Head_",),focus=(39.5,62,30),height=290)
    D.shot("A_open",(-.35,.55,-1),hide=("Head_","Beam_","SideLid","BatteryLid","ThumbScrew","Antenna","Mast"),focus=(39.5,62,30),height=265)
    ghost=cyl(9.2,65,(19.2,26.2,34.3),(0,1,0)); gh2=cyl(9.2,65,(26,26.2,92),(0,1,0))
    D.add("GhostCell",ghost,(1.,.9,.45),tr=35,kind="deco"); D.add("GhostCell2",gh2,(1.,.9,.45),tr=35,kind="deco")
    D.shot("A_section",(.0,1,-.0),hide=("Head_","Beam_","BatteryLid","ThumbScrew","Mast","Lock","Antenna","RearPanel","FrontPanel","AS5600","Magnet"),sect=box(-200,60,-100,300,400,300),focus=(39.5,60,25),height=160)
    [setattr(D.items[g]["o"].ViewObject,"Visibility",False) for g in ("GhostCell","GhostCell2")]
    del D.items["GhostCell"],D.items["GhostCell2"]
    D.shot("A_side",(1,0,-.02),hide=("Beam_","Antenna"),focus=(39.5,70,112),height=345)
    D.shot("A_sidelow",(1,-.35,-.28),hide=("Head_","Beam_","Antenna"),focus=(-30,68,12),height=175)
    ex=("Skirt","Hatch","AS5600","Magnet")
    D.shot("A_encoder",(1,-.8,-.35),only=("Skirt_L","HatchSensor_L","HatchBlank_L","AS5600_L","MagnetPlug_L","DriveWheel_L","Idler_L","Track_L","SponsonL","SideLidL"),moves={"Skirt_L":(-70,0,0),"HatchSensor_L":(-125,0,0),"HatchBlank_L":(-95,0,0),"AS5600_L":(-100,0,0),"MagnetPlug_L":(-14,0,0)},focus=(-80,75,6),height=225)
    D.shot("A_encsec",(0,1,0),only=("Skirt_L","HatchSensor_L","AS5600_L","MagnetPlug_L","DriveWheel_L","Track_L","SponsonL","Frame","Deck","R9_LeftMotor"),sect=box(-200,120,-100,300,400,300),focus=(-28,120,2),height=100)
    D.finish(dict(bad=bad,bed=bd))
except Exception:
    open(HERE+"ConceptA.err","w").write(traceback.format_exc()); os._exit(1)
