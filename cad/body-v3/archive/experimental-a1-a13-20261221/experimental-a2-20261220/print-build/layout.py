from prepare import *
from refs import joints
import csv,hashlib,shutil
root=Path('Gladiator_A2_Print_20261220')
for d in ('01_Start','02_Body','03_Mast','04_Tools','Singles','Records'): (root/d).mkdir(parents=True,exist_ok=True)
labels={'Sponson_L':'Side_tub','Skirt_L':'Track_skirt','Bay_Lid_L':'Slide_lid','Grille_L':'Fin_frame','Driver_Bar_Front_L':'Driver_clamp','Encoder_Mount_L':'Encoder_mount','Magnet_Plug_L':'Magnet_plug','Pod_Front_L':'Floor_pod','Wing_Lid':'Battery_lid_M3','Foot_Check':'Deck_gauge','A_Tongue':'Seam_tongue','B_Lip':'Seam_lip','Key':'Trial_key','Socket':'Trial_socket','Wing_test':'Trial_slot','Stud_base':'Trial_insert_base'}
def label(n): return labels.get(n,n.removeprefix('H_'))
# Each row is (filename, number of copies of the layout, list of part/left/bottom).
# All coordinates below are recentered from measured STL bounds.
job=[
('01_Start/00_Fit_checks',1,[('Foot_Check',0,0),('A_Tongue',89,0),('B_Lip',89,30),('Key',89,62),('Socket',124,62),('Wing_test',89,104),('Stud_base',131,104)]),
('01_Start/01_Driver_pair_print_twice',2,[('Driver_Bar_Front_L',0,0),('Driver_Bar_Front_L',0,36)]),
('01_Start/02_Fin_frame_print_twice',2,[('Grille_L',0,0)]),
('02_Body/03_Spine',1,[('Spine',0,0)]),
('02_Body/04_Tub_print_twice',2,[('Sponson_L',0,0)]),
('02_Body/05_Track_skirts',1,[('Skirt_L',0,0),('Skirt_L',87,0)]),
('02_Body/06_Lids_and_panels',1,[('Bay_Lid_L',0,0),('Bay_Lid_L',89,0),('Front_Panel',0,107),('Rear_Panel',89,107)]),
('02_Body/07_Battery_lid_M3',1,[('Wing_Lid',0,0)]),
('02_Body/08_Sensor_pods_and_speaker',1,[('Pod_Front_L',0,y) for y in (0,35,70,105)]+[('Speaker_Box',66,0),('Switch_Keeper',70,68)]),
('02_Body/09_Board_mounts_and_strap',1,[('Power_Tray',0,0),('Hub_Top',64,0),('Hub_Foot',64,38),('Speaker_Strap',64,64)]),
('02_Body/10_Encoder_pair',1,[('Encoder_Mount_L',0,0),('Encoder_Mount_L',0,45),('Magnet_Plug_L',82,0),('Magnet_Plug_L',82,45)]),
('03_Mast/11_Mast_lock_and_shoe',1,[('Mast_Lock',0,0),('Lock_Shoe',70,0)]),
('03_Mast/12_Tube_upright',1,[('H_Mast_Tube',0,0)]),
('03_Mast/13_Neck_support',1,[('H_Neck',0,0)]),
('03_Mast/14_Pedestal_support',1,[('H_Pedestal',0,0)]),
('03_Mast/15_Tilt_set',1,[('H_Tilt_Yoke',0,0),('H_Tilt_Receiver',0,54),('H_Tilt_Axle',78,0)]),
('04_Tools/16_Encoder_setup',1,[('Tool_Plate',0,0),('Tool_Pin',40,0),('Tool_Push',73,0)]),
('04_Tools/17_Optional_shim',1,[('Encoder_Shim',0,0)])]
def tab(n,rows):
 with (root/n).open('w',newline='') as f: csv.writer(f).writerows(rows)
