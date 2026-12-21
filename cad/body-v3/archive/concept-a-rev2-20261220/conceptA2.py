# Concept A "Broadside": raised spine + two wide equipment sponsons + wire-free battery lid. Revision 2: built to Jim's measurements and the 2026-12-20 research.
import sys, traceback; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gulib import *
try:
    D=Doc("ConceptA2"); refs(D)
    fr=frame(D); TOP=HT+3                                  # flange/lids 3 thick on the rail tops
    FY=(20,60,134); ins=[(x,y) for x in (5.5,73.5) for y in FY]
    fr=cut(fr,[cyl(2.3,7,(x,y,HT-6.5)) for x,y in ins])
    gr=[key(y,z0-.4,HT+1,.2) for y,z0 in KEYS]; fr=cut(fr,gr+[mir(g) for g in gr])
    D.add("Frame",fr,"frame",label="A1 Spine: raised rails + mast socket")
    prof=[(-10,FEND),(150,FEND),(165,33),(165,47),(149,HT),(-9,HT),(-25,47),(-25,33)]
    def sponson(side):
        o=prism_x(prof,OUTX,0)
        o=o.cut(prism_y([(OUTX-1,HT-9),(OUTX-1,HT+1),(OUTX+9,HT+1)],-30,170))
        cav=prism_y([(OUTX+W,FEND+W),(-W,FEND+W),(-W,HT+1),(OUTX+9.8,HT+1),(OUTX+W,HT-7.6)],-5,145)
        n1=prism_x([(147.4,FEND+W+1),(150,FEND+W+1),(162.5,34),(162.5,46),(147.4,HT-4)],OUTX+11,-W-8)
        n2=n1.mirror(V(0,70,0),V(0,1,0))
        s=o.cut(Part.makeCompound([cav]))
        s=s.cut(Part.makeCompound([n1,n2]))
        fl=box(-W,-5,HT,9,145,TOP)                          # hook-over flange on the rail top
        s=s.fuse([fl]+[prism_y([(-W,53),(-W,HT),(-W-4.5,HT)],-5,145)]+[key(y,z0,HT-3) for y,z0 in KEYS]+[box(-W-4.5,y-5,HT-6,-W,y+5,HT) for y in FY]).removeSplitter()
        # wire windows to the spine (front, rear), flange screws, battery arch relief not needed (wall stays closed)
        c=[cyl(1.7,10,(5.5,y,HT-2)) for y in FY]+[cyl(3.3,1.6,(5.5,y,TOP-1.5)) for y in FY]
        c+=[box(-W-1,19,28,1,31,41),box(-W-1,87,28,1,98,41)]
        return s.cut(Part.makeCompound(c))
    spL=sponson("L"); spR=mir(spL)
    cut_n={"L":[],"R":[]}
    for s in "LR":
        cut_n[s]+=tof(D,s,158.5,33,1); cut_n[s]+=tof(D,s,-18.5,33,-1)
    # skirts and encoder cheeks: the same prints on both sides, right side turned round
    d0=DRIVE["L"]; pl,mg=magnet(); parts=dict(Skirt=(skirt2(),"spon","piece"),Cheek=(cheek2(),"enc","piece"),AS5600=(as5600(),"hub","elec"),MagnetPlug=(pl,"lock","elec"),Magnet6x2p5=(mg,"metal","elec"),
        SkirtScrew=(Part.makeCompound([cyl(2.8,1.8,(SKO+.1,y,26),(1,0,0)) for y in SKY]),"metal","elec"),CheekScrew=(Part.makeCompound([cyl(2.9,2.0,(-57.9,y,28.5),(1,0,0)).fuse(cyl(1.5,9,(-56,y,28.5),(1,0,0))) for y in (d0-9.2,d0+9.2)]),"metal","elec"))
    for s in "LR":
        for k,(v,c,kd) in parts.items(): D.add(k+"_"+s,v if s=="L" else turn(v),c,kind=kd,label="A6 "+k)
    XW=SKI+.15                                                           # skirt-side face of the stepped lower wall
    step=box(OUTX-1,-40,FEND-1,XW,181,SK_TOP+.3); wall=box(XW,-5.5,FEND,XW+2.4,146.5,SK_TOP+9)
    lip=box(OUTX+.6,-5.5,SK_TOP+.3,XW+2.4,146.5,SK_TOP+9)                 # solid band that carries the tongue groove
    pads=[box(XW,y-6,FEND,XW+8,y+6,30.5) for y in SKY]+[box(XW,d0-17.5,FEND,-46.6,d0+17.5,40)]
    pc=[cyl(2.3,7,(XW-1,y,26),(1,0,0)) for y in SKY]+[prism_y([(-60.1,SK_TOP-1),(XW,SK_TOP-1),(XW,SK_TOP+4.8),(-60.1,SK_TOP+4.8)],-.7,141.7)]
    pc+=[box(XW-1,d0-15.7,FEND-1,-52.9,d0+15.7,37.5),cyl(2.8,12,(-54,d0,28.5),(1,0,0))]+[cyl(2.3,5.3,(-53,y,28.5),(1,0,0)) for y in (d0-9.2,d0+9.2)]
    pc+=[box(OUTX-1,d0-18+k*8,50,-56,d0-13.5+k*8,54.5) for k in range(5)]  # low air intake beside the driver
    def fit(sp,f): return sp.cut(f(step)).fuse([f(wall),f(lip)]+[f(q) for q in pads]).cut(Part.makeCompound([f(q) for q in pc]))
    spL=fit(spL,lambda q:q).cut(Part.makeCompound(cut_n["L"])); spR=fit(spR,turn).cut(Part.makeCompound(cut_n["R"]))
    spL=max(spL.Solids,key=lambda s:s.Volume); spR=max(spR.Solids,key=lambda s:s.Volume)
    D.add("SponsonL",spL,"spon",label="A2 left sponson"); D.add("SponsonR",spR,"spon",label="A3 right sponson")
    # electronics inside
    bL,fL=driver(-28,116,41); bR,fR=driver(107,25,41)
    D.add("DrvBoardL",bL,(.12,.35,.70),kind="elec"); D.add("DrvFinsL",fL,"drv",kind="elec"); D.add("DrvBoardR",bR,(.12,.35,.70),kind="elec"); D.add("DrvFinsR",fR,"drv",kind="elec")
    D.add("S3",s3(-51.5,12,31),"elec",kind="elec"); D.add("PDB",pdb(88,56,25),"pwr",kind="elec"); D.add("HubBoard",hub(9.8,8.5,24),"hub",kind="elec")
    D.add("Speaker",Part.makeCompound([box(96,125,24,127,140,52),cyl(11,1.5,(111.5,140,38),(0,1,0))]),"spk",kind="elec")
    # lids
    def lid(side):
        l=prism_y([(OUTX+9,HT),(-W-.4,HT),(-W-.4,TOP),(OUTX+12,TOP)],-8.5,148.5)
        dy=116 if side=="L" else 25; cx=-28
        c=[box(cx-22,dy-18,HT-1,cx+22,dy+18,TOP+1)]+[cyl(1.7,9,(x,y,HT-3)) for x,y in ((-12,-7.0),(-12,147))]+([cyl(2.1,9,(x,y,HT-3)) for x in (-45,-13) for y in (20,60)] if side=="L" else [cyl(2.1,9,(x,y,HT-3)) for x in (-45,-13) for y in (75,125)])
        if side=="L": c+=[box(-50+k*9,82,HT-1,-46.5+k*9,94,TOP+1) for k in range(5)]
        else: c+=[box(-50+k*9,48,HT-1,-46.5+k*9,60,TOP+1) for k in range(5)]
        l=l.cut(Part.makeCompound(c)); return l if side=="L" else mir(l)
    # lid R is built in mirrored X so its driver window must sit at Y 25
    D.add("SideLidL",lid("L"),"lid",label="A5 left lid"); D.add("SideLidR",lid("R"),"lid",label="A5 right lid")
    def cowl(cx,dy):
        o=box(cx-24.5,dy-20.5,TOP,cx+24.5,dy+20.5,TOP+7.5).cut(prism_y([(cx-24.6,TOP+4.5),(cx-24.6,TOP+7.6),(cx-21.5,TOP+7.6)],0,200)).cut(prism_y([(cx+24.6,TOP+4.5),(cx+24.6,TOP+7.6),(cx+21.5,TOP+7.6)],0,200))
        c=[box(cx-22,dy-18,TOP-1,cx+22,dy+18,TOP+5)]+[box(cx-20,dy-17+k*5.7,TOP,cx+20,dy-13.2+k*5.7,TOP+9) for k in range(6)]
        return o.cut(Part.makeCompound(c))
    D.add("CowlL",cowl(-28,116),"cas",label="A8 driver grille"); D.add("CowlR",cowl(107,25),"cas",label="A8 driver grille")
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
    D.P("INTERIOR sponsons cm3",round((2*cav.Volume-4*0-2*(XW-OUTX)*(SK_TOP+9-FEND-W)*150)/1000)," spine bay above the cells cm3",round(61*96*(HT-22)/1000))
    g=lambda p,q: min(x.distToShape(y)[0] for x in D.items[p]["s"].Solids for y in [D.items[q]["s"]])
    for s in "LR":
        D.P("GAPS",s,"skirt-track %.1f skirt-drive wheel %.1f skirt-idler %.1f cheek-drive wheel %.1f cheek-track %.1f skirt-cheek %.2f chip-magnet %.2f sponson floor-track %.1f cowl-fins %.1f"%(g("Skirt_"+s,"Track_"+s),g("Skirt_"+s,"DriveWheel_"+s),g("Skirt_"+s,"Idler_"+s),
            g("Cheek_"+s,"DriveWheel_"+s),g("Cheek_"+s,"Track_"+s),g("Skirt_"+s,"Cheek_"+s),D.items["AS5600_"+s]["s"].distToShape(D.items["Magnet6x2p5_"+s]["s"])[0],g("Sponson"+s,"Track_"+s),D.items["Cowl"+s]["s"].distToShape(D.items["DrvFins"+s]["s"])[0]))
    for k in ("Skirt_L","Cheek_L","R9_P06","R9_LeftMotor"): D.P("above floor",k,"%.1f"%(D.items[k]["s"].BoundBox.ZMin-FLOOR))
    # skirt removal: tilt the bottom out about the tongue, then pull down and away
    q=D.items["Skirt_L"]["s"].copy(); q.rotate(V(-59,0,SK_TOP+4),V(0,1,0),4); q2=q.copy(); q2.translate(V(0,0,-6)); q3=q.copy(); q3.translate(V(-12,0,-8))
    for nm,w in (("tilted 4 deg",q),("down 6",q2),("away",q3)): D.P("skirt off, vs sponson/cheek/wheel",nm,[round(w.common(D.items[k]["s"]).Volume,1) for k in ("SponsonL","Cheek_L","DriveWheel_L")])
    # sponson drops straight down onto the keys
    for dz in (3,15,40): w=D.items["SponsonL"]["s"].copy(); w.translate(V(0,0,dz)); D.P("sponson lift",dz,"vs frame",round(w.common(D.items["Frame"]["s"]).Volume,1))
    ring=lambda x,y,z,dx: cyl(3.3,4,(x,y,z),(dx,0,0)).cut(cyl(2.3,4,(x,y,z),(dx,0,0)))
    sp=D.items["SponsonL"]["s"]; D.P("M3 insert walls: cheek",[round(100*ring(-52.5,y,28.5,1).common(sp).Volume/ring(-52.5,y,28.5,1).Volume) for y in (d0-9.2,d0+9.2)],"skirt",[round(100*ring(XW+.2,y,26,1).common(sp).Volume/ring(XW+.2,y,26,1).Volume) for y in SKY],
        "flange",[round(100*cyl(3.3,5,(x,y,HT-5.5)).cut(cyl(2.3,5,(x,y,HT-5.5))).common(D.items["Frame"]["s"]).Volume/cyl(3.3,5,(x,y,HT-5.5)).cut(cyl(2.3,5,(x,y,HT-5.5))).Volume) for x,y in ins])
    D.P("overall width %.1f"%(D.items["SponsonR"]["s"].BoundBox.XMax-D.items["SponsonL"]["s"].BoundBox.XMin))
    exec(open(HERE+"balance.py").read())
    bad=D.clash(ignore=(("Sponson","ToF"),("XX","AS5600"),("Skirt_","SkirtScrew"),("CheekScrew","Sponson"),("CheekScrew","Cheek"),("Magnet6","MagnetPlug"),("Cell","Holder"),("Frame","Mast"),("LockCollar","LockScrew"),("LockShoe","LockScrew"),("Holder","Deck"),("RearPanel","Switch"),("Head_","Lock"),("ThumbScrew","BatteryLid")))
    bd=D.bed()
    D.pts=dict(lidL=(-30,60,TOP),lidR=(115,100,TOP),lidC=(40,45,TOP+3),fins=(-29.5,110,71),finsR=(108.5,25,71),skL=(OUTX,60,-8),skR=(138,80,-8),hatL=(OUTX,120,AXZ),hatR=(141,21,AXZ),cowlR=(107,25,75),cowlL=(-28,116,75),ventL=(OUTX,118,52),idlL=(OUTX,11,AXZ),idlR=(138,130,AXZ),tofF=(106,160,30),tofL=(-27,160,30),tofB=(106,-20,30),tofBL=(-27,-20,30),
               sponR=(138,90,40),sponL=(OUTX,60,40),lock=(39.5,96,HT+12),s3=(-30,45,40),pdb=(108,86,40),hub=(40,10,60),spk=(112,132,50),cell=(40,60,23),frame=(73.5,60,HT),frameX=(5.5,60,55),cells=(10,60,13),mast=(39.5,113,95),cas=(40,60,-20),sock=(39.5,100,15),drvR=(108,25,55),drvL=(-30,116,55),rail=(73.5,90,HT))
    headh=("Head_","Beam_")
    D.shot("A2_front",(-1,-1.25,-.55),hide=("Beam_",),focus=(39.5,70,108),height=400)
    D.shot("A2_rear",(1,1.2,-.75),hide=("Head_",),focus=(39.5,62,30),height=290)
    D.shot("A2_open",(-.35,.55,-1),hide=("Head_","Beam_","SideLid","Cowl","BatteryLid","ThumbScrew","Antenna","Mast"),focus=(39.5,62,30),height=265)
    ghost=cyl(9.2,65,(19.2,26.2,34.3),(0,1,0)); gh2=cyl(9.2,65,(26,26.2,92),(0,1,0))
    D.add("GhostCell",ghost,(1.,.9,.45),tr=35,kind="deco"); D.add("GhostCell2",gh2,(1.,.9,.45),tr=35,kind="deco")
    D.shot("A2_section",(.0,1,-.0),hide=("Head_","Beam_","BatteryLid","ThumbScrew","Mast","Lock","Antenna","RearPanel","FrontPanel","AS5600","Magnet"),sect=box(-200,60,-100,300,400,300),focus=(39.5,60,25),height=160)
    [setattr(D.items[g]["o"].ViewObject,"Visibility",False) for g in ("GhostCell","GhostCell2")]
    del D.items["GhostCell"],D.items["GhostCell2"]
    D.shot("A2_side",(1,0,-.02),hide=("Beam_","Antenna"),focus=(39.5,70,110),height=350)
    D.shot("A2_sidelow",(1,-.35,-.28),hide=("Head_","Beam_","Antenna"),focus=(-30,68,12),height=180)
    D.shot("A2_skirtoff",(1,-.45,-.28),hide=("Head_","Beam_","Antenna"),moves={"Skirt_L":(-75,-10,-52),"SkirtScrew_L":(-105,-10,-52)},focus=(-40,64,-8),height=235)
    enc=("Cheek_L","AS5600_L","MagnetPlug_L","Magnet6x2p5_L","CheekScrew_L","DriveWheel_L","Track_L","SponsonL")
    D.shot("A2_encexp",(1,-.75,-.3),only=enc,moves={"Cheek_L":(-30,0,0),"AS5600_L":(-30,34,0),"MagnetPlug_L":(-14,0,0),"Magnet6x2p5_L":(-20,0,0),"CheekScrew_L":(-52,0,0)},focus=(-70,118,2),height=118)
    D.shot("A2_encsec",(0,1,0),only=enc+("Skirt_L","Frame","Deck","R9_LeftMotor"),sect=box(-200,120,-100,300,400,300),focus=(-47,120,-2),height=76)
    t1,t2=centretool(); D.add("ToolPlate",t1,"cell",kind="deco"); D.add("ToolPin",t2,"cell",kind="deco")
    D.shot("A2_tool",(1,-.75,-.3),only=("Cheek_L","CheekScrew_L","DriveWheel_L","Track_L","SponsonL","Tool"),moves={"ToolPin":(-22,0,0),"ToolPlate":(0,14,0)},focus=(-60,118,2),height=110)
    for k in ("ToolPlate","ToolPin"): D.items[k]["o"].ViewObject.Visibility=False
    tl={k:D.items.pop(k) for k in ("ToolPlate","ToolPin")}
    D.shot("A2_key",(-1,.5,-.75),only=("Frame","SponsonL","LockCollar"),moves={"SponsonL":(-14,0,46)},focus=(-5,66,52),height=205)
    D.shot("A2_under",(.6,-.8,.75),hide=("Head_","Beam_","Antenna"),focus=(39.5,70,0),height=270)
    D.shot("A2_fins",(-.5,-1,-.8),hide=("Head_","Beam_","Antenna"),focus=(-20,110,60),height=115)
    D.finish(dict(bad=bad,bed=bd,balance=BAL))
except Exception:
    open(HERE+"ConceptA2.err","w").write(traceback.format_exc()); os._exit(1)
