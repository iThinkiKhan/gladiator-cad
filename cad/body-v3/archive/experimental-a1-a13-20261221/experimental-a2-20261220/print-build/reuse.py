from prepare import *
from asm import vol,items
out=Path('Gladiator_A2_Body_Only')
out.mkdir(exist_ok=True)
P={i.name:i.shape for i in items() if i.kind not in ('tool','beam')}
s=P['Spine']
tube=Part.Shape();tube.importBrep(os.path.expanduser('~/scratch_claude/ground_up/brep/Mast_Tube_v2.brep'))
x,y=MAST
bolt=cyl(1.5,32,(24,y,13),(1,0,0))
wire=box(34.6,117,24.1,44.4,133,35.9)
shaft=cyl(1.8,32,(24,y,13),(1,0,0))
print('Tube',tube.BoundBox)
for n,ob in [('tube vs spine',tube),('M3 nominal',bolt),('3.6 bore',shaft),('wire path 9.8 x 11.8',wire)]:
 print(n,'vs spine',round(vol(ob,s),5),'vs tube' if n!='tube vs spine' else '',round(vol(ob,tube),5) if n!='tube vs spine' else '')
 assert vol(ob,s)<1e-4 and (n=='tube vs spine' or vol(ob,tube)<1e-4)
print('shoe overlap mm3',vol(P['Lock_Shoe'],tube))
for n,t in P.items():
 if n.startswith(('H_','Lock_Shoe','Mast_Lock','S_Mast_lock','I_Mast_lock')):continue
 if t.BoundBox.intersect(tube.BoundBox):
  v=vol(tube,t)
  print('tube vs',n,round(v,4))
  assert v<.001
for r in (1,1.16,1.5,2.4,2.8):
 tool=cyl(r,77,(-55,y,13),(1,0,0))
 print('axial probe r',r,[(q,round(vol(tool,P[q]),3)) for q in ('Track_L','DriveWheel_L','Spine')])
# A complete, sliced-out region of the actual 03 print shape. Retain its plug, side exit and nut pocket.
p=prepare('Spine')[0]
coupon=p.common(box(20,9,0,55,45,66)).removeSplitter()
print('coupon',coupon.BoundBox,len(coupon.Solids),coupon.isValid(),coupon.Volume/1000)
assert coupon.isValid() and len(coupon.Solids)==1
m=mesh(coupon); print('bed / hang',stats(m))
m.translate(110-m.BoundBox.Center.x,110-m.BoundBox.Center.y,0)
f=str(out/'00B_V2_socket_trial.stl');m.write(f);m=Mesh.Mesh(f);validate(m)
assert abs(m.Volume/coupon.Volume-1)<.001
print('Mesh',m.BoundBox,m.CountFacets,'pass')
