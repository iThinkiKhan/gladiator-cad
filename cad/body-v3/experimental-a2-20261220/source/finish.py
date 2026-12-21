import os,sys,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from service import *
import FreeCADGui as G
root=os.path.abspath(HERE+'..')+'/'
log=open(root+'checks/build.txt','w')
def say(*t): print(*t,file=log,flush=True)
def shot(n,vec,center,height):
    v=G.getDocument(d.Name).activeView()
    dd=V(*vec).normalize()
    right=dd.cross(V(0,0,1)).normalize()
    v.setCameraType('Orthographic')
    v.setCameraOrientation(A.Rotation(right,right.cross(dd).normalize(),dd*-1,'ZXY'))
    v.fitAll()
    G.updateGui()
    c=v.getCameraNode()
    c.position.setValue(*tuple(V(*center)-dd*900))
    c.focalDistance.setValue(900); c.height.setValue(height)
    v.redraw(); G.updateGui()
    w,h=v.getSize()
    v.saveImage(root+'pictures/'+n+'.png',w,h,'White')
    say(n,w,h)
def finish():
    global d
    G.getMainWindow().resize(1900,1450)
    d=A.openDocument(root+'A1.FCStd')
    G.updateGui()
    build(d)
    d.Label='Gladiator Experimental A2 | Broadside'
    d.Comment='20 December 2026 | A2 service revision from A1 4d93756c. Review model in mm.'
    txt=d.READ_ME
    txt.Text="""GLADIATOR     /     BROADSIDE A2     /     20 DEC 2026
Mast = front. Dimensions in mm. Geometry review only.

The four side covers use eight M3 x 6 low heads (5.6 dia x 2 modelled).
Only use the lid tabs when lifting. Keep the exposed fins clear.

ELECTRONICS      Left S3 / right power distribution
Remove the two screws at the free end of the olive lid. Slide it 6 away
from the fins (left rearwards, right forwards), then lift by the edge tab.
Remove the power board before its tray for full screwdriver clearance.

DRIVERS      Left front / right rear
Two screws out, then lift the graphite surround straight over the fins.
Undo the four outer M3 x 12 fasteners, leaving the inner PCB bolts in place.
Lift the driver with both bars. Allow slack and disconnect leads first.
Use one common clamp four times. Bench-fit the board nuts before lowering.
Install the frame first and slide the lid tongue under its center lip.

BATTERY AND SIDES
Remove thumb screw and knob. Draw lid 4 rearwards while lifting about 2.4,
then lift clear. Use a short key on the middle sponson screws.
Skirt comes down and out at 45 degrees after two screws.
See START_HERE.md for the build order, remaining checks and fit limits.

No load or temperature test. Cable paths and plug travel remain unverified.
A1 wiring sheets remain reference only. 4 x 2 magnets and R9 retained.
Group 2 contains covers with their screws. Groups 10 and 11 start hidden.
"""+'\nA1 MEASUREMENT CHECKS\n'+txt.Text.split('CHECK BEFORE PRINTING THE BIG PARTS')[-1]
    for o in d.Objects:
        if o.Name.startswith(('Grille_','Bay_Lid_','Sponson_','Driver_Bar_')):
            o.ViewObject.LineWidth=1.0
    d.recompute();G.updateGui()
    shot('Assembly',(1,-1.32,-.88),(39.5,70,110),385)
    v=G.getDocument(d.Name).activeView()
    v.fitAll(); G.updateGui()
    d.saveAs(root+'Gladiator_A2.FCStd')
    say('Saved',len(d.Objects))
    # Separate instructional view. Move only top service assemblies.
    for o in d.Objects:
        if o.TypeId!='Part::Feature':continue
        n=o.Name
        if n.startswith(('Bay_Lid','S_Bay_lid','Grille','S_Grille')):
            dy=(1 if n.endswith('_R') else -1)*6 if 'bay' in n.lower() else 0
            dz=47 if 'bay' in n.lower() else 77
            if n.startswith('S_'): dz+=14
        elif n.startswith(('Driver_','Heatsink','I_Grille','S_Driver_board','I_Driver_board')):dy,dz=0,35
        elif n.startswith('S_Driver_bar'):dy,dz=0,51
        else:continue
        p=o.Placement;p.Base+=V(0,dy,dz);o.Placement=p
    d.Label='Gladiator A2 | SERVICE VIEW'
    txt.Text='SERVICE VIEW ONLY. Covers and driver packs are offset for illustration. Use Gladiator_A2.FCStd for dimensions.\n\n'+txt.Text
    for g in (d.G06_Mast,d.G07_Head):
        for o in g.Group:o.Visibility=False
    d.recompute()
    shot('Service',(.93,-1.28,-.87),(39.5,70,55),355)
    d.saveAs(root+'Gladiator_A2_Service.FCStd')
    A.closeDocument(d.Name)
    d=A.openDocument(root+'Gladiator_A2.FCStd')
    for g in (d.G06_Mast,d.G07_Head):
        for o in g.Group:
            if o.Name not in ('Mast_Lock','Lock_Shoe') and not o.Name.startswith(('I_Mast_lock','S_Mast_lock')):o.Visibility=False
    for o in d.Objects:
        if o.Name.startswith(('S_Mast_cross','I_Mast_cross')):o.Visibility=False
    d.recompute()
    shot('Covers',(.66,-1,-1.85),(39.5,72,42),303)
    shot('Driver',(.75,-.95,-1.1),(-28,112,58),125)
    for o in d.G02_Lids.Group:o.Visibility=False
    d.recompute()
    shot('Inside',(.35,-.6,-1.65),(39.5,72,34),302)
    say('OK')
try: finish()
except Exception: say(traceback.format_exc())
os._exit(0)
