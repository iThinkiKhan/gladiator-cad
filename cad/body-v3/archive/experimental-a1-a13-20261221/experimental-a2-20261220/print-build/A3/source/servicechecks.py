from checkA3 import *
def probe(b,ignore):
    return [k for k,t in P.items() if not k.startswith(ignore+('Beam_',)) and vol(t,b)>.001]
for n,b in P.items():
    if n.startswith(('S_Power_board','S_Front_panel','S_Driver_bar','S_S3_board','S_Hub_top')):
        bb=b.BoundBox
        if n.startswith('S_Front'):
            t=cyl(1.65,70,(bb.Center.x,bb.YMax+.05,bb.Center.z),(0,1,0))
            skip=()
        else:
            t=cyl(2.4,75,(bb.Center.x,bb.Center.y,bb.ZMax+.05))
            skip=('Bay_Lid','S_Bay_lid','Grille','S_Grille','Battery_Lid','Wing_nut','Washer_M3')
        print(n,probe(t,skip))
def radial(name,host,x,y,z,dir):
    o=V(x,y,z)+dir*.1
    a=Part.makeCylinder(2.6,2.8,o,dir).cut(Part.makeCylinder(1.41,3.4,o-dir*.3,dir))
    q=vol(a,host)/a.Volume
    print('insert wall at',name,round(q,4))
for e,pl in [('F',PF),('R',PR)]:
    for x in (-15.65,15.65):
        Q=pl.multiply(PB)
        radial(e,P['Sponson_L'],*Q.multVec(V(x,0,-.15)),Q.Rotation.multVec(V(0,0,1)))
for x in (20.1,58.9):radial('speaker',P['Front_Panel'],x,142.6,31,V(0,1,0))
for a in (-1,1):
    for b in (-1,1):radial('PDB',P['Sponson_R'],79-SX-a*17.25,141-SY-b*27.125,43,V(0,0,-1))
for i in (0,3):
    P['outercell']=P['Cells'].Solids[i];sg=1 if i==0 else -1
    path('Cell'+str(i),['outercell'],['Battery_Lid','Wing_nut','Washer_M3','Cells'],[V(0,0,8),V(0,0,18.6),V(7*sg,0,18.6),V(14*sg,0,18.8),V(14*sg,0,30),V(14*sg,0,50),V(14*sg,0,62)])
    del P['outercell']
for side in ['_L','_R']:
    path('skirt'+side,['Skirt'+side],['S_Skirt'],[V(t if side=='_R' else -t,0,-t) for t in (.3,1,3,6,12,25)])
    path('driver'+side,[k for k in P if k.endswith(side) and k.startswith(('Driver_','Heatsink','S_Driver_board','I_Driver_board','I_Grille'))],['S_Driver_bar','Grille','S_Grille'],[V(0,0,t) for t in (1,5,10,18,24,27,34,45)])
print('DONE')
