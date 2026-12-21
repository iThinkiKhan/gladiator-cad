# Labelled sheets for concept A revision 2. python sheets2.py
import json,os
from PIL import Image,ImageDraw,ImageFont
F=("C:/Windows/Fonts/segoeui.ttf","C:/Windows/Fonts/segoeuib.ttf") if os.name=="nt" else ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
f=lambda s,b=0: ImageFont.truetype(F[b],s)
JJ=json.load(open("ConceptA2.json")); J={"A":JJ["shots"]}; B=JJ["balance"]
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


# ---------------- 1 the body ----------------
W=2400; s=Image.new("RGB",(W,1880),"white"); d=ImageDraw.Draw(s)
head(d,"Concept A, revision 2","Rebuilt on your three measurements, with the fixes from the tank and RC research.",W)
s.paste(pic("A2_front",1150,900),(30,160))
s.paste(pic("A2_rear",1180,900,labels=[("cowlR",  "Driver grille",60,-120),("ventL","x",0,0)] if 0 else [("cowlL","Driver grille",-150,-110),("skL","Plain full skirt",-60,260),("tofBL","Floor sensor",190,120)]),(1190,160))
s.paste(pic("A2_side",760,760),(30,1080)); s.paste(pic("A2_open",760,760,labels=[("s3","ESP32-S3",-150,-60),("pdb","Power board",150,40),("drvL","Left driver",-190,-90),("drvR","Right driver",60,170)]),(790,1080))
y=1100; tx=[("Your measurements, now in the model","Wheel center to wheel center 106 mm. Deck to floor 45 mm. Deck edge to hub face 53 mm, used for both sides."),
 ("What they changed","The hubs sit 3 mm further out than I had, so the body is 203 mm wide (197 before, 179 in the current design)."),
 ("Clearance to the floor","Skirt 15 mm, power box 14 mm, motors 12 mm."),
 ("Balance, estimated","About %.1f kg. Center of gravity %.0f mm above the floor, %.0f mm behind the front wheels. It would tip forward at about %.1f g of braking. Weights are typical values, not weighed."%(B["total_g"]/1000,B["cg_above_floor"],B["front_margin"],B["brake_g"])),
 ("Unchanged","Power system, battery, raised rails, mast and head fixes.")]
for a,b in tx: d.text((1600,y),a,font=f(30,1),fill=INK); y=wrap(d,1600,y+42,750,b,f(26),INK,35)+20
s.save("1_Concept_A_Rev2.png")

# ---------------- 2 lessons ----------------
R=[("Dirt packs behind the skirt and throws the track","Early M1 Abrams: skirts covered half the sprocket, mud built up, crews cut them away.","Bottom 15 mm and both ends stay open. No ledge along the inside to hold dirt. 8 mm of room above the track.","Drawn"),
("The sprocket grinds on the skirt in tight turns","RC Leopard 2 owners, worst on grass. One advises about 2 mm of gap.","5 mm to the drive wheel, 7 mm to the track.","Drawn"),
("The encoder goes out of line","AS5600 datasheet: centerd within 0.25 mm, gap 0.5 to 3 mm.","The encoder no longer rides on the skirt. It has its own mount on the sponson and a centering tool.","Drawn"),
("The track comes off when spinning in place","Small Rover 5 robots: wheels too close together to hold tension. Too tight is also bad, as your right idler showed.","Skirt comes off with two screws, so both idlers are in plain view to check.","Drawn"),
("Short tracks wander","On military vehicles, track length over width is 1.0 to 1.8. Below 1.0 needs constant steering correction.","Ours is about 0.8. The body cannot fix that. Heading hold plus encoders is a must, not an extra.","Firmware"),
("Motor drivers cook in a box","BTS7960 at 6.6 A, 24 V, 20 kHz: 124 C in two minutes. Ours runs at 18 kHz, at a lower voltage.","Air comes in low at the side and out past the fins. Needs a heat test with the lid on.","Drawn, test"),
("The driver heatsink can short","Only its paint separates it from the motor outputs.","A printed grille covers the fins, so nothing metal can touch them.","Drawn"),
("It noses over on a hard stop","Short tracks with a tall mast near the front.","Tips at about 0.56 g by estimate. Limit braking to about half that.","Firmware"),
("Knocks split printed parts","An RC fender builder's parts cracked along the layer lines.","Three keys lock each sponson to the rail. The skirt prints flat and is the cheap part to lose.","Drawn"),
("Floor sensors misread","VL53L1X datasheet: 40 mm minimum, error about 20 mm.","They sit 78 mm up, behind open holes. Good for stairs, not for steps under about 40 mm.","Drawn"),
("Hair and carpet wind round the axle","iRobot patented a guard for it on small indoor robots.","Not solved yet. I need the gap behind the drive wheel to fit a guard.","Open")]
W=2400; s=Image.new("RGB",(W,2000),"white"); d=ImageDraw.Draw(s)
head(d,"What goes wrong on real tanks and RC builds, and what A does about it","Sources are in the notes. Some are forum posts from owners, so treat them as warnings, not measurements.",W)
X=(50,1180,2130); y=165
for x,t in zip(X,("Problem, and who hit it","What concept A does","Status")): d.text((x,y),t,font=f(26,1),fill=SUB)
y=210; C={"Drawn":GRN,"Firmware":(30,90,170),"Drawn, test":(170,110,0),"Open":RED}
for a,b,c,st in R:
    d.line([(50,y),(W-50,y)],fill=(215,218,224),width=2)
    d.text((X[0],y+12),a,font=f(29,1),fill=INK); y1=wrap(d,X[0],y+54,1060,b,f(25),SUB,33); y2=wrap(d,X[1],y+16,890,c,f(27),INK,36)
    tw=d.textlength(st,font=f(25,1)); d.rounded_rectangle([X[2],y+16,X[2]+tw+30,y+58],10,fill=C[st]); d.text((X[2]+15,y+19),st,font=f(25,1),fill="white")
    y=max(y1,y2,y+60)+16
