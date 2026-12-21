from asm import *
import sys
allparts=items()
P={i.name:i.shape for i in allparts if i.kind not in ('beam','tool')}
def match(pat,side=''):
    return {n for n in P if n.startswith(pat) and n.endswith(side)}
def path(label,moving,removed,points):
    hits={}
    for x,y,z in points:
        for n in moving:
            p=P[n].translated(V(x,y,z))
            for k in P.keys()-moving-removed:
                if not p.BoundBox.intersect(P[k].BoundBox):continue
                v=vol(p,P[k])
                if abs(v)>.002 and abs(v)>abs(hits.get((n,k),(0,))[0]): hits[n,k]=(round(v,4),(x,y,z))
    print(label,len(moving),'parts',len(points),'poses',hits or 'CLEAR',flush=True)
def up(*dz):return [(0,0,z) for z in dz]
def side(q):
    s='_'+q
    b=match('Bay_Lid',s); f=match('Grille',s)
    sb=match('S_Bay_lid',s); sf=match('S_Grille',s)
    print('side',q,'sink margin',round(P['Heatsink'+s].distToShape(P['Grille'+s])[0],3),flush=True)
    path(q+' frame only',f,sf,up(.2,1,2,3,5,8,12,24,35))
    direction=-1 if q=='L' else 1
    path(q+' lid slide then lift',b,sb,[(0,direction*t,0) for t in (.3,1,2,3,4,5,6)]+[(0,direction*6,t) for t in (.5,1.5,3,6,12,24,35)])
    path(q+" skirt",match("Skirt",s),match("S_Skirt",s),[(direction*t,0,-t) for t in (.5,1,2,4,6,12,25)])
    dr=match(('Driver_','Heatsink','S_Driver_board','I_Driver_board','I_Grille'),s)
    path(q+' driver, bars and hardware',dr,sf|f|match('S_Driver_bar',s),up(.5,2,5,8,12,16,20,22,24,26,28,32,36,40,46))
    if q=='L':
        path('S3 with plugs',{'S3','S3_Plugs'},sb|b|match('S_S3_board'),up(1,5,10,15,20,24,28,30,32,34,38,42))
    else:
        path('PDB alone',{'Power_Board'},sb|b|match('S_Power_board'),up(1,6,10,15,18,21,24,32))
        path('PDB and tray',match(('Power_Tray','Power_Board','S_Power_board','I_Power_board')),sb|b|match('S_Power_tray'),up(1,5,10,16,22,26,30,32,35,40))
    for n in sorted(sb|sf|match(('S_Driver_bar','S_S3_board','S_Power_board','S_Power_tray'),s)):
        bb=P[n].BoundBox
        t=cyl(2.4,90,(bb.Center.x,bb.Center.y,bb.ZMax+.02))
        obs=[k for k,v in P.items() if vol(v,t)>.001]
        print(n,'90 mm shaft',obs or 'CLEAR',flush=True)
    for n in sorted(match('S_Sponson_to_spine',s)):
        bb=P[n].BoundBox
        t=cyl(2.4,45,(bb.Center.x,bb.Center.y,bb.ZMax+.02))
        print(n,'45 mm shaft',[k for k,v in P.items() if vol(v,t)>.001] or 'CLEAR',flush=True)
if sys.argv[1]=='center':
    path('battery cover incl antenna and hub screws in place',{'Battery_Lid','Lid_Knob'},match('S_Battery'),[(0,-t,t*.6) for t in (.1,.3,.6,1,2,3,4)]+[(0,-4,z) for z in (3,4,6,10,18,25,35)])
    for name in ('Antenna','Hub_Top','Battery_Lid','S_Hub_top_20_4p5_62p1_C','SG90_Pan_Reference','Track_L','H_Neck'):
        if name in P: print(name,P[name].BoundBox)
else: side(sys.argv[1])

