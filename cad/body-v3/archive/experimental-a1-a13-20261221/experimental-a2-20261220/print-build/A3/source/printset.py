import sys,os,shutil,csv
from integrate import *
sys.path.append(os.path.abspath('..'))
from prepare import *
import parts
parts.base=Path('shapes')
old=Path('../Gladiator_A2_Body_Only')
dest=Path('Gladiator_A3_Body')
main=dest/'27_part_build';trial=dest/'23_part_option'
for d in (main,trial,dest/'Checks',dest/'Views',dest/'Fit_and_tools'):d.mkdir(exist_ok=True,parents=True)
report=[]
def emit(dst,entries):
    full=Mesh.Mesh();rects=[];expected=0
    for obj,x,y in entries:
        if isinstance(obj,str):m=Mesh.Mesh('../single/'+obj+'.stl')
        else:
            assert obj.isValid() and len(obj.Solids)==1
            m=mesh(obj)
            assert abs(m.Volume/obj.Volume-1)<.002
        validate(m)
        b=m.BoundBox
        assert all(max(x1-x-b.XLength,x-x2,y1-y-b.YLength,y-y2)>10 for x1,y1,x2,y2 in rects)
        rects.append((x,y,x+b.XLength,y+b.YLength))
        expected+=m.Volume
        m.translate(x,y,0);full.addMesh(m)
    b=full.BoundBox;full.translate(110-b.Center.x,110-b.Center.y,0)
    full.write(str(dst));m=Mesh.Mesh(str(dst));validate(m,len(entries))
    assert abs(m.Volume/expected-1)<.0001
def one(f,s):emit(f,[(s,0,0)])
for f in (old/'01_Start').glob('*.stl'):shutil.copyfile(f,(main if f.name[:2]!='00' else dest/'Fit_and_tools')/f.name)
for f in (old/'04_Tools').glob('*.stl'):shutil.copyfile(f,dest/'Fit_and_tools'/f.name)
shutil.copyfile(old/'00B_V2_socket_trial.stl',dest/'Fit_and_tools/00B_V2_socket_trial.stl')
for f in (old/'02_Body').glob('*.stl'):
    if f.name[:2] in ('05','07','10'):shutil.copyfile(f,main/f.name)
    if f.name[:2]=='04':shutil.copyfile(f,main/'04L_Left_S3_once.stl')
one(main/'03_Spine_hub_seats.stl',prepare('Spine')[0])
one(main/'04R_Right_power_once.stl',read('RightBase'))
emit(main/'06_Lids_and_panels.stl',[('Bay_Lid_L',0,0),('Bay_Lid_L',89,0),(prepare('Front_Panel')[0],0,107),('Rear_Panel',89,107)])
emit(main/'08_Sensor_pods.stl',[('Pod_Front_L',0,y) for y in (0,35,70,105)])
emit(main/'09_Retainers.stl',[('Hub_Top',0,0),('Speaker_Strap',0,39),('Switch_Keeper',68,0)])
one(trial/'04L_Trial_left.stl',read('Sponson_L'))
one(trial/'04R_Trial_right.stl',read('Sponson_R'))
nose=read('Sponson_L').common(box(CX-22,135,19,CX+22,169,49))
one(trial/'00C_Sensor_seat_sample.stl',nose)
for f in sorted(dest.rglob('*.stl')):
    m=Mesh.Mesh(str(f));validate(m,m.countComponents());b=m.BoundBox
    assert min(b.XMin,b.YMin,220-b.XMax,220-b.YMax)>13.99
    assert all(abs(a.BoundBox.ZMin)<.001 and a.Volume>0 for a in m.getSeparateComponents())
    qty=2 if f.name[:2] in ['01','02'] else 1
    report.append([str(f.relative_to(dest)),qty,m.countComponents(),round(b.XLength,3),round(b.YLength,3),round(b.ZLength,3),round(m.Volume/1000,3)])
    print(report[-1],flush=True)
assert sum(q*k for n,q,k,*_ in report if n.startswith('27_'))==27
def tab(path,rows):
    with path.open('w',newline='') as f:csv.writer(f).writerows(rows)
tab(dest/'Checks/Layouts.csv',[['File','Runs','Pieces/run','X','Y','Z','Solid cm3/run']]+report)
hw=list(csv.reader((old/'Joint_list.csv').open()))
hw=[r for r in hw if r[0] not in ('Power tray','Hub foot')]
for r in hw:
    if r[0]=='Power board':r[4]='Right side tub'
    if r[0]=='Speaker':r[4]='Front panel'
tab(main/'Joints.csv',hw)
sums=list(csv.reader((old/'Hardware.csv').open()))
for r in sums:
    if r[0] in ('M3 Heat-set','M3 x 6'):r[1]=int(r[1])-4
    if r[0]=='M2 x 5':r[1]=int(r[1])-2
tab(main/'Hardware.csv',sums)
print('PASS')
