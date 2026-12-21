# Labelled sheets for the 2026-12-20 ground-up concepts. python sheets.py
import json,os
from PIL import Image,ImageDraw,ImageFont
F=("C:/Windows/Fonts/segoeui.ttf","C:/Windows/Fonts/segoeuib.ttf") if os.name=="nt" else ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
f=lambda s,b=0: ImageFont.truetype(F[b],s)
J={c:json.load(open(f"Concept{c}.json"))["shots"] for c in "ABCH"}
INK=(25,28,32); SUB=(95,100,108); RED=(190,35,35); GRN=(20,125,60)
def pic(name,w,h,crop=None,labels=(),pad=0):
    """labels: (key,text,dx,dy) offsets in final pixels from the point"""
    s=J[name[0]][name]; im=Image.open(s["file"]).convert("RGB"); W,H=s["size"]; im=im.resize((W,H)) if im.size!=(W,H) else im
    if crop: bb=tuple(int(v) for v in (crop[0]*W,crop[1]*H,crop[2]*W,crop[3]*H))
    else:
        b=Image.eval(im,lambda v:255-v).getbbox(); m=14; bb=(max(0,b[0]-m),max(0,b[1]-m),min(W,b[2]+m),min(H,b[3]+m))
    c=im.crop(bb); k=min(w/c.width,h/c.height); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS)
    o=Image.new("RGB",(w,h),"white"); ox,oy=(w-c.width)//2,(h-c.height)//2; o.paste(c,(ox,oy)); d=ImageDraw.Draw(o)
    for key,txt,dx,dy in labels:
        if isinstance(key,str): p=s["pts"][key]; x,y=p[0],H-p[1]
        else: x,y=key[0]*W,key[1]*H
        x,y=ox+(x-bb[0])*k,oy+(y-bb[1])*k; tag(d,x,y,x+dx,y+dy,txt,w,h)
    return o
def tag(d,x,y,lx,ly,txt,w,h,size=21):
    ft=f(size,1); L=txt.split("\n"); tw=max(d.textlength(t,font=ft) for t in L); th=len(L)*(size+5)
    lx=min(max(lx,tw/2+9),w-tw/2-9); ly=min(max(ly,th/2+7),h-th/2-7)
    d.line([(x,y),(lx,ly)],fill=INK,width=3); d.ellipse([x-5,y-5,x+5,y+5],fill=INK)
    d.rounded_rectangle([lx-tw/2-8,ly-th/2-5,lx+tw/2+8,ly+th/2+5],7,fill="white",outline=INK,width=2)
    for i,t in enumerate(L): d.text((lx-d.textlength(t,font=ft)/2,ly-th/2+i*(size+5)-1),t,font=ft,fill=INK)
def wrap(d,x,y,w,txt,ft,fill=INK,lh=None):
    lh=lh or int(ft.size*1.32)
    for para in txt.split("\n"):
        line=""
        for word in para.split():
            t=(line+" "+word).strip()
            if d.textlength(t,font=ft)>w: d.text((x,y),line,font=ft,fill=fill); y+=lh; line=word
            else: line=t
        d.text((x,y),line,font=ft,fill=fill); y+=lh
    return y
def head(d,t,s,w):
    d.text((50,30),t,font=f(50,1),fill=INK); wrap(d,52,98,w-100,s,f(26),SUB)

# ---------------- 1 overview ----------------
CW=860; W=3*CW+80; s=Image.new("RGB",(W,2225),"white"); d=ImageDraw.Draw(s)
head(d,"Gladiator ground-up body: three concepts","All three use the same raised rails (+10 mm), same power system, same mast and head, four floor sensors, and the mast twist lock (red). Magenta marks the encoders. The full track skirts can go on any of the three; they are drawn on A.",W)
T={"A":("A  Broadside","Spine + two wide equipment sponsons",[("+","Every board lives in a sponson. The battery lid has no wires on it."),("+","Full track skirts, with the encoder inside. Flat clear top for add-ons."),("+","Any one piece can be reprinted alone."),("-","Widest: 197 mm, against 179 in the current design.")]),
   "B":("B  One-piece tub","Rails, sponsons and noses in one print",[("+","Stiffest, fewest parts and screws. One lid over everything."),("-","One very long print, 193 x 190 mm. Break one corner and it all gets reprinted."),("-","Lid must come off whole to reach the battery.")]),
   "C":("C  Casemate","Low fender bins + tilting electronics box",[("+","Box tilts back on a hinge to reach the cells; wires stay connected."),("+","Most open deck on the sides. Drivers stay in open air."),("-","Tallest and most top-heavy. Less sponson space.")])}
