import FreeCAD as A, Part, math, os, sys, time
V=A.Vector
def box(x0,y0,z0,x1,y1,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,h,p,d=(0,0,1)): return Part.makeCylinder(r,h,V(*p),V(*d))
def vol(a,b):
    if not a.BoundBox.intersect(b.BoundBox): return 0.
    t=0
    for s in (b.Solids or [b]):
        if a.BoundBox.intersect(s.BoundBox):
            try: t+=a.common(s).Volume
            except Exception: t+=-1e6
    return t
def allobjs(d):
    skip=("Beam_","Tool_","Encoder_Shim","Foot_Check","S3_Plugs","Installed_Board_Allowance")
    hid=("A4_Harness","A4_Space","A4_Port_Gauges","A6_Accessory_Gauges","G10_Tools","G11_Beams")
    out={}
    for o in d.Objects:
        if o.TypeId!="Part::Feature" or o.Name.startswith(skip): continue
        if any(g.Name in hid for g in o.InList): continue
        out[o.Name]=o.Shape.copy()
    return out
