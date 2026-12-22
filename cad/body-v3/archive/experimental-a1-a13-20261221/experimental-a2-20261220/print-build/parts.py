from lib import *
import Mesh,MeshPart,collections, pathlib, numpy as np
from pathlib import Path
base=Path('cad')
def get(n):
    s=Part.Shape();s.importBrep(str(base/(n+'.brep')));return s
poses={
'Spine':'flip','Sponson_L':'up','Skirt_L':'x-','Bay_Lid_L':'flip','Grille_L':'flip','Battery_Lid':'flip','Lid_Knob':'up',
'Driver_Bar_Front_L':'up','Encoder_Mount_L':'x+','Magnet_Plug_L':'x+','Pod_Front_L':'pod','Power_Tray':'up',
'Front_Panel':'y+','Rear_Panel':'y-','Speaker_Box':'y+','Speaker_Strap':'up','Switch_Keeper':'y-','Hub_Foot':'up','Hub_Top':'flip',
'Mast_Lock':'up','Lock_Shoe':'up','Tool_Plate':'x+','Tool_Pin':'x-','Tool_Push':'x-','Encoder_Shim':'x+','Foot_Check':'up',
'H_Mast_Tube':'up','H_Neck':'up','H_Pedestal':'up','H_Tilt_Yoke':'up','H_Tilt_Receiver':'y-','H_Tilt_Axle':'x+'}
def pose(n,kind=None):
    s=get(n)
    how=kind or poses[n]
    if how=='pod':s=place(s,PF.inverse())
    elif how!='up':
        axis,deg={'flip':((1,0,0),180),'x-':((0,1,0),-90),'x+':((0,1,0),90),'y+':((1,0,0),-90),'y-':((1,0,0),90)}[how]
        s.rotate(V(),V(*axis),deg)
    b=s.BoundBox;s.translate(V(-b.XMin,-b.YMin,-b.ZMin))
    return s
def mesh(s):
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.018,AngularDeflection=.16,Relative=False)
    b=m.BoundBox;m.translate(-b.XMin,-b.YMin,-b.ZMin)
    return m
def stats(m):
    p,f=m.Topology
    a,b,c=np.array([tuple(t) for t in p])[np.array(f)].transpose(1,0,2)
    norm=np.cross(b-a,c-a);area=np.linalg.norm(norm,axis=1)*.5;z=(a[:,2]+b[:,2]+c[:,2])/3
    down=norm[:,2]<-1.43*area
    return [round(area[down&(z<.01)].sum(),2),round(area[down&(z>.29)].sum(),2)]
if __name__=='__main__':
    for n in poses:
        s=pose(n);m=mesh(s);b=m.BoundBox
        print(n,' '.join('%g'%round(t,2) for t in (b.XLength,b.YLength,b.ZLength)),'bed/hang',stats(m),'solid',m.isSolid(),'nm',m.hasNonManifolds(),'self',m.hasSelfIntersections(),flush=True)
        if n in ('H_Neck','H_Tilt_Receiver','H_Mast_Tube','H_Tilt_Yoke','H_Pedestal','Speaker_Strap','Spine','Driver_Bar_Front_L','Encoder_Mount_L'):
            for j in ('up','flip','x-','x+','y-','y+'):
                if j!=poses[n]: print(' ',j,stats(mesh(pose(n,j))),end=' ')
            print()

