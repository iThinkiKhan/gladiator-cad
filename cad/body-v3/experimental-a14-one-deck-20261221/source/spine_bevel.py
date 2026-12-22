"""0.4 mm bevel on the bed-side edge of the six spine sockets (Jim, 2026-12-22): room for first-layer flare. The joint gap is unchanged. Run before assemble.py.
Env: A9 = A13 FCStd (the A14 spine is the A13 spine), OUT = parts folder."""
import FreeCAD as A, Part, os, json
OUT=os.environ["OUT"]+"/"; C=.4; ZT=64.5; XM=39.5
s=A.openDocument(os.environ["A9"],True).getObject("Spine").Shape.copy()
def socket_edge(e):
    b=e.BoundBox
    if b.ZMin<ZT-.01 or e.Length<5: return False
    x0,x1=abs(b.XMin-XM),abs(b.XMax-XM); lo,hi=min(x0,x1),max(x0,x1); y=b.Center.y
    if not any(c-9.5<y<c+9.5 for c in (31,70.5,110)): return False
    return abs(lo-29.3)<.06 and (hi-lo<.01 or abs(hi-37.5)<.06)          # socket back, or slanted side from back to mouth
E=[e for e in s.Edges if socket_edge(e)]; print("GG edges",len(E),sorted((round(e.BoundBox.Center.x,1),round(e.BoundBox.Center.y,1),round(e.Length,1)) for e in E)); assert len(E)==18
t=s.makeChamfer(C,E); t=t if t.ShapeType=="Solid" else t.Solids[0]
gone=s.cut(t); print("GG valid",t.isValid(),"solids",len(t.Solids),"removed %.1f mm3"%(s.Volume-t.Volume),"added %.3f"%t.cut(s).Volume,"lowest cut Z %.2f"%gone.BoundBox.ZMin,"pieces",len(gone.Solids))
t.exportBrep(OUT+"Spine.brep"); json.dump({"new":["Spine"],"remove":[]},open(OUT+"parts_spine.json","w"))
