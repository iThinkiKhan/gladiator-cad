from service import *
import Mesh,MeshPart
out=os.path.abspath(HERE+'../models/fit')+'/'
os.makedirs(out,exist_ok=True)
def sample(s,n,y0,y1):
    section=s.common(box(CX-16,y0,60,CX+16,y1,72))
    assert section.isValid() and len(section.Solids)==1
    section.rotate(V(),V(1,0,0),180)
    bb=section.BoundBox; section.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
    m=MeshPart.meshFromShape(Shape=section,LinearDeflection=.025,AngularDeflection=.23,Relative=False)
    m.write(out+n+'.stl')
    m=Mesh.Mesh(out+n+'.stl')
    assert m.isSolid() and m.countComponents()==1 and not m.hasNonManifolds() and not m.hasSelfIntersections()
    assert abs(m.Volume/section.Volume-1)<.005
    print(n,m.BoundBox,'one solid',m.Volume/1000,'cm3')
sample(bay(),'A_Tongue',65,85)
sample(bezel(),'B_Lip',80,95.8)
print('PASS')
