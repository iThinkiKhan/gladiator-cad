from expansion import *

def find_space(shapes, window, sizes):
    x0,x1,y0,y1,z0,z1 = window
    results=[]
    for w,l in sizes:
        for z in range(z0,z1+1,2):
            ok=[]
            for y in range(y0,y1-l+1,2):
                for x in range(x0,x1-w+1,2):
                    q = box(x,y,z,x+w,y+l,z+23)
                    if all(volume(q,s)<.01 for s in shapes):
                        ok.append((x,y,z))
            if ok:
                results.append(((w,l,23),ok[len(ok)//2],len(ok)))
                break
    return results

doc=open_base()
solid=geometry(doc)
for side in ("L","R"):
    base=doc.getObject("Sponson_"+side).Shape
    new=solid["Sponson_"+side]
    installed = [doc.getObject(n).Shape for n in (("S3","S3_Plugs") if side=="L" else ("Power_Board",))]
    fields= ["Driver_"+side,"Heatsink_"+side]
    window=(-55,-3,79,146,25,36) if side=="L" else (83,135,-7,69,25,36)
    rooms = [(44,72),(42,70),(44,65),(42,64),(40,58),(40,49)]
    new_solids=[new]+[solid[n] for n in fields]+[solid["Cradle_"+side]]+installed
    print(side, "A4",find_space(new_solids,window,rooms),flush=True)
    print(side, "A3",find_space([base]+[doc.getObject(n).Shape for n in fields]+installed,window,rooms),flush=True)

