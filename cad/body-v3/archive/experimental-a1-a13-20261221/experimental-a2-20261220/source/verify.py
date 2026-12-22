from lib import *
import hashlib
root=os.path.abspath(HERE+'..')+'/'
assert hashlib.sha256(open(root+'A1.FCStd','rb').read()).hexdigest()=='4d93756c8aeca1910f3e2e8fc5164ea0a8b8fbb6b7e22f5766afb91a4477110d'
orig=A.openDocument(root+'A1.FCStd')
for name in ('Gladiator_A2.FCStd','Gladiator_A2_Service.FCStd'):
    d=A.openDocument(root+name);d.recompute()
    sh=[o for o in d.Objects if o.TypeId=='Part::Feature']
    bad=[o.Name for o in sh if o.Shape.isNull() or not o.Shape.isValid() or not o.InList]
    err=[o.Name for o in d.Objects if not o.isValid()]
    print(name,len(d.Objects),'objects',len(sh),'parts, invalid/ungrouped',bad,'errors',err,flush=True)
    assert len(d.Objects)==360 and not bad and not err
    for o in d.Objects:
        if o.TypeId=='Spreadsheet::Sheet':
            q=orig.getObject(o.Name)
            assert set(q.getUsedCells())==set(o.getUsedCells()) and all(o.getContents(c)==q.getContents(c) for c in o.getUsedCells())
            print(o.Name,len(o.getUsedCells()),'cells unchanged')
    if '_Service' in name: continue
    changes=('Sponson_','Driver_Bar_','Grille_','Bay_Lid_','S_Grille_','I_Grille_','S_Bay_lid')
    delta=0
    for o in sh:
        s=o.Shape; t=orig.getObject(o.Name).Shape
        if o.Name.startswith(changes):
            assert len(s.Solids)==1
            if not o.Name.startswith(('S_','I_')): delta+=s.Volume-t.Volume
        else:
            assert abs(s.Volume-t.Volume)<.01 and (s.BoundBox.Center-t.BoundBox.Center).Length<.001,o.Name
    print('Printed volume change (cm3)',round(delta/1000,3))
    for suffix in ('L','R'):
        g=d.getObject('Grille_'+suffix).Shape
        sink=d.getObject('Heatsink_'+suffix).Shape
        b=sink.BoundBox
        air=box(b.XMin,b.YMin,HT,b.XMax,b.YMax,b.ZMax+40)
        assert g.common(air).Volume<1e-6 and g.distToShape(sink)[0]>1.499
        print(suffix,'fin projection clear, stand proud',round(b.ZMax-g.BoundBox.ZMax,2),'mm')
        for end in ('Front','Rear'):
            bar=d.getObject('Driver_Bar_'+end+'_'+suffix).Shape
            print(suffix,end,'bar gap to fins',round(bar.distToShape(sink)[0],3))
    print('Floor to tracks',round(d.Sponson_L.Shape.distToShape(d.Track_L.Shape)[0],2),'mm')
print('PASS')
