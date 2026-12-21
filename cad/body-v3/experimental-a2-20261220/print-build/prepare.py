from parts import *
import sys
# Bed entry relief, localized to the first half millimetre. A narrower lead
# is retained around the acoustic perforations and near thin slots and webs.
def capsule(x,y0,y1,r,h,delta=0):
    if delta==0:
        return fuse([cyl(r,h+2,(x,y,-1)) for y in (y0,y1)]+[box(x-r,y0,-1,x+r,y1,h+1)])
    return fuse([cone(r+delta,r,delta,(x,y,0)) for y in (y0,y1)] + [prism_y([(x-r-delta,0),(x+r+delta,0),(x+r,delta),(x-r,delta)],y0,y1)])
def prepare(n,wn=False):
    s=pose(n)
    if n=='H_Neck':
        v=s.Volume;s=s.cut(box(-2,-2,-2,90,110,.5)).removeSplitter();s.translate(V(0,0,-.5))
        assert abs(v-s.Volume-20.4)<.01
    if n=='Battery_Lid' and wn:
        # Inverted part spans Y -101.2 .. -.2 before translation. Stud Y 96.7.
        s=pose(n).cut(capsule(37.3,92.0,96.7,1.85,3)).removeSplitter()
        return s.cut(capsule(37.3,92.0,96.7,1.85,3,.4)).removeSplitter(),1
    if n=="Encoder_Shim":return s,0
    relief=[]
    for e in s.Edges:
        if e.BoundBox.ZMax>1e-5 or e.Curve.TypeId!='Part::GeomCircle':continue
        c=e.Curve;x,y,_=c.Center;r=c.Radius
        if not e.isClosed() and not (n=='H_Tilt_Yoke' and round(r,1) in (1.8,5.0)):continue
        if ((n=='H_Mast_Tube' and r>8) or (n=='H_Pedestal' and r>18) or n in ('Tool_Pin','Tool_Push')):continue
        # Avoid chamfer on outer boundary of a concentric boss.
        if not s.isInside(V(x+r+.07,y,.08),1e-5,True) and not s.isInside(V(x-r-.07,y,.08),1e-5,True):continue
        z={'Speaker_Box':.25,'Foot_Check':.35,'Encoder_Mount_L':.30,'Spine':.35,'Driver_Bar_Front_L':.35,'Rear_Panel':.35,'Front_Panel':.35,'Switch_Keeper':.35}.get(n,.5)
        relief.append(cone(r+z,r,z,(x,y,0)))
    if n in ('Spine','Foot_Check'):
        for x,y,t in [(10.6,8.7,1.2),(11.9,127,1.8),(69.4,9.4,1.2),(68.1,127,1.4)]:
            if n=='Spine':y=140-y
            xx=x-2
            tool=capsule(0,-t,t,3.8 if n=='Spine' else 1.8,1,.35)
            tool.rotate(V(),V(0,0,1),90);tool.translate(V(xx,y,0));relief.append(tool)
    if relief:s=cut(s,relief).removeSplitter()
    return s,len(relief)
def validate(m,ns=1):
    b=m.BoundBox
    assert abs(b.ZMin)<.001 and b.ZMax<=250 and min(b.XMin,b.YMin)>-.001 and max(b.XMax,b.YMax)<=220,b
    assert m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==ns,(m.isSolid(),m.hasNonManifolds(),m.hasSelfIntersections(),m.countComponents(),ns)
def run():
    Path('single').mkdir(exist_ok=True)
    data={}
    for n in list(poses)+['Wing_Lid']:
        nn='Battery_Lid' if n=='Wing_Lid' else n
        try:
            s,h=prepare(nn,n=='Wing_Lid');assert len(s.Solids)==1 and s.isValid()
            m=mesh(s);dest='single/'+n+'.stl';m.write(dest);m=Mesh.Mesh(dest);b=m.BoundBox
            validate(m)
            assert abs(m.Volume/s.Volume-1)<.003, m.Volume/s.Volume
            bed,hg=stats(m)
            assert bed>25
            d=dict(size=[round(float(t),3) for t in (b.XLength,b.YLength,b.ZLength)],cm3=round(s.Volume/1000,4),difference_mm3=round(get(nn).Volume-s.Volume,4),error_pct=round((m.Volume/s.Volume-1)*100,4),openings=h,bed=round(float(bed),1),overhang=round(float(hg),1))
            assert d['difference_mm3']>=-.001
            data[n]=d
            print(n,h,d['difference_mm3'],d['bed'],flush=True)
        except Exception as e: print('FAIL',n,repr(e),flush=True)
    assert len(data)==len(poses)+1
    json.dump(data,open('diagnostics/mesh.json','w'),indent=2)
if __name__=='__main__': run()
