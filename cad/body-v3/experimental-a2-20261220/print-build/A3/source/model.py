import sys,os,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from checkA3 import *
import FreeCADGui as Gui
log=open(root+'checks/native','w')
def say(*a):print(*a,file=log,flush=True)
def shot(name,vec,center,h):
    v=Gui.getDocument(doc.Name).activeView()
    dd=V(*vec).normalize();r=dd.cross(V(0,0,1)).normalize()
    v.setCameraType('Orthographic');v.setCameraOrientation(A.Rotation(r,r.cross(dd).normalize(),dd*-1,'ZXY'))
    v.fitAll();Gui.updateGui()
    c=v.getCameraNode();c.position.setValue(*tuple(V(*center)-dd*900));c.focalDistance.setValue(900);c.height.setValue(h)
    v.redraw();Gui.updateGui();v.saveImage(root+'preview/'+name+'.png',*v.getSize(),'White')
def save(n):
    doc.Label='Gladiator A3 | '+str(n)+' printed parts'
    doc.Comment='2026-12-21. V2 mast reuse, M3 wing nut, integrated body study.'
    doc.READ_ME.Text="""GLADIATOR A3     /    V2 MAST AND HEAD RETAINED

The speaker grille is part of the removable front panel. The rear strap
still comes off independently with its two screws. The hub lifts out after
the center lid and upper keeper come off. Lower seats are part of the spine.
The right tray is replaced by integral M2 posts. Remove the board from above.
Tubs are handed. Use one of each. Left carries the S3.
The two covers on each side remain independent. Slide the olive lid 6 mm
away from the fins and lift. The open frame lifts straight up.
Use the original lower M3 cross-bolt. The V2 tube takes no V shoe.
Use the supplied STLs for bed reliefs and the guide for checks.
Board and cable envelopes are approximations. Physical checks remain.
""" + ('27 parts. Retains four replaceable sensor pods.' if n==27 else '23 parts. Trial only. Confirm sensor dimensions, nylon washer lands and connector clearance first.')
    doc.recompute()
    f=root+'Gladiator_A3_'+str(n)+'.FCStd'
    Gui.getDocument(doc.Name).activeView().fitAll()
    Gui.updateGui();doc.saveAs(f)
    say(n,len(doc.Objects),'SAVED')
def run():
    Gui.getMainWindow().resize(1760,1230)
    for o in list(doc.Objects):
        if o.Name.startswith(drop) and not o.Name.startswith(('Pod_','S_Sensor_pod','I_Sensor_pod')):doc.removeObject(o.Name)
    for n in replace:
        if n.startswith('Sponson'):continue
        o=doc.getObject(n);o.Shape=P[n]
        if n in ('Spine','Front_Panel'):
            o.Label={'Spine':'Spine with integral hub seats','Front_Panel':'Front panel with integral grille'}[n]
            o.Note='A3 | '+('rails down' if n=='Spine' else 'grille face down')
        else:o.Label='Reuse V2 | '+n.replace('_',' ')
    doc.Sponson_R.Shape=read('RightBase')
    doc.Sponson_R.Label='Right tub | integral power posts'
    doc.Sponson_L.Label='Left tub | S3'
    for o in [doc.Sponson_L,doc.Sponson_R]:o.Note='A3 | floor down, one per side'
    doc.G06_Mast.Label='6 Existing V2 mast and tilt'
    doc.Front_Panel.ViewObject.ShapeColor=(.37,.42,.29)
    doc.recompute();shot('Assembly',(1,-1.2,-.75),(39.5,70,110),395);save(27)
    hidden=[]
    for o in doc.Objects:
        if o.TypeId!='Part::Feature' or not o.Visibility:continue
        if o in doc.G06_Mast.Group+doc.G07_Head.Group or o.Name.startswith(('Mast_Tube','I_Mast_cross','S_Mast_cross')):
            hidden.append(o);o.Visibility=False
    shot('Front',(-.57,-1.3,-.67),(39.5,81,21),223)
    others=[]
    for o in doc.Objects:
        if o.TypeId!='Part::Feature' or not o.Visibility:continue
        if o in doc.G02_Lids.Group or o.Name.startswith(('Power_Board','S_Power_board','Hub','S_Hub','Antenna')):
            others.append(o);o.Visibility=False
    shot('Inside',(-.28, .57,-1.6),(39.5,70,30),252)
    shot('Mounts',(-.6,.97,-1.45),(100,99,39),132)
    for o in others+hidden:o.Visibility=True
    for o in list(doc.Objects):
        if o.Name.startswith(('Pod_','S_Sensor_pod','I_Sensor_pod')):doc.removeObject(o.Name)
    for side in ('L','R'):
        o=doc.getObject('Sponson_'+side);o.Shape=P[o.Name];o.Label+=' | sensor seats'
    for n,q in mounts():
        o=doc.addObject('Part::Feature',n);o.Shape=q;doc.G12_Screws.addObject(o)
        o.Label=n[2:].replace('_',' ')+' '+{'W':'nylon washer','I':'M2 insert','S':'M2 x 5'}[n[0]]
        o.ViewObject.ShapeColor={'W':(.96,.93,.79),'S':(.53,.54,.58),'I':(.82,.61,.16)}[n[0]]
    doc.recompute();shot('Trial',(1,-1.2,-.75),(39.5,70,110),395);save(23)
    shot('Sensors',(-.42,-1,.82),(107,150,28),87)
    A.closeDocument(doc.Name)
    for n in (27,23):
        q=A.openDocument(root+'Gladiator_A3_'+str(n)+'.FCStd');q.recompute()
        bad=[o.Name for o in q.Objects if not o.isValid() or (o.TypeId=='Part::Feature' and (not o.Shape.isValid() or not o.InList))]
        say(n,'reopened',len(q.Objects),'bad',bad)
        assert not bad
        A.closeDocument(q.Name)
    say('PASS')
try:run()
except Exception:say(traceback.format_exc())
log.close();os._exit(0)
