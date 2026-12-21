"""Broadside A2. Parametric changes to Jim's 20 Dec A1 solids, all lengths mm."""
from body import *
import refs
LID_TOP,SEAT=68.7,66.7
def rim(y0,y1,at):
    # Finger purchase outside the sloping wall but inside the track skirt width.
    return prism_z([(-57.2,y0+2),(-55.2,y0),(-.4,y0),(1.6,y0+2),(1.6,y1-2),(-.4,y1),
                    (-55.2,y1),(-57.2,y1-2),(-57.2,at+10),(-61.6,at+5.6),
                    (-61.6,at-5.6),(-57.2,at-10)],HT,LID_TOP)
def holes(points):
    return [s for x,y in points for s in (cyl(M3C,9,(x,y,62)),cyl(3.35,5,(x,y,SEAT)))]
def bay():
    p=[rim(-10.2,79.9,37)]
    # Positive overlap at the center only, so the driver clamp feet pass either side.
    p+=[prism_x([(79,63.1),(83.3,63.1),(83.3,65.0),(82.2,65.0),(79.9,67.3),(79,67.3)],CX-12,CX+12)]
    # Stiffening channels flanking the plug runs and two short guide fences.
    for x in (-53.35,-3.15): p.append(box(x,12,62.15,x+2,72,65))
    c=holes([(-50,-4.5),(-5.5,-4.5)])
    for x0,x1 in ((-50.8,-29.1),(-26.7,-5)):
        for y0,y1 in ((4,38),(40.4,74)):
            c.append(prism_z([(x0,y0+3),(x0+3,y0),(x1-3,y0),(x1,y0+3),(x1,y1-3),
                               (x1-3,y1),(x0+3,y1),(x0,y1-3)],60,66.1))
    return cut(fuse(p),c).removeSplitter()
def bezel():
    p=[rim(80.55,150.7,115)]
    for y in (86,138):
        for x in (-53.4,-3.15): p.append(box(x,y,62.2,x+2,y+6,65))
    c=holes([(CX,CY-23.5),(CX,CY+23.5)])
    # 1.5 per side, 2.0 at the ends of the fins. Rounded re-entrant corners.
    w=box(CX-26.25,CY-18,59,CX+26.25,CY+18,71)
    c.append(w.makeFillet(2.0,[e for e in w.Edges if e.BoundBox.ZLength>11]))
    c.append(prism_x([(78,60),(83.8,60),(83.8,65.4),(82.4,65.4),(80.4,67.4),(78,67.4)],CX-12.5,CX+12.5))
    # Cross flow at the two open ends of the fin channels.
    for y in (91.5,138.5):
        for offset in (-19,-12,12,19):
            x=CX+offset
            c.append(fuse([box(x-1.8,y-2.1,63,x+1.8,y+2.1,70)]+[cyl(1.8,7,(x,y+s*2.1,63)) for s in (-1,1)]))
    return cut(fuse(p),c).removeSplitter()
def tub(original):
    # Web each driver post to its adjacent sidewall. Stop below the insert pilot.
    # Keep the sloping sensor faces, track gap, wire passages and skirt seats intact.
    p=[]
    for y in (84.5,145.5):
        for x,sign in ((-50,-1),(-5.8,1)):
            p.append(cone(7.3,4.2,9,(x,y,21.8)))
            p.append(box(min(x,x+sign*7.5),y-1.6,21.9,max(x,x+sign*7.5),y+1.6,35.9))
    # A1 post and skirt block were tangent along a vertical seam at x=-54.2.
    # Bridge with real material, clear of the socket roof and insert bore.
    p.append(box(-55,144,35.5,-53.2,147,41))
    reinf=fuse(p).common(tub_outer()).common(box(-57.4,76,21,-1.2,154,42))
    reinf=reinf.common(prism_x(IN_YZ,-61,1).common(prism_y(IN_XZ,-30,175)))
    # Preserve full access to the skirt tongue socket beside the leading post.
    for a,b in TABS: reinf=reinf.cut(skirt_tab(a,b,.3,-60,-55.6))
    return fuse([original,reinf])
def shapes(d):
    return dict(Sponson=tub(d.Sponson_L.Shape),Bay_Lid=bay(),Grille=bezel(),
                Driver_Bar_Front=driver_bar(True),Driver_Bar_Rear=driver_bar(False))
def build(d):
    for o in list(d.Objects):
        if o.Name.startswith(('S_Bay_lid_front','I_Bay_lid_front')): d.removeObject(o.Name)
    for n,s in shapes(d).items():
        assert s.isValid() and len(s.Solids)==1,(n,len(s.Solids))
        s=s.Solids[0]
        for side,t in (('L',s),('R',turn(s))):
            o=d.getObject(n+'_'+side)
            print(n,side,round(o.Shape.Volume/1000,2),'to',round(t.Volume/1000,2),flush=True)
            o.Shape=t
            o.Label=side+'  '+dict(Sponson='Braced sponson',Bay_Lid='Slide lid | two M3 x 6',Grille='Open heatsink frame | two M3 x 6',Driver_Bar_Front='Common driver clamp A',Driver_Bar_Rear='Common driver clamp B')[n]
            o.Note='A2 | '+('Top face down' if n in ('Bay_Lid','Grille') else 'Floor down' if n=='Sponson' else 'Feet down, tower up. Four identical clamps.')
    for o in d.Objects:
        n=o.Name
        if n.startswith(('S_Grille','S_Bay_lid','I_Grille')):
            side=n[-1]
            b=o.Shape.BoundBox
            x,y=b.Center.x,b.Center.y
            p=(x,y,SEAT)
            if n.startswith('S_'):
                o.Shape=refs.screw('M3',p,(0,0,-1),6)
                o.Label=side+'  '+('Frame' if 'Grille' in n else 'Slide lid')+' M3 x 6  Y%g'%y
            else:
                o.Shape=refs.insert('M3',p,(0,0,-1),SEAT-HT)
                o.Label=side+'  Frame M3 insert  Y%g'%y
    d.recompute()