s=s.crop((0,0,W,y+25)); s.save("2_Lessons_Applied.png")

# ---------------- 3 skirt + encoder ----------------
W=2400; s=Image.new("RGB",(W,2010),"white"); d=ImageDraw.Draw(s)
head(d,"Skirt and encoder, redone","The skirt is now one plain flat print. The encoder stays on the robot when the skirt comes off. Same parts left and right.",W)
def cap(x,y,t): d.text((x,y),t,font=f(29,1),fill=INK)
cap(50,165,"1  Two screws, tilt the bottom out, pull down"); cap(1250,165,"2  Encoder parts")
s.paste(pic("A2_skirtoff",1150,800,crop=(0,0,1,1),labels=[((.345,.45),"Encoder mount,\nstays put",-190,-170),((.76,.68),"2 x M3",60,-110),((.583,.83),"Skirt",-230,40),((.654,.517),"Idler in full view",190,-110)]),(30,210))
s.paste(pic("A2_encexp",1120,800,crop=(0,0,1,1),labels=[((.6,.36),"2 x M3, about 1 mm\nof adjustment",190,-130),((.371,.719),"Sensor slides in\nsideways, no screws",-190,-190),((.459,.632),"Magnet plug in\nthe hub hole",-20,230),((.59,.50),"Mount",210,40)]),(1250,210))
cap(50,1040,"3  Centering tool, used once"); cap(850,1040,"4  Cut through the wheel center")
s.paste(pic("A2_tool",760,820,crop=(.05,0,.86,1),labels=[((.565,.707),"Pin fits the\nhub hole",60,-170),((.27,.64),"Plate fits the\nsensor slot",-60,180)]),(30,1085))
s.paste(pic("A2_encsec",760,820,crop=(.25,0,.86,1),labels=[((.352,.2),"Skirt",-80,-20),((.383,.36),"Mount",-120,40),((.389,.66),"Sensor",-110,0),((.43,.69),"Magnet",210,-160)]),(830,1085))
y=1050; tx=[("How to set it up once","Loosen the two mount screws, slide in the yellow plate, push the pin into the hub, tighten. Pull the tool out and slide the sensor in."),("Buy a 6 mm magnet","The datasheet limit is for a 6 mm disc magnetized across its width. The 4 x 2 mm one you have should need a smaller gap and better centering."),
 ("Sponson joint","Each sponson drops onto three keys in the rail, then three M3 screws from above. The keys are there to take side knocks instead of the screws.")]
for a,b in tx: d.text((1640,y),a,font=f(30,1),fill=INK); y=wrap(d,1640,y+42,720,b,f(26),INK,35)+20
s.paste(pic("A2_key",720,470,crop=(0,0,1,1),labels=[((.55,.69),"Key slots",-40,150)]),(1640,1530))
s.save("3_Skirt_and_Encoder_Rev2.png")
print("sheets2 ok")