def hardware():
    hw=[['Joint','Thread','Length mm','Qty','Fastens into','Retention','Washer qty']]
    totals=collections.Counter()
    for n,h,k,p,d,L,o,sd in joints():
        num=len(sd); hwtype=k[:2]; w=num if k=='M3W' else 0
        ret='Hex nut' if k=='M3N' else 'Heat-set' if o!=None else 'Existing chassis'
        if n=='Battery_lid':hwtype='M3 stud'; L=14
        hw.append([n.replace('_',' ').replace('Y70','Y70.5'),hwtype,L,num,h or ('Driver PCB' if n=='Driver_board' else 'Mast lock' if n=='Mast_lock_screw' else 'Mast' if n=='Mast_cross_bolt' else 'Deck'),ret, 1 if n=='Battery_lid' else w])
        totals[hwtype+' x '+str(L)]+=num
        if ret!='Existing chassis':totals[k[:2]+' '+ret]+=num
        totals['M3 washer for board and encoder']+=w
    totals['M3 wing nut']=1;totals['M3 washer for battery 8 OD x 0.5']=1
    tab('Joint_list.csv',hw);tab('Hardware.csv',[['Fastener','Count']]+sorted(totals.items()))
def build():
    hardware()
    counts=collections.Counter();meta=[]; table=[['Plate','Copies','Part','Per plate','Total','X mm','Y mm','Z mm','Solid cm3 each']]
    for name,copies,items in job:
        ident=name.split('/')[1][:2]
        merged=Mesh.Mesh();rects=[];pieces=[];vol=0
        for n,x,y in items:
            path='single/'+n+'.stl';m=Mesh.Mesh(path);validate(m)
            b=m.BoundBox;w,h,z=b.XLength,b.YLength,b.ZLength
            assert all(max(x1-x-w,x-x2,y1-y-h,y-y2)>10 for x1,y1,x2,y2 in rects)
            rects.append((x,y,x+w,y+h));pieces.append(dict(key=n,part=label(n),x=x,y=y,w=w,h=h,z=z))
            if not any(p['key']==n for p in pieces[:-1]):
                num=sum(q[0]==n for q in items)
                table.append([ident,copies,label(n),num,num*copies,*[round(i,2) for i in (w,h,z,m.Volume/1000)]])
                if len(items)>1:shutil.copyfile(path,root/'Singles'/(ident+'_'+label(n)+'.stl'))
            counts[n]+=copies;m.translate(x,y,0);vol+=m.Volume;merged.addMesh(m)
        b=merged.BoundBox;dx=110-b.Center.x;dy=110-b.Center.y;merged.translate(dx,dy,0)
        for p in pieces:p['x']+=dx;p['y']+=dy
        f=str(root/(name+'.stl'));merged.write(f);m=Mesh.Mesh(f);validate(m,len(items));b=m.BoundBox
        assert min(b.XMin,b.YMin,220-b.XMax,220-b.YMax)>=13.99 and abs(m.Volume-vol)/vol<.0001
        print(ident,copies,len(items),b,round(vol/1000,2),flush=True)
        meta.append(dict(id=ident,name=name,qty=copies,pieces=pieces,cm3=vol/1000))
    needs=collections.Counter()
    for f in base.glob('*.brep'):
        n=f.stem
        if n=='Lid_Knob':continue
        if n=='Battery_Lid':n='Wing_Lid'
        if n.endswith('_R'):n=n[:-1]+'L'
        needs[n.replace('Pod_Rear','Pod_Front').replace('Driver_Bar_Rear','Driver_Bar_Front')]+=1
    for n in ['Key','Socket','Wing_test','Stud_base','A_Tongue','B_Lip']:needs[n]+=1
    assert counts==needs,(counts-needs,needs-counts)
    tab('Parts.csv',table)
    (root/'Records/plates.json').write_text(json.dumps(meta,indent=2))
    print('Total',counts.total(),'unique',len(counts),'on robot',sum(len(p['pieces'])*p['qty'] for p in meta[1:16]),'PASS')
if __name__=='__main__':build()
