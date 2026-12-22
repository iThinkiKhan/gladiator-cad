"""Rebuilds the spine from its A1 recipe plus the A4 wire ports and A7 deck, in place of A9s stored solid.
Why: in A1 the mast socket block top (Z 9.0) was exactly tangent to the 8 mm cross-bolt pockets, which left a
self-crossing face; A4 made it worse and later booleans on it gave wrong or empty solids. Block top is now Z 8.7.
A3s two hub guides (Y 16-23) are not replayed because the rear hub is gone."""
import sys, os
from lib10 import *
A1=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../experimental-a1-20261220/source")
def sound(n,s,want):
    assert not s.isNull() and s.isValid() and len(s.Solids)==1, n
    assert abs(s.Volume-want)<60, (n,s.Volume,want)
def spine():
    sys.dont_write_bytecode=True; sys.path.insert(0,A1)
    src=open(A1+"/body.py").read(); a="box(2, 109, 2, 77, 117, 9)"; assert src.count(a)==1
    b={"__name__":"a1body"}; exec(compile(src.replace(a,"box(2, 109, 2, 77, 117, 8.7)"),"body","exec"),b)
    s=b["spine"](); sound("A1",s,119996)
    mir=lambda q:q.mirror(V(39.5,0,0),V(1,0,0))
    def port(y,x0=-4,x1=11.5):
        y0,y1,z0,z1,r=y-12,y+12,27,41,3
        q=[box(x0,y0+r,z0,x1,y1-r,z1),box(x0,y0,z0+r,x1,y1,z1-r)]+[cyl(r,x1-x0,(x0,u,z),(1,0,0)) for u in (y0+r,y1-r) for z in (z0+r,z1-r)]
        return q[0].fuse(q[1:]).removeSplitter()
    s=s.cut([port(92),port(122),mir(port(48)),mir(port(91))]).removeSplitter(); sound("ports",s,118081)
    f=Part.makeFace(s.slice(V(0,0,1),64.4),"Part::FaceMakerBullseye")
    s=s.fuse(f.extrude(V(0,0,3.1)).common(box(1,101.6,64.38,78,140,67.51))).removeSplitter()
    for x in (24.5,54.5): s=s.fuse(cyl(4.9,13.8,(x,130,58.2)))
    for x in (24.5,54.5): s=s.cut(cyl(2.3,5.3,(x,130,66.8)))
    s=s.removeSplitter(); sound("deck",s,124746); return s