for i,c in enumerate("ABC"):
    x=40+i*CW; t,sub,bl=T[c]
    d.rounded_rectangle([x+6,180,x+CW-14,2195],18,outline=(205,208,214) if c!="A" else GRN,width=3 if c!="A" else 6)
    d.text((x+32,198),t,font=f(40,1),fill=INK); d.text((x+32,250),sub,font=f(26),fill=SUB)
    if c=="A": d.rounded_rectangle([x+CW-250,202,x+CW-34,246],10,fill=GRN); d.text((x+CW-234,206),"My pick",font=f(27,1),fill="white")
    s.paste(pic(c+"_front",CW-60,620),(x+26,295)); s.paste(pic(c+"_rear",CW-60,560),(x+26,925))
    s.paste(pic(c+"_open",CW-60,500),(x+26,1495))
    y=2005
    for sg,tx in bl: d.text((x+30,y-4),sg,font=f(32,1),fill=GRN if sg=="+" else RED); y=wrap(d,x+62,y,CW-115,tx,f(25),INK,31)+9
for y,tx in ((300,"Front"),(930,"Rear"),(1500,"Open")): d.text((60,y),tx,font=f(24,1),fill=SUB)
s.save("1_Three_Body_Concepts.png")

# ---------------- 2 concept A ----------------
W=2400; s=Image.new("RGB",(W,1870),"white"); d=ImageDraw.Draw(s)
head(d,"Concept A, Broadside: what goes where","Electronics move off the top and into the sponsons. Lift one lid for the battery, one lid per side for the boards.",W)
s.paste(pic("A_open",1290,1000,labels=[("s3","ESP32-S3",-150,40),("drvL","Left motor driver",-170,-150),("pdb","Power board",210,10),("drvR","Right motor driver\n(right by its motor)",120,190),("spk","Speaker",170,-60),("hub","C6 + IMU board",-190,150),("cells","Battery, 4 cells",-60,-330),("lock","Mast twist lock",60,-110)]),(30,165))
s.paste(pic("A_rear",1050,760,labels=[("lidC","Battery lid, one thumb\nscrew, no wires",-130,-200),("finsR","Driver fins in open air",40,-150),("hatL","Encoder hatch",-60,190),("tofBL","Floor sensor",190,110),("skL","Full track skirt",60,200)]),(1330,170))
s.paste(pic("A_section",1290,620,crop=(0,0,1,1)),(30,1200)); 
d.text((60,1172),"Cut through the battery, seen from behind",font=f(28,1),fill=INK)
tx=[("Why the rails go up 10 mm","In the current experimental design the rail arch is only about 2 mm above the cells. With sponsons closing the sides, the two outer cells are trapped. Raised, with a taller arch, an outer cell lifts 21 mm, slides in past the rail and comes straight out (pale yellow)."),
    ("Space","About 720 cm3 inside the sponsons, against about 500 in the current design, and the boards no longer sit on top. All boards drawn fit with the lids on."),
    ("Strength","Each sponson hooks over the rail top and takes three M3 screws from above into heat-sets in the rail. No sideways screws to chase."),
    ("Still to measure","Wheel centre to wheel centre, deck to floor, and how far the hub face sits out from the deck edge. The wheel sizes here come from your caliper photo.")]
y=960
for a,b in tx: d.text((1370,y),a,font=f(30,1),fill=INK); y=wrap(d,1370,y+42,960,b,f(26),INK,35)+22
s.save("2_Concept_A_Layout.png")

# ---------------- 3 skirts ----------------
W=2400; s=Image.new("RGB",(W,1990),"white"); d=ImageDraw.Draw(s)
head(d,"Full track skirts with the encoder inside","One flat print per side, the same part left and right. Magenta is only to show where the encoder is; it prints in the body colour.",W)
s.paste(pic("A_sidelow",1400,900,crop=(0,0,1,1),labels=[((.35,.66),"Encoder hatch\n(drive wheel)",-120,190),((.775,.60),"Matching hatch\n(idler axle access)",60,230),((.567,.49),"3 x M3 per side",-40,-190)]),(20,170))
s.paste(pic("A_side",900,900,crop=(.2,0,.85,1)),(1470,170))
s.paste(pic("A_encoder",1300,830,crop=(0,.0,1,1),labels=[((.34,.60),"Magnet plug in\nthe hub hole",-190,-190),((.54,.69),"AS5600 sensor",-170,120),((.62,.71),"Hatch holds the sensor",60,170),((.70,.42),"Skirt",130,-110)]),(20,1120))
d.text((60,1092),"Pulled apart",font=f(28,1),fill=INK)
tx=[("How it works","The skirt sits flush in a step in the sponson wall and three M3 screws hold it. The sensor rides in the round hatch: take out three small screws and the sensor, magnet and hub screw are all in reach with the skirt still on."),
    ("Lining up the sensor","The hatch can shift about 0.6 mm before you tighten it, to centre the chip on the magnet. More can be added once the hub position is measured. Gap to the magnet is drawn at 1 mm."),
    ("Clearances drawn","Skirt to track 4.6 mm, to the drive wheel 2.6 mm at the closest rib. Bottom edge 12 mm off the floor (floor height is estimated). The corners are cut back so the track meets a step or rug first."),
    ("Width","No wider than concept A already was: 197 mm, plus screw heads.")]
