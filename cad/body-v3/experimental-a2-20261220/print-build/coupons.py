from prepare import *
import shutil
def clip(n,shape):
    assert shape.isValid() and len(shape.Solids)==1
    m=mesh(shape);file='single/'+n+'.stl';m.write(file);m=Mesh.Mesh(file);validate(m)
    print(n,m.BoundBox,'ml',round(m.Volume/1000,2),flush=True)
# Center key and the actual socket, both printed in installation part orientations.
socket=pose('Spine').common(box(-1,57,0,14,82,21))
key=get('Sponson_L').common(box(-3,58,41,11,83,65))
key=fuse([key,box(-11,58,41,-.6,83,43.4)])
clip('Key',key)
clip('Socket',socket)
lid=prepare('Battery_Lid',True)[0].common(box(22.3,81,0,52.3,102,5))
clip('Wing_test',lid)
# Actual center battery insert bore and outer lip. Crop to the rear bridge.
base=prepare('Spine')[0].common(box(26,130,0,49,141,14))
clip('Stud_base',base)
for k in ['A_Tongue','B_Lip']:
 shutil.copyfile('../models/fit/'+k+'.stl','single/'+k+'.stl')
 validate(Mesh.Mesh('single/'+k+'.stl'))
print('PASS')
