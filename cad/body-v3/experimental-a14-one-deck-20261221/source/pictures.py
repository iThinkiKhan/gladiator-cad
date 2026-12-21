import FreeCAD as A, FreeCADGui as G, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"
def go():
    d=A.openDocument(R+"Gladiator_A14_One_Deck.FCStd"); G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView()
    F=[o for o in d.Objects if o.TypeId=="Part::Feature"]; ing=lambda o,*n: any(g.Name in n for g in o.InList)
    for o in F:
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Plug_Room","C6_Plug","USB_Plug")): o.ViewObject.Visibility=False
    for n in ("Brackets",): d.getObject(n).ViewObject.Visibility=False
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    for o in F:
        if ing(o,"G06_Mast","G07_Head") or o.Name in("Mast_Tube","Neck"): o.ViewObject.Visibility=True
    for g in ("G06_Mast","G07_Head"): d.getObject(g).ViewObject.Visibility=True
    shot("full_robot",(-.7,-1,-.4),(39.5,70,115),390)
    mast=[o for o in F if ing(o,"G06_Mast","G07_Head") or o.Name in("Mast_Tube","Neck")]
    for o in mast: o.ViewObject.Visibility=False
    C=(39.5,70,30)
    shot("front",(.7,-1,-.7),C,260); shot("rear",(-.7,1,-.7),C,260)
    drv=[o for o in F if o.Name.startswith(("Cradle_","Driver_","Heatsink_","S_Driver_b"))]; ant=[d.Antenna]
    for o in drv+ant: o.ViewObject.Visibility=False
    shot("deck",(.001,.35,-1),(39.5,70,60),245)
    for o in ant: o.ViewObject.Visibility=True
    hid=[o for o in F if o.Name=="Port_Plate_Rear_L" or o.Name.startswith("S_Module_Rear_L")]
    for o in hid: o.ViewObject.Visibility=False
    d.USB_Plug_Room.ViewObject.Visibility=True; d.Antenna.ViewObject.Visibility=False
    shot("usb_ports_cover_off",(.3,1,-.35),(-28,-20,47),75)
    d.USB_Plug_Room.ViewObject.Visibility=False
    for o in hid: o.ViewObject.Visibility=True
    for o in drv: o.ViewObject.Visibility=True
    # lids apart
    mv={"Battery_Lid":55,"Main_Lid_L":30,"Main_Lid_R":30,"Front_Deck_Plate":30}
    for o in F:
        for k,z in mv.items():
            if o.Name==k or (k=="Battery_Lid" and o.Name.startswith("Battery_Lid_Acc")) or (k.startswith("Main") and o.Name.startswith("Sponson_%s_Mount"%k[-1])): o.Placement=A.Placement(V(0,0,z),A.Rotation()).multiply(o.Placement)
        if o.Name in("Wing_nut_M3","Washer_M3") or o.Name.startswith(("S_Main_lid","S_Deck_plate")): o.ViewObject.Visibility=False
    shot("lids_lift_separately",(-.7,1,-.6),(39.5,70,50),270)
try: go()
except Exception: open(os.environ["OUT"]+"/pic.txt","w").write(traceback.format_exc())
os._exit(0)
