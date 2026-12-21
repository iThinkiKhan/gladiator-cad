from asm import *
import Mesh,MeshPart
out=os.path.abspath(HERE+'../models')+'/'
os.makedirs(OUT,exist_ok=True)
D=items()
P={i.name:i.shape for i in D}
for nm,file,flip in [('Foot_Check','00_Deck_gauge',0),('Driver_Bar_Front_L','01_Common_clamp_x4',0),('Grille_L','02_Fin_frame_x2',180),('Bay_Lid_L','03_Slide_lid_x2',180),('Sponson_L','04_Braced_tub_x2',0),('Battery_Lid','05_Center_lid',180)]:
    p=P[nm].copy()
    assert len(p.Solids)==1 and p.isValid()
    p.exportBrep(OUT+nm.removesuffix('_L')+'.brep')
    if nm=='Battery_Lid':continue
    if flip:p.rotate(V(),V(1,0,0),180)
    bb=p.BoundBox
    p.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
    m=MeshPart.meshFromShape(Shape=p,LinearDeflection=.025,AngularDeflection=.23,Relative=False)
    m.write(out+file+'.stl')
    m=Mesh.Mesh(out+file+'.stl')
    b=m.BoundBox
    print(nm,b,m.CountFacets,'solid',m.isSolid(),'shells',m.countComponents(),'nonManifold',m.hasNonManifolds(),'self-crossing',m.hasSelfIntersections(),'ml',round(p.Volume/1000,3),'mesh err %',round((m.Volume/p.Volume-1)*100,4),flush=True)
    assert m.isSolid() and m.countComponents()==1 and not m.hasNonManifolds() and not m.hasSelfIntersections()
    assert abs(m.Volume/p.Volume-1)<.005 and abs(b.ZMin)<.005 and max(b.XLength,b.YLength)<220 and b.ZLength<250
    assert min(b.XMin,b.YMin)>-.005
P['Cells'].exportBrep(OUT+'R_Cells.brep')
print('PASS')

