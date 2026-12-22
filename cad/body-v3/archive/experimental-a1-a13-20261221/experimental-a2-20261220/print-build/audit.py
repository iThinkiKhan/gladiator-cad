from layout import *
import re
import itertools
entries=json.loads((root/'Records/plates.json').read_text())
expect={root/(p['name']+'.stl'):p for p in entries}
html=(root/'Checklist.html').read_text()
for a in re.findall('href="([^"]+)"',html):
 if a!='START_HERE.md':assert (root/a).is_file(),a
assert len(expect)==18 and html.count('type="checkbox"')==21
report=[]
for path in sorted(root.rglob('*.stl')):
 m=Mesh.Mesh(str(path));p,f=m.Topology
 a=expect.get(path)
 ns=len(a['pieces']) if a else 1
 validate(m,ns)
 pt=np.array([tuple(t) for t in p])
 t=np.array(f)
 edges=collections.Counter((int(x),int(y)) for face in f for x,y in zip(face,(face[1],face[2],face[0])))
 assert all(count==1 and edges[y,x]==1 for (x,y),count in edges.items()),path
 xyz=pt[t]
 v1,v2,v3=xyz.transpose(1,0,2);area=np.linalg.norm(np.cross(v2-v1,v3-v1),axis=1)/2
 assert np.isfinite(pt).all() and np.min(area)>0,path
 if a:
    children=m.getSeparateComponents()
    assert len(children)==ns
    for child in children:
        assert abs(child.BoundBox.ZMin)<.001 and child.Volume>0
    for i,j in itertools.combinations(children,2):
        b=i.BoundBox;c=j.BoundBox
        assert max(b.XMin-c.XMax,c.XMin-b.XMax,b.YMin-c.YMax,c.YMin-b.YMax)>=10
    assert min(m.BoundBox.XMin,m.BoundBox.YMin,220-m.BoundBox.XMax,220-m.BoundBox.YMax)>13.999
 b=m.BoundBox
 report.append([path.relative_to(root),ns,m.CountFacets,round(b.XLength,3),round(b.YLength,3),round(b.ZLength,3),round(m.Volume/1000,4),'OK'])
print('Closed, consistently oriented two-face edges, positive area, no self intersections, bed bounds, component counts:',len(report))
tab('Records/Final_check.csv',[['STL','Shells','Triangles','X mm','Y mm','Z mm','Solid cm3','Result']]+report)
print('PASS')
