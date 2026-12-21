from lib import *
d=A.openDocument(os.path.abspath('../experimental-a2-20261220/print-build/A3/Gladiator_A3_Body/Gladiator_A3_27.FCStd'))
def fmt(s):
 b=s.BoundBox
 return tuple(round(v,1) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax))
def shape(n): return d.getObject(n).Shape
def loc(sh,side,c,a):
 sh=sh.copy()
 if side=='R': sh=turn(sh)
 sh.rotate(V(CX,CY,BT), V(1,0,0),-a)
 sh.translate(V(*c)-V(CX,CY,BT))
 return sh
for z in (84,86,88,91,94):
 for a in (45,55,62,70,75):
  for y in (126,132,136):
   n=['Spine','Battery_Lid','Front_Panel','Mast_Tube','Neck','Pod_Front_L','Pod_Rear_R','Power_Board','Bay_Lid_R']
   L=[loc(shape(k),'L',(-28,y,z),a) for k in ('Driver_L','Heatsink_L')]
   R=[loc(shape(k),'R',(107,y,z),a) for k in ('Driver_R','Heatsink_R')]
   if max(k.BoundBox.YMax for k in L)>168 or max(k.BoundBox.ZMax for k in L)>114: continue
   hits=[(k,round(sh.common(shape(k)).Volume,1)) for group,ss in ((L,'L'),(R,'R')) for sh in group for k in n+[f'Sponson_{ss}'] if sh.BoundBox.intersect(shape(k).BoundBox) and sh.common(shape(k)).Volume>.2]
   print((z,a,y),[fmt(sh) for sh in L],hits)
print('Left side sections as viewed from the tub')
sections=['Spine','Sponson_L','Sponson_R']
for x,n in zip((5,-1,80),sections):
 sh=shape(n)
 for z in (22,26,30,34,38,42,46,50,54,58,62):
  print(n,x,z,''.join('#' if sh.isInside(V(x,y,z),.001,True) else '.' for y in range(0,141,2)))
print('Ys', ''.join(str(y//10%10) for y in range(0,141,2)))

