"""Exploded VIEW copy of A14, for looking only. Writes exploded/Gladiator_A14_Exploded.FCStd and pictures."""
import FreeCAD as A, FreeCADGui as G, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; X0,Y0=39.5,70.5
def host(n,c):
    s=-1 if c.x<X0 else 1; e=1 if c.y>Y0 else -1; k=n[2:] if n[:2] in("S_","I_") else n
    w=lambda *p: k.startswith(p)
    if n.startswith(("I_Bumper","I_S3_board")): return V(s*75,0,0)      # inserts stay in the sponson
    if w("Battery_Lid","Cassette_Insert","Washer_M3"): return V(0,0,150)
    if k=="Wing_nut_M3": return V(0,0,175)
    if w("Equipment_Tray","Power_Board","Power_board","Cassette_"): return V(0,0,95)
    if w("Main_Lid","Sponson_L_Mount","Sponson_R_Mount") or n.startswith("S_Main_lid"): return V(s*75,0,105)
    if w("Nose_Lid"): return V(s*75,25,85)
    if w("Cradle_","Driver_","Heatsink_") and not n.startswith("I_"): return V(s*75,45,130)
    if k=="Front_Deck_Plate" or n.startswith("S_Deck_plate"): return V(0,65,80)
    if w("Bumper_"): return V(s*(75+32),e*32,0)
    if w("Status_LED"): return V(s*75,e*14,14)
    if w("Status_Lens") or (w("Lens_") and n[0]=="S"): return V(s*75,e*32,32)
    if w("Port_Plate","Grille_Plate") or (w("Module_") and n[0]=="S"): return V(s*75,e*45,0)
    if w("Skirt_") and n[0]=="S": return V(s*135,0,0)
    if w("Encoder_Mount","AS5600") or n.startswith("S_Encoder_mount"): return V(s*105,0,-5)
    if w("Magnet"): return V(s*40,0,0)
    if w("Pod_","ToF_Front","ToF_Rear","Drop_sensor") or n.startswith("S_Sensor_pod"): return V(s*75,e*38,-38)
    if w("S3") : return V(s*75,0,50)
    if w("C6") and n!="I_C6_holder": return V(s*75,0,50)
    if w("Pi_") : return V(s*75,0,50)
    if w("Sponson_L","Sponson_R","Main_lid","Driver_bracket","Lens_","Module_","Skirt","Encoder_mount","Sensor_pod","C6_holder"): return V(s*75,0,0)
    if n.startswith("S_Sponson_to_spine"): return V(0,0,45)
    if k=="Front_Panel" or n.startswith("S_Front_panel"): return V(0,75,0)
    if w("Speaker"): return V(0,48,0)
    if w("Rear_Panel","Breadboard","IMU","Switch","Antenna","Plug_Room") or n.startswith(("S_Rear","I_Breadboard","I_Switch")): return V(0,-70,0)
    return V(0,0,0)
PULL={"S_Main_lid":14,"S_Driver_bracket":16,"S_Deck_plate":14,"S_Bumper":12,"S_Lens":12,"S_Module":12,"S_Skirt":14,"S_Front_panel":0,"S_Rear_panel":0}
def go():
    d=A.openDocument(R+"Gladiator_A14_One_Deck.FCStd"); G.getMainWindow().resize(1700,1250)
    F=[o for o in d.Objects if o.TypeId=="Part::Feature" and not o.Shape.isNull()]
    ing=lambda o,*g:any(x.Name in g for x in o.InList)
    for o in F:
        n=o.Name; c=o.Shape.BoundBox.Center
        if n.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Plug_Room","C6_Plug","USB_Plug","S3_Plugs")): o.ViewObject.Visibility=False; continue
        if ing(o,"G06_Mast","G07_Head") or n in("Mast_Tube","Neck"):
            o.ViewObject.Visibility=True; m=V(0,0,190) if not n.startswith("S_Mast") else V(0,0,0)
        else: m=host(n,c)
        for p,L in PULL.items():
            if n.startswith(p) and L:
                cy=sorted((f for f in o.Shape.Faces if f.Surface.TypeId=="Part::GeomCylinder"),key=lambda f:f.Surface.Radius); u=(cy[-1].CenterOfMass-cy[0].CenterOfMass).normalize(); m=m+u*L
        o.Placement=A.Placement(m,A.Rotation()).multiply(o.Placement)
    for g in d.Objects:
        if g.Name in("G06_Mast","G07_Head"): g.ViewObject.Visibility=True
    d.Label="Gladiator A14 | EXPLODED VIEW ONLY"; d.READ_ME.Text="EXPLODED VIEW, for looking only.\nParts are moved apart. Do not build or export from this file.\nThe real model is MASTER MODEL/Experimental.\n"
    d.recompute(); v=G.getDocument(d.Name).activeView()
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        if h:
            q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*1500)); q.focalDistance.setValue(1500); q.height.setValue(h); G.updateGui()
        v.saveImage(R+"pictures/"+name+".png",1700,1250,"White")
    shot("exploded_front",(.8,-1,-.55),0,0); shot("exploded_rear",(-.8,1,-.55),0,0)
    shot("exploded_left_rear_corner",(.75,1,-.5),(-60,-20,60),240)
    mast=[o for o in F if ing(o,"G06_Mast","G07_Head") or o.Name in("Mast_Tube","Neck")]
    for o in mast: o.ViewObject.Visibility=False
    shot("exploded_body",(-.8,1,-.65),0,0)
    for o in mast: o.ViewObject.Visibility=True
    e=V(-.8,1,-.55).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
    d.saveAs(R+"exploded/Gladiator_A14_Exploded.FCStd")
try: go(); m="ok"
except Exception: m=traceback.format_exc()
open(os.environ["OUT"]+"/ex.txt","w").write(m); os._exit(0)
