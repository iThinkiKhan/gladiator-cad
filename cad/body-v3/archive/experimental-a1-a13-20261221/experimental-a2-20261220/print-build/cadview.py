import os,sys,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../source'))
from prepare import *
import FreeCADGui as Gui
out=os.path.abspath('Gladiator_A2_Print_20261220/Reference')
os.makedirs(out,exist_ok=True)
log=open('diagnostics/assembly.txt','w')
try:
    d=A.openDocument(os.path.abspath('../Gladiator_A2.FCStd'))
    w=Gui.getMainWindow();w.resize(1750,1200)
    label='Gladiator A2 | M3 battery lid'
    d.Label=label
    lid=prepare('Battery_Lid',True)[0]
    lid.translate(V(2.2,-101.2,-67.5));lid.rotate(V(),V(1,0,0),180)
    d.Battery_Lid.Shape=lid
    d.Battery_Lid.Label='Battery lid | slide slot for M3 stud'
    d.Battery_Lid.Note='Plate 07. Remove wing nut and washer, draw back 4 mm while lifting 2.4 mm, then lift away.'
    neck=d.Neck.Shape
    b=neck.BoundBox
    neck=neck.cut(box(-100,-100,b.ZMin-2,150,210,b.ZMin+.5)).removeSplitter()
    assert abs(neck.Volume-d.Neck.Shape.Volume+20.4)<.01
    d.Neck.Shape=neck
    d.Neck.Label='Neck | guide ends flush with collar'
    for o in list(d.Objects):
        if o.Name.startswith(('Lid_Knob','S_Battery_lid_')):d.removeObject(o.Name)
    def part(n,tag,s,c):
        o=d.addObject('Part::Feature',n);o.Label=tag;o.Shape=s;d.G02_Lids.addObject(o)
        o.ViewObject.ShapeColor=c;o.ViewObject.LineWidth=1.;o.ViewObject.DisplayMode='Flat Lines'
    x,y=39.5,4.5
    stud=cyl(1.5,14,(x,y,59.5))
    washer=cyl(4,.5,(x,y,67.5)).cut(cyl(1.65,2,(x,y,67)))
    fins=[prism_y([(x+sign*u,z) for u,z in [(2,68.8),(5,69.5),(10.5,72.8),(11,76.5),(10,78),(7.5,78),(4,73.8),(2,72.5)]],y-1.25,y+1.25) for sign in (-1,1)]
    nut=fuse([cyl(3.2,5,(x,y,68))]+fins).cut(cyl(1.5,12,(x,y,67)))
    assert nut.isValid() and len(nut.Solids)==1 and nut.common(stud).Volume<.001
    part('Stud_M3','M3 x 14 headless stud | 5 mm in insert',stud,(.48,.49,.52))
    part('Washer_M3','M3 washer | 8 OD x 0.5',washer,(.60,.63,.66))
    part('Wing_nut_M3','M3 wing nut | illustrative 22 x 10 envelope',nut,(.94,.49,.14))
    d.READ_ME.Text="""A2   /   M3 wing nut print reference
Plate 07 replaces the A2 knob. The orange wing nut is purchased hardware.
The outline is illustrative. Actual size and thread depth require a dry fit.
Plate 13 has flush guide ends. Minor print entrance chamfers are in the STLs.
Use the numbered STL layouts and the accompanying START_HERE guide.
Remove the wing nut and washer. Leave the stud installed. Draw the battery lid
4 mm rearward while lifting 2.4 mm, then lift off. Reverse to close.
The cable routes are still provisional. A2 service and assembly notes follow.

"""+d.READ_ME.Text.replace('Remove thumb screw and knob.', 'Remove M3 wing nut and washer.')
    d.recompute()
    v=Gui.getDocument(d.Name).activeView()
    def view(vec,center,height):
        dd=V(*vec).normalize();r=dd.cross(V(0,0,1)).normalize()
        v.setCameraType('Orthographic');v.setCameraOrientation(A.Rotation(r,r.cross(dd).normalize(),dd*-1,'ZXY'))
        v.fitAll();Gui.updateGui()
        c=v.getCameraNode();c.position.setValue(*tuple(V(*center)-dd*900));c.focalDistance.setValue(900);c.height.setValue(height)
        v.redraw();Gui.updateGui()
    view((-.8,1.3,-1.15),(39.5,70,110),375)
    v.fitAll();Gui.updateGui()
    f=out+'/Gladiator_A2_M3.FCStd'
    d.saveAs(f)
    view((.64,1.32,-.96),(39.5,11,60),80)
    v.saveImage(out+'/Battery.png',*v.getSize(),'White')
    A.closeDocument(d.Name)
    d=A.openDocument(f)
    d.recompute()
    assert all(o.isValid() and (o.TypeId!='Part::Feature' or o.Shape.isValid()) for o in d.Objects)
    assert d.Wing_nut_M3 and not d.getObject('Lid_Knob')
    print(len(d.Objects),'objects. Reopened OK',file=log)
except Exception:print(traceback.format_exc(),file=log)
log.close();os._exit(0)
