from body import *
import refs
from asm import vol
root=os.path.abspath(HERE+'..')+'/'
def read(n):
    s=Part.Shape();s.importBrep(root+'shapes/'+n+'.brep');return s
def front():
    # Uniform outside face, deep return flanges and a continuous speaker well.
    # Screw seats and the original removable strap remain at their A2 coordinates.
    q=box(2.4,140.05,3,76.6,151,64.3)
    q=q.cut(box(4.9,139,5.5,74.1,148.5,61.8))
    p=[q,box(22.5,140.05,12.5,56.5,149,49.5)]
    c=[box(25.1,139,15.1,53.9,149.1,46.9)]
    for x in (20.1,58.9):
        p.append(box(x-3.8,140.05,26,x+3.8,148.7,36))
        c.extend([cyl(1.3,3.6,(x,139,31),(0,1,0)),cyl(1.4,4.6,(x,142.6,31),(0,1,0))])
    for x,z in ((14,60.5),(65,60.5),(5.5,14),(73.5,14)):
        p.append(cyl(4.7,9,(x,140.05,z),(0,1,0)).common(box(2.4,140,3,76.6,150,64.3)))
        c.extend([cyl(1.3,13,(x,139,z),(0,1,0)),cyl(2.3,11,(x,141.2,z),(0,1,0))])
    for i in range(6):
        for j in range(6):c.append(cyl(1.5,6,(39.5+(i-2.5)*4.4,148,31+(j-2.5)*4.6),(0,1,0)))
    return cut(fuse(p),c).removeSplitter()
def rightbase(s):
    # Keep the original plinths as side buttresses, infill redundant M3 bores.
    p=[s]; c=[]
    for a in (-1,1):
        for b in (-1,1):
            x,y=SX+a*17.25,SY+b*27.125
            ox,oy=SX+a*20.05,SY+b*32.05
            p.extend([cyl(2.5,7,(ox,oy,25.5)),cyl(4.45,16.4,(x,y,21.6)),
                      cone(4.45,3.1,2,(x,y,38)),cyl(3.1,3.2,(x,y,39.8))])
            c.append(cyl(1.4,5.6,(x,y,38.5)))
    return cut(fuse(p),c).removeSplitter()
def guide(s):
    # Opposed deck-independent ledges. Material grows inward from both rails
    # when printed upside down. Guides end outside the populated face of the PCB.
    l=[s]
    for sign,x0,travel in [(1,9,10.5),(-1,70,7.5)]:
        def ramp(profile,y0,y1):
            return prism_y([(x0+sign*a,z) for a,z in profile],y0,y1)
        l.append(ramp([(-2,16.8),(travel,16.8),(travel,21.7),(-2,21.7)],15.8,20.4))
        l.append(ramp([(-1.8,21.2),(travel,21.2),(travel,22.5),(3.4,22.5+travel-3.4),(3.4,34),(-1.8,39.2)],15.8,18.55))
        l.append(ramp([(-2,22.55),(travel,22.55),(travel,24),(1,29),(-2,31)],20.85,23.1))
        l.append(prism_x([(16,22.7),(23.1,22.7),(23.1,31.8),(16,38.9)],x0-3 if sign==1 else x0+.05,x0-.05 if sign==1 else x0+3))
        l.append(prism_x([(20.75,21.65),(21.6,21.65),(22.6,22.65),(22.6,23.3),(20.75,23.3)],min(x0,x0+sign*travel),max(x0,x0+sign*travel)))
    return fuse(l)
def sockets(s):
    p=[s];c=[]
    for pl in [PF,PR]:
        Q=pl.multiply(PB)
        # Refill old separate pod seat and rebuild inside existing ramp outline.
        for patch in [box(-25.6,-10.4,0,25.6,12.8,4),box(-16.9,-8.6,0,16.9,10.8,10.2)]:
            p.append(place(patch,pl).common(tub_outer()))
        for u in (-20.5,20.5):p.append(place(cyl(1.6,7.1,(u,1,1.4)),pl).common(tub_outer()))
        p.append(place(box(-19.0,-5,-.1,19.0,5,5.15),Q))
        # Ledge at the PCB back, 0.15 axial play to the nylon retaining washers.
        c += [place(q,Q) for q in (box(-12.9,-6.9,-16,12.9,6.9,1.6),
              box(-9.2,-4.8,-15,9.2,4.8,16))]
        for x in (-15.65,15.65):
            c.extend([place(cyl(4.5,16.85,(x,0,-17)),Q),place(cyl(1.4,4.95,(x,0,-.35)),Q)])
    return cut(fuse(p),c).removeSplitter()
def hardware(pl,u):
    Q=pl.multiply(PB)
    washer=cyl(4,.8,(u,0,-.95)).cut(cyl(1.1,2,(u,0,-1)))
    bolt=refs.screw("M2",(u,0,-.95),(0,0,1),5)
    insert=refs.insert("M2",(u,0,-.95),(0,0,1),.8)
    return [place(q,Q) for q in (bolt,insert,washer)]
def prep():
    def get(n):
        s=Part.Shape();s.importBrep(root+'../../print-build/cad/'+n+'.brep');return s
    def save(n,s):
        print(n,s.isValid(),len(s.Solids),s.BoundBox,round(s.Volume/1000,3),flush=True)
        assert s.isValid() and len(s.Solids)==1,n
        s.Solids[0].exportBrep(root+'shapes/'+n+'.brep')
    save('Front_Panel',front());save('Spine',guide(get('Spine')))
    a=get('Sponson_L')
    b=rightbase(a)
    save('RightBase',turn(b))
    save('Sponson_L',sockets(a));save('Sponson_R',turn(sockets(b)))
if __name__=='__main__':prep()
