from integrate import *
import sys
doc=A.openDocument(root+'shapes/Gladiator_A2_M3.FCStd')
drop=('Pod_','S_Sensor_pod','I_Sensor_pod','S_Hub_foot','Hub_Foot','Power_Tray','S_Power_tray','I_Power_tray','Speaker_Box','Mast_Lock','Lock_Shoe','Tilt_Axle','S_Mast_lock','I_Mast_lock','S_Tilt_axle','I_Tilt_axle')
replace={'Spine':'Spine','Front_Panel':'Front_Panel','Sponson_L':'Sponson_L','Sponson_R':'Sponson_R','Mast_Tube':'Mast_Tube_v2','Neck':'Neck_Main','Tilt_Yoke':'Tilt_Yoke','Tilt_Receiver':'GH44_Tilt_Receiver','Pedestal':'Pan_Raised_Pedestal'}
P={o.Name:(read(replace[o.Name]) if o.Name in replace else o.Shape.copy()) for o in doc.Objects if o.TypeId=='Part::Feature' and not o.Name.startswith(drop+('Tool','Encoder_Shim','Foot_Check'))}
def mounts():
    for suffix in ['L','R']:
        for end,pl in [('Front',PF),('Rear',PR)]:
            for tag,x in [('a',-15.65),('b',15.65)]:
                for key,s in zip(('S','I','W'),hardware(pl,x)):
                    name=key+'_ToF_'+end+'_'+tag+'_'+suffix
                    yield name,(s if suffix=='L' else turn(s))
P.update(dict(mounts()))
def path(label,names,skip,delta):
    bad={};checks=0
    for v in delta:
        for name in names:
            s=P[name].translated(v)
            for n,t in P.items():
                if n in names or n.startswith(('Beam_',)+tuple(skip)) or not s.BoundBox.intersect(t.BoundBox):continue
                checks+=1
                h=vol(s,t)
                if abs(h)>.001:bad[name,n]=round(h,4)
    print(label,checks,len(delta),'poses',bad or 'clear',flush=True)
def test():
    mode=sys.argv[1]
    if mode=='static':
        changed=['Spine','Front_Panel','Sponson_L','Sponson_R']+[n for n in P if n.startswith(('S_ToF','I_ToF','W_ToF'))]
        pairs=set()
        for n in changed:
            a=P[n]
            for k,b in P.items():
                if k==n or (k,n) in pairs or not a.BoundBox.intersect(b.BoundBox):continue
                pairs.add((n,k));v=vol(a,b)
                if abs(v)>.001:print(n,k,round(v,4),flush=True)
        print('pairs screened',len(pairs),flush=True)
    if mode=='boards':
        up=lambda seq:[V(0,0,i) for i in seq]
        path('Hub release',['Hub_Top'],['S_Hub_top','Battery_Lid','Wing_nut','Washer_M3'],up([.3,2,5,10,15,25]))
        path('Hub',['Hub'],['Hub_Top','S_Hub_top','Battery_Lid','Wing_nut','Washer_M3'],up([.3,1,3,6,11,15,21,27,33,38,43,49,55]))
        path('Power board',['Power_Board'],['Bay_Lid_R','S_Bay_lid','S_Power_board'],up([.1,1,4,12,18,22,27,33]))
        path('S3',['S3','S3_Plugs'],['Bay_Lid_L','S_Bay_lid','S_S3_board'],up([.1,1,5,10,20,25,33,39]))
        path('Front panel',['Front_Panel','Speaker','Speaker_Strap']+[n for n in P if n.startswith(('S_Speaker','I_Speaker'))],['S_Front_panel'],[V(0,t,0) for t in (.2,1,3,6,12,20,32)])
        path('Lid',['Battery_Lid'],['Wing_nut','Washer_M3'],[V(0,-t,.6*t) for t in (.1,1,2,3,4)]+[V(0,-4,t) for t in (3,5,9,13,20)])
    if mode=='sensor':
        for e,pl in [('Front',PF),('Rear',PR)]:
            for side in ['L','R']:
                path('ToF '+e+side,['ToF_'+e+'_'+side],['S_ToF','W_ToF'],[V(v.x,v.y if side=='L' else -v.y,v.z) for t in (.2,.7,1.5,2,3,4,6,8,10,12,14,17,20,24,30) for v in [pl.multiply(PB).Rotation.multVec(V(0,0,-t))]])
        for n,b in P.items():
            if n.startswith('S_ToF'):
                e=PF if 'Front' in n else PR;x=-15.65 if '_a_' in n else 15.65
                for radius,z,ln in [(1.65,-75,72.5),(4,-25,24)]:
                    probe=place(cyl(radius,ln,(x,0,z)),e.multiply(PB))
                    if n.endswith('_R'):probe=turn(probe)
                    print(n,radius,'access',[(k,round(vol(probe,t),2)) for k,t in P.items() if not k.startswith(('Beam','S_ToF','W_ToF')) and vol(probe,t)>.001])
if __name__=='__main__':test()
