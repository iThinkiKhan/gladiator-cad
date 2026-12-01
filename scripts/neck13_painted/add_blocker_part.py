"""Add the collar-bore support blocker as a second part (subtype support_blocker) of the neck object.  python3 add_blocker_part.py in.3mf out.3mf"""
import re, sys, zipfile, math
src, dst = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src); files = {n: z.read(n) for n in z.namelist()}; order = z.namelist(); z.close()
AX, AY, R, H = 66.443, 66.443, 10.5, 37.0          # STL frame
N = 48
# mesh centred on its own bbox centre; the component transform puts the centre at (AX, AY, H/2) in the object frame
V, T = [], []
for k in range(N):
    a = 2 * math.pi * k / N
    V.append((R * math.cos(a), R * math.sin(a), -H / 2))
for k in range(N):
    a = 2 * math.pi * k / N
    V.append((R * math.cos(a), R * math.sin(a), H / 2))
V.append((0, 0, -H / 2)); V.append((0, 0, H / 2))
cb, ct = 2 * N, 2 * N + 1
for k in range(N):
    j = (k + 1) % N
    T += [(k, j, N + j), (k, N + j, N + k)]           # side, outward
    T += [(cb, j, k)]                                  # bottom, facing down
    T += [(ct, N + k, N + j)]                          # top, facing up
vx = ''.join('     <vertex x="%.7f" y="%.7f" z="%.7f"/>\n' % p for p in V)
tx = ''.join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % t for t in T)
obj = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
       'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
       ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n  <object id="2" p:UUID="00020000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'
       + vx + '    </vertices>\n    <triangles>\n' + tx + '    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n')
name = '3D/Objects/02_Support_Blocker_Collar_Bore.stl_2.model'
files[name] = obj.encode(); order.append(name)
m = files['3D/3dmodel.model'].decode()
comp = ('    <component p:path="/%s" objectid="2" p:UUID="00020000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 %.7f %.7f %.7f"/>\n' % (name, AX, AY, H / 2))
assert m.count('</components>') == 1
m = m.replace('   </components>', comp + '   </components>')
m = m.replace('<object id="2" p:UUID="00000001', '<object id="3" p:UUID="00000001').replace('<item objectid="2"', '<item objectid="3"')
files['3D/3dmodel.model'] = m.encode()
rels = files['3D/_rels/3dmodel.model.rels'].decode()
rels = rels.replace('</Relationships>', ' <Relationship Target="/%s" Id="rel-2" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>' % name)
files['3D/_rels/3dmodel.model.rels'] = rels.encode()
s = files['Metadata/model_settings.config'].decode()
part = ('    <part id="2" subtype="support_blocker">\n      <metadata key="name" value="02_Support_Blocker_Collar_Bore.stl"/>\n'
        '      <metadata key="matrix" value="1 0 0 %.7f 0 1 0 %.7f 0 0 1 %.7f 0 0 0 1"/>\n      <metadata key="source_file" value="02_Support_Blocker_Collar_Bore.stl"/>\n'
        '      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="0"/>\n'
        '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n' % (AX, AY, H / 2))
assert s.count('    </part>\n  </object>') == 1
s = s.replace('    </part>\n  </object>', '    </part>\n' + part + '  </object>')
s = s.replace('<object id="2">', '<object id="3">').replace('<metadata key="object_id" value="2"/>', '<metadata key="object_id" value="3"/>')
files['Metadata/model_settings.config'] = s.encode()
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as o:
    for n in order:
        o.writestr(n, files[n])
print('blocker part added: %d vertices, %d triangles' % (len(V), len(T)))
