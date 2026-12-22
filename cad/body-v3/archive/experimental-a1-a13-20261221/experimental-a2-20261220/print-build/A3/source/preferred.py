from checkA3 import *
P['Sponson_L']=doc.Sponson_L.Shape.copy()
P['Sponson_R']=read('RightBase')
for n in list(P):
    if n.startswith(('S_ToF','I_ToF','W_ToF')):del P[n]
for o in doc.Objects:
    if o.Name.startswith(('S_Sensor_pod','I_Sensor_pod','Pod_')):P[o.Name]=o.Shape.copy()
names=['Spine','Front_Panel','Sponson_R','Mast_Tube']
hits=[];m=0;exp=0
for i,n in enumerate(names):
    for k,t in P.items():
        if k in names[:i+1] or not P[n].BoundBox.intersect(t.BoundBox):continue
        m+=1
        v=vol(P[n],t)
        if abs(v)<.001:continue
        if k.startswith(('I_Power_board','I_Rear_panel','I_Front_panel','I_Speaker','I_Sensor_pod')) and abs(v-2.7332)<.001:exp+=1;continue
        hits.append((n,k,round(v,4)))
print(m,'pairs',exp,'expected M2 insert fits',hits or 'clear')
for e,pl in [('Front',PF),('Rear',PR)]:
    for side in ['L','R']:
        path('pod '+e+side,['Pod_'+e+'_'+side,'ToF_'+e+'_'+side],['S_Sensor_pod'],[V(0,v.y if side=='L' else -v.y,v.z) for t in (.2,1,2.4,5,8,12,16,20,24) for v in [pl.Rotation.multVec(V(0,0,-t))]])
for side in ['L','R']:
    q='Sponson_'+side
    for y in (31,70.5,110):
        x=6 if side=='L' else 73
        if side=='R':y=141-y
        c=cyl(2.4,45,(x,y,63.6))
        print(q,y,'45 mm key',[k for k,t in P.items() if not k.startswith(('Beam','Battery_Lid','Washer_M3','Wing_nut')) and vol(c,t)>.001])
assert not hits
print('DONE')
