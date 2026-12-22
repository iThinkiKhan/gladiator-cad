from prepare import *
from asm import items,vol
import refs
itemsA=items()
P={i.name:i.shape for i in itemsA if i.kind not in ('beam','tool') and not i.name.startswith(('Lid_Knob','Battery_Lid','S_Battery_lid'))}
x,y=39.5,4.5
s=prepare('Battery_Lid',True)[0]
s.translate(V(2.2,-101.2,-67.5));s.rotate(V(),V(1,0,0),180)
print('wing lid restored',s.BoundBox,flush=True)
assert abs(s.common(get('Battery_Lid')).Volume-s.Volume)<.001
stud=cyl(1.5,14,(x,y,59.5))
washer=cyl(4,.5,(x,y,67.5)).cut(cyl(1.65,2,(x,y,67)))
turning=cyl(15,15,(x,y,68)).cut(cyl(1.5,16,(x,y,67.5)))
def test(n,a,env):
    hits=[(k,v) for k,b in env.items() if (v:=vol(a,b))>.0001]
    assert not hits,(n,hits)
for n,a in [('stud',stud),('washer',washer),('turning envelope',turning),('finger space',cyl(21,20,(x,y,69)))]:
    test(n,a,P);print(n,'CLEAR',flush=True)
P['stud']=stud
test('washer+stud',washer,P);test('turning+stud',turning,P)
poses2=[(0,-v/4,v*.15) for v in range(17)]+[(0,-4,z) for z in (2.5,3,3.5,4,4.5,5,6,7,8,9,10,11,15,20,28,35)]
for p in poses2: test(p,s.translated(V(*p)),P)
print(len(poses2),'battery cover positions CLEAR')
print('Stud nominal radial slot play 0.35 mm, 5 mm engagement, 9 mm exposed, 5.5 mm above washer.')
print('PASS')