y=1110
for a,b in tx: d.text((1380,y),a,font=f(30,1),fill=INK); y=wrap(d,1380,y+42,960,b,f(26),INK,35)+20
s.save("3_Track_Skirts_and_Encoder.png")

# ---------------- 4 mast + head ----------------
W=2500; s=Image.new("RGB",(W,1950),"white"); d=ImageDraw.Draw(s)
head(d,"Mast and head fixes","Drawn on the real current parts. They work with any of the three bodies. Servos, bearings, pulleys, carriage and cross-bolt stay as they are.",W)
def card(x,y,w,h,t,b):
    d.rounded_rectangle([x,y,x+w,y+h],18,outline=(205,208,214),width=3); d.text((x+26,y+16),t,font=f(34,1),fill=INK); wrap(d,x+26,y+64,w-52,b,f(24),SUB,31)
def cap(x,y,t,c): d.text((x,y),t,font=f(26,1),fill=c)
card(40,180,1200,860,"1  Pedestal screwdriver holes: 7 mm to 10 mm","The holes now run straight to the screw heads, through the yoke base as well. 10 mm is the biggest that still clears the belt. The head still has to be off. Yellow is a 9.6 mm screwdriver.")
cap(80,330,"Today",RED); cap(470,330,"New",GRN); cap(860,330,"New, cut through a screw",GRN)
s.paste(pic("H_ped_old",370,640,crop=(.18,.1,.82,1)),(60,375)); s.paste(pic("H_ped_new",370,640,crop=(.18,.1,.82,1)),(450,375)); s.paste(pic("H_tool_new",390,640,crop=(.12,0,.85,1)),(840,375))
card(1260,180,1200,860,"2  Pan servo wires: straight down","Today the lead wraps round to a window on the far side of the mast and turns down hard. New window faces the servo and slopes down into the bore, with a gutter on the neck to hold the lead.")
cap(1300,330,"Today",RED); cap(1690,330,"New, cut open",GRN); cap(2080,330,"New, from outside",GRN)
s.paste(pic("H_wire_old",370,640,crop=(.22,0,.95,1)),(1280,375)); s.paste(pic("H_wire_new",370,640,crop=(.25,0,.9,1)),(1670,375)); s.paste(pic("H_wire_new2",370,640,crop=(.25,0,.9,1)),(2060,375))
card(40,1060,1200,860,"3  Mast twist lock","The low cross-bolt stays. New collar on the deck: one M3 from the front pushes a V-shaped shoe into a groove in the mast. The V centres itself, so there is no play left. The groove is the only change at this end of the mast.")
cap(80,1245,"Pulled apart",INK); cap(700,1245,"Seen from above, cut through",INK)
s.paste(pic("H_lock_exp",590,615,crop=(0,0,.66,1)),(60,1285)); s.paste(pic("H_lock_sec",540,615,labels=[((.534,.447),"V shoe",170,-60),((.534,.315),"Captured nut",190,-30),((.427,.645),"Mast",-120,200)]),(680,1285))
card(1260,1060,1200,860,"4  Tilt yoke: a real axle","Today an M3 screw is the pivot and its nut is trapped between the yoke and the head. New: an 8 mm axle slides in from outside and two M2 screws hold it, into heat-sets in the yoke. No nut. Pull it out and the head lifts off.")
cap(1300,1245,"Today",RED); cap(1690,1245,"New, cut through",GRN); cap(2080,1245,"New, pulled apart",GRN)
s.paste(pic("H_tilt_old",370,615,labels=[((.612,.457),"Trapped nut",-60,-210)]),(1280,1285)); s.paste(pic("H_tilt_new",370,615,labels=[((.655,.47),"8 mm axle",-70,-210)]),(1670,1285)); s.paste(pic("H_tilt_exp",390,615),(2060,1285))
s.save("4_Mast_and_Head_Fixes.png")
print("sheets ok")
