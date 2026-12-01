"""Reference-only model of Jim's hand-built masthead accessory PDB.

Reads the canonical head assembly; does not alter head or print geometry.
Run on cad-lab with Python 3. An optional JSON file overrides DRAFT below.
All unmeasured dimensions remain explicitly provisional.
"""
import sys, json, hashlib
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as A, Part

ROOT = Path('/home/buralien/projects/gladiator-cad')
BASE = ROOT / 'cad/head/v2-mast-20261028/release/Gladiator_Head_v2_RELEASE.FCStd'
OUT = ROOT / 'cad/head/v2-mast-20261028/release/power-board-review'
OUT.mkdir(parents=True, exist_ok=True)
V = A.Vector
DRAFT = {
    'status': 'Selected photo; GND column4, 5V column11, SCL N8-N11, SDA S8-S11 confirmed; stated GND11/5V10 counts retained, power end letters conflict by one hole',
    'board_length_mm': 60.0, 'board_height_mm': 40.0, 'board_thickness_mm': 1.5,
    'mounting_pitch_mm': [54.5, 36.0], 'mounting_hole_diameter_mm': 2.0,
    'header_pitch_mm': 2.54, 'header_width_mm': 2.54, 'header_height_mm': 8.5,
    'socket_opening_mm': 1.0, 'socket_depth_mm': 6.0,
    'socket_direction': 'inward',
    'socket_direction_status': 'Confirmed by Jim 2026-11-06: inward through the frame opening',
    'mounting_fit_status': 'Jim 2026-11-06: on screen frame; revised mounting holes NOT PRINTED YET',
    'grid_reference': {'rows': 'ABCDEFGHIJKLMNOPQRST', 'columns': 14, 'pitch_mm': 2.54, 'first_uv_mm': [5.87,3.49],
                       'status': 'A-T / 01-14 grid; centered 60x40/2.54 lattice datum assumed. Power columns and full I2C pin ranges confirmed. Power count/end-letter discrepancy remains explicit.'},
    'headers': [
        {'net': 'GND', 'count': 11, 'axis': 'horizontal', 'first_pin_uv_mm': [5.87,11.11], 'photo_grid_estimate': 'Column4 and stated 11 sockets confirmed. A4-K4 derived from count; Jim also gave A4-J4 (10 holes), endpoint unresolved by one hole.'},
        {'net': '5V', 'count': 10, 'axis': 'horizontal', 'first_pin_uv_mm': [5.87,28.89], 'photo_grid_estimate': 'Column11 and stated 10 sockets confirmed. A11-J11 derived from count; Jim also gave A11-K11 (11 holes), endpoint unresolved by one hole.'},
        {'net': 'SCL', 'count': 4, 'axis': 'vertical', 'first_pin_uv_mm': [38.89,21.27], 'photo_grid_estimate': 'N8-N11 confirmed by Jim; nearer the power outputs'},
        {'net': 'SDA', 'count': 4, 'axis': 'vertical', 'first_pin_uv_mm': [51.59,21.27], 'photo_grid_estimate': 'S8-S11 confirmed by Jim; nearer screen-end board edge'},
    ],
    'incoming_feed': 'Jim selected configuration in latest clipboard photo: STRAIGHT JST-XH in the gap beside spaced/staggered four-socket I2C strips; long housing axis along board length. 4-pin to dual 2-pin. Precise center, supplied housing dimensions, split location and pin order unconfirmed.',
    'holder_labels': 'Jim proposes recessed labels on interior faces of next screen holder; placement pending actual header offsets',
    'plugged_stack_including_pcb_mm': 25.0,
    'male_plug_envelope': 'Jim measured 25 mm INCLUDING 1.5 mm PCB: 23.5 mm inward projection; representative measured stack applied to all rows. Individual female/plug split and widths still nominal.',
    'service_method': 'Jim will unmount PCB from screen holder to plug in connections, then remount; no mounted insertion/finger-access requirement assumed',
    'physical_fit_report': 'Jim fit-tested the actual plugs in person and reports some room; actual row offsets and full-motion physical clearance not supplied',
    'jst_reference': {'type': 'Straight/perpendicular direction CONFIRMED by Jim 2026-11-06; B4B-XH-A + XHP-4 is a representative catalog envelope, actual supplied housing dimensions unmeasured',
                      'pitch_mm': 2.5, 'mated_height_mm': 9.8, 'body_length_mm': 12.4, 'body_width_mm': 5.75,
                      'source': 'https://www.jst-mfg.com/product/pdf/eng/eXH.pdf',
                      'wire_exit_probe_mm': [8.0,9.4,1.9],
                      'probe_status': 'Assumed 8 mm straight exit space, 4 wires at 2.5 pitch with 1.9 max insulation OD; NOT a measured wire shape or specified bend radius'},
    'connector_options': [
        {'id': 'A', 'center_uv_mm': [43.97,12.08], 'description': 'Selected final photo configuration; center estimated from photo, not measured'},
    ],
    'provenance': {
        'confirmed_by_jim_in_referenced_chat': 'Earlier 5/5/3/3 plan superseded by final photo: GND11, 5V10, SCL4, SDA4. Accessory power and I2C only; dedicated servo harnesses.',
        'inherited_from_release': '60 x 40 board; 54.5 x 36 mounting pattern, adjusted 2026-11-04; 2.0 mounting holes inherited assumption; thickness superseded by Jim measured 1.5',
        'confirmed_20261106': 'Inward sockets; GND11 longer lower power strip, 5V10 upper power strip. Four sockets each for SCL/SDA with buffer space; SCL nearer power, SDA nearer board edge. Latest clipboard configuration selected; prior comparison layouts superseded. Revised holder unprinted; recessed interior labels proposed.',
        'measured_20261106': 'Jim confirmed PCB 1.5 mm; PCB plus female socket plus inserted Dupont plug totals 25 mm; actual plugs fit with some room',
        'confirmed_pin_assignment': 'Jim explicitly confirmed GND in column4, 5V in column11; both four-pin signal strips in columns8-11, SCL rowN and SDA rowS.',
        'power_endpoint_discrepancy': 'Jim counted GND11/5V10 but reported A4-J4 (10) and A11-K11 (11), then explicitly kept GND column4 / 5V column11. Preserve net columns and stated counts; modeled power end letters K/J derived from counts, not accepted as final hole endpoints.',
        'unconfirmed': 'Power endpoint letters versus stated counts differ by one hole; centered lattice origin, exact connector center, widths and individual socket height, hole diameter, supplied connector dimensions/pin order/split location and wire bends. Revised mounting fit awaits print. Photo layout does not establish all sockets can be occupied at once.',
        'selected_photo': 'reference/masthead-power-board-20261106/final-selected-configuration.png; latest user image controls over earlier alternatives',
        'reference_chat': 'chatgpt-conversation://6aeced7f-05ac-83ea-a6c7-f8d5cad35b93',
    },
}
SELECTED_PARAMETERS = BASE.parent / 'power-board-selected' / 'parameters.json'
if len(sys.argv) > 1:
    DRAFT.update(json.loads(Path(sys.argv[1]).read_text()))
elif SELECTED_PARAMETERS.exists():
    DRAFT.update(json.loads(SELECTED_PARAMETERS.read_text()))
c = DRAFT
if c.get('selected_for_build'):
    OUT=BASE.parent/'power-board-selected';OUT.mkdir(parents=True,exist_ok=True)
elif c.get('review_variant'):
    variant=c['review_variant']
    assert Path(variant).name==variant and variant not in ('.','..')
    OUT=OUT/variant;OUT.mkdir(parents=True,exist_ok=True)
source = A.openDocument(str(BASE))
base_board = source.getObject('Side_Board_40x60_Placeholder').Shape
bb = base_board.BoundBox
u0, v0, x_inner = bb.YMin, bb.ZMin, bb.XMax
L, H, t = c['board_length_mm'], c['board_height_mm'], c['board_thickness_mm']
x_outer = x_inner - t
assert c['socket_direction'] in ('outward', 'inward')
outward = c['socket_direction'] == 'outward'

doc = A.newDocument('Masthead_Accessory_PDB_PROVISIONAL')
assembly = doc.addObject('App::DocumentObjectGroup', 'Power_Board')
context = doc.addObject('App::DocumentObjectGroup', 'Unchanged_Head_Context')
plug_group = doc.addObject('App::DocumentObjectGroup', 'Inserted_Plug_Envelopes')
plug_group.Label = 'Potential all-ports plug envelopes — not actual installed wiring'
options_group = doc.addObject('App::DocumentObjectGroup', 'Selected_JST_Input')
meta = doc.addObject('App::FeaturePython', 'Review_Notes')
for k, value in {
    'Status': c['status'], 'UVCoordinates': 'u=0 carrier end; u=60 screen end; v=0 lower edge; v=40 upper edge; tilt zero',
    'SocketDirection': c['socket_direction'] + ' - ' + c['socket_direction_status'],
    'MountingFitStatus': c['mounting_fit_status'], 'HolderLabels': c['holder_labels'],
    'SocketCounts': ', '.join(h['net']+' '+str(h['count']) for h in c['headers'])+'; see Status for confirmed versus proposed configuration',
    'PhotoGridStatus': str(c['grid_reference']),
    'PlugEnvelopeDocument': 'Masthead_Accessory_PDB_ALL_PORTS_ENVELOPES.FCStd; optional full occupancy study, not the actual installed cable selection',
    'Unconfirmed': c['provenance']['unconfirmed'], 'IncomingFeed': c['incoming_feed'],
    'MalePlugEnvelope': c['male_plug_envelope'], 'ElectricalScope': 'Mechanical reference only; no voltage, netlist, pull-up or conductor-size approval',
    'ServiceMethod': c['service_method'], 'PhysicalFitReport': c['physical_fit_report'],
    'JSTReference': str(c['jst_reference']),
    'SourceAssemblySHA256': hashlib.sha256(BASE.read_bytes()).hexdigest(),
}.items():
    meta.addProperty('App::PropertyString', k, 'Review'); setattr(meta, k, value)

def add(name, shape, group, color):
    assert shape.isValid() and not shape.isNull(), name
    o = doc.addObject('Part::Feature', name); o.Shape = shape; group.addObject(o)
    if o.ViewObject:
        o.ViewObject.ShapeColor = color
    return o

board = Part.makeBox(t, L, H, V(x_outer, u0, v0))
holes = []
for u in ((L-c['mounting_pitch_mm'][0])/2, (L+c['mounting_pitch_mm'][0])/2):
    for v in ((H-c['mounting_pitch_mm'][1])/2, (H+c['mounting_pitch_mm'][1])/2):
        holes.append([u,v])
        board = board.cut(Part.makeCylinder(c['mounting_hole_diameter_mm']/2, t+2,
                                           V(x_outer-1,u0+u,v0+v), V(1,0,0)))
pcb = add('Perfboard_60x40', board, assembly, (.08,.4,.18))
pcb.addProperty('App::PropertyString','Provenance','Review')
pcb.Provenance = c['provenance'].get('inherited_from_release','Board pose and mounting pattern inherited from canonical head release; 1.5 mm thickness measured by Jim.')

parts = [pcb]; positions = []; bodies = []; plugged_bodies = []; plug_parts = []
for h in c['headers']:
    n, pitch, width, height = h['count'], c['header_pitch_mm'], c['header_width_mm'], c['header_height_mm']
    assert h['axis'] in ('horizontal','vertical')
    du, dv = (pitch,0) if h['axis']=='horizontal' else (0,pitch)
    u, v = h['first_pin_uv_mm']
    # Every strip shares one provisional perfboard lattice; actual grid origin is unmeasured.
    gu, gv = c['headers'][0]['first_pin_uv_mm']
    assert abs((u-gu)/pitch-round((u-gu)/pitch))<1e-6
    assert abs((v-gv)/pitch-round((v-gv)/pitch))<1e-6
    lu, lv = ((n-1)*pitch+width,width) if du else (width,(n-1)*pitch+width)
    assert u-width/2>=0 and v-width/2>=0 and u-width/2+lu<=L and v-width/2+lv<=H
    xb = x_outer-height if outward else x_inner
    shape = Part.makeBox(height,lu,lv,V(xb,u0+u-width/2,v0+v-width/2))
    for i in range(n):
        pu,pv = u+i*du, v+i*dv
        half = c['socket_opening_mm']/2
        # Recesses indicate socket openings only; contact/terminal geometry is not yet measured.
        start = xb-.01 if outward else xb+height-c['socket_depth_mm']
        cut = Part.makeBox(c['socket_depth_mm']+.01,2*half,2*half,V(start,u0+pu-half,v0+pv-half))
        shape = shape.cut(cut)
        positions.append({'net':h['net'],'socket':i+1,'uv_mm':[pu,pv]})
    shape = shape.removeSplitter()
    o = add('Female_'+h['net'],shape,assembly,(.10,.10,.12))
    o.addProperty('App::PropertyString','PlacementStatus','Review');o.PlacementStatus='PROVISIONAL: offsets and envelope unmeasured'
    o.addProperty('App::PropertyInteger','SocketCount','Header');o.SocketCount=n
    o.addProperty('App::PropertyString','BoardUVFirstPin','Header');o.BoardUVFirstPin=str([u,v])
    o.addProperty('App::PropertyString','PhotoGridEstimate','Header');o.PhotoGridEstimate=h['photo_grid_estimate']
    parts.append(o); bodies.append((h['net'],shape))
    projection = c['plugged_stack_including_pcb_mm'] - t
    assert projection > height
    xp = x_outer-projection if outward else x_inner+height
    plug = Part.makeBox(projection-height,lu,lv,V(xp,u0+u-width/2,v0+v-width/2))
    op = add('Inserted_Plug_'+h['net'],plug,plug_group,(.35,.60,.91))
    op.addProperty('App::PropertyString','Provenance','Review');op.Provenance=c['male_plug_envelope']
    plug_parts.append(op)
    full = Part.makeBox(projection,lu,lv,V(x_outer-projection if outward else x_inner,u0+u-width/2,v0+v-width/2))
    plugged_bodies.append((h['net'],full))

context_names = ['Rear_Display_Frame','GH44_Dual_Carrier','GH44_Tilt_Receiver','Tilt_Yoke',
                 'SG90_Tilt_Reference','ST7789_Board','Camera_Tray','Camera_Cover','ESP32_CAM_Reference']
for name in context_names:
    original = source.getObject(name)
    color = (.65,.69,.74) if name not in ('ST7789_Board','ESP32_CAM_Reference') else (.15,.35,.23)
    add(name, original.Shape.copy(), context, color)

def context_hits(shape, names=context_names):
    hits=[]
    for name in names:
        other=source.getObject(name).Shape
        if shape.BoundBox.intersect(other.BoundBox):
            volume=shape.common(other).Volume
            if volume>.01:hits.append({'part':name,'volume_mm3':round(volume,3)})
    return hits

jst_options=[]
j = c['jst_reference']
assert not outward, 'Connector comparison currently configured for confirmed inward sockets'
for candidate in c['connector_options']:
    u,v=candidate['center_uv_mm'];length,width,depth=j['body_length_mm'],j['body_width_mm'],j['mated_height_mm']
    option = doc.addObject('App::DocumentObjectGroup','JST_Option_'+candidate['id']);options_group.addObject(option)
    option.Label='Option '+candidate['id']+' — '+candidate['description']
    shape=Part.makeBox(depth,length,width,V(x_inner,u0+u-length/2,v0+v-width/2))
    body=add('JST_'+candidate['id']+'_Mated_Reference',shape,option,(.93,.91,.82))
    body.addProperty('App::PropertyString','ReferenceOnly','Review');body.ReferenceOnly=j['type']+'; envelope, not detailed pin footprint'
    dx,du,dv=j['wire_exit_probe_mm']
    probe=Part.makeBox(dx,du,dv,V(x_inner+depth,u0+u-du/2,v0+v-dv/2))
    wire=add('JST_'+candidate['id']+'_Assumed_Wire_Exit_Space',probe,option,(.95,.65,.22))
    wire.addProperty('App::PropertyString','Assumption','Review');wire.Assumption=j['probe_status']
    rowhits=[]
    for net,row in plugged_bodies:
        vol=shape.common(row).Volume
        if vol>.01:rowhits.append([net,round(vol,3)])
    jst_options.append({'id':candidate['id'],'center_uv_mm':[u,v],'body':shape,'probe':probe,'body_object':body,
                        'body_context_overlaps':context_hits(shape),'body_row_overlaps':rowhits,
                        'wire_exit_probe_context_overlaps':context_hits(probe)})
doc.recompute()
doc.saveAs(str(OUT/'Masthead_Accessory_PDB_ALL_PORTS_ENVELOPES.FCStd'))
Part.export(parts, str(OUT/'Masthead_Accessory_PDB_board_only.step'))
Part.export(parts+[doc.getObject(n) for n in context_names],str(OUT/'Masthead_Accessory_PDB_in_head.step'))
for option in jst_options:
    Part.export(parts+[option['body_object']],str(OUT/('Masthead_PDB_JST_Option_'+option['id']+'.step')))
    if option['id']=='A':
        Part.export(parts+[option['body_object']]+[doc.getObject(n) for n in context_names],str(OUT/'Masthead_PDB_JST_Option_A_in_head.step'))
        Part.export(parts+plug_parts+[option['body_object']]+[doc.getObject(n) for n in context_names],str(OUT/'Masthead_PDB_All_Ports_Plug_Envelopes_in_head.step'))

# Fit review of measured-height, nominal-width plug envelopes and proposed inlet options.
overlaps=[]
for net,s in bodies:
    for name in context_names:
        other=source.getObject(name).Shape
        if s.BoundBox.intersect(other.BoundBox):
            volume=s.common(other).Volume
            if volume>.01: overlaps.append({'net':net,'part':name,'volume_mm3':round(volume,3)})
header_overlaps=[]
for i,(net,s) in enumerate(bodies):
    for net2,s2 in bodies[i+1:]:
        volume=s.common(s2).Volume
        if volume>.001: header_overlaps.append([net,net2,volume])
assert not header_overlaps,header_overlaps
plug_overlaps=[{'net':net,**hit} for net,shape in plugged_bodies for hit in context_hits(shape)]
T=V(39.5,113,247.5)
pan_names=['Tilt_Yoke','SG90_Tilt_Reference','Tilt_Pivot_Bolt','Pan_Raised_Pedestal','Pan_Rotor','Pan_Retainer']
motion=[]
for label,shape in plugged_bodies+[(o['id']+'_JST',o['body']) for o in jst_options]+[(o['id']+'_wire_probe',o['probe']) for o in jst_options]:
    for angle in range(-38,35,2):
        q=shape.copy();q.rotate(T,V(1,0,0),angle)
        for hit in context_hits(q,pan_names):motion.append({'item':label,'tilt_deg':angle,**hit})
option_results=[{k:v for k,v in o.items() if k not in ('body','probe','body_object')} for o in jst_options]
port_checks=[]
projection=c['plugged_stack_including_pcb_mm']-t;w=c['header_width_mm']
for point in positions:
    u,v=point['uv_mm'];shape=Part.makeBox(projection,w,w,V(x_inner,u0+u-w/2,v0+v-w/2))
    port_checks.append({'net':point['net'],'socket':point['socket'],'uv_mm':[u,v],
                        'full_stack_static_overlaps':context_hits(shape),
                        'pan_sample_row_envelope_clear':not any(h['item']==point['net'] for h in motion)})
report={'status':c['status'],'parameters':c,'source_assembly_sha256':meta.SourceAssemblySHA256,
        'mount_holes_board_uv_mm':holes,'socket_centers':positions,
        'valid_solids':{o.Name:{'valid':o.Shape.isValid(),'solids':len(o.Shape.Solids)} for o in parts},
        'nominal_header_body_overlaps_at_zero_tilt':overlaps,
        'plugged_envelope_overlaps_at_zero_tilt':plug_overlaps,
        'jst_options':option_results,
        'per_socket_full_stack_checks':port_checks,
        'motion_sample':{'tilt_deg':[-38,34,2],'against':pan_names,'overlaps':motion,'scope':'New envelopes only against pan-level parts; canonical frame and robot geometry unchanged. No full robot/pan/harness sweep.'},
        'plugged_projection_from_inner_pcb_mm':c['plugged_stack_including_pcb_mm']-t,
        'limitations':['Header counts and pin assignments are defined in parameters: distinguish confirmed photo data from proposed candidates. Centered grid datum, widths and individual socket height nominal; total plugged stack and PCB thickness measured','All-ports plug study is optional potential occupancy, NOT actual installed wiring; reported overlap depends on endpoint/grid datum and receiver reference accuracy','No solder tails, joints, full cables, strain relief or screw heads modelled',
                       'Straight/perpendicular JST-XH confirmed; catalog housing dimensions remain representative; wire exit probe is assumed space, not a measured harness or bend-radius specification','Sampled clearance only, not a full robot/pan/harness sweep or physical motion validation','Revised hole holder not yet printed; configuration acceptance is recorded in parameters, exact inlet center remains estimated','This is a reference model, not a printable part or PCB fabrication file']}
(OUT/'parameters_PROVISIONAL.json').write_text(json.dumps(c,indent=2)+'\n')
(OUT/'review.json').write_text(json.dumps(report,indent=2)+'\n')

# Dimensioned layout preview, carrier at left and screen at right, explicitly a board-local diagram.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
fig,ax=plt.subplots(figsize=(11,7.4));fig.patch.set_facecolor('#f2f5f8');ax.set_facecolor('#f2f5f8')
ax.add_patch(Rectangle((0,0),L,H,facecolor='#217350',edgecolor='#173c31',linewidth=2))
if c.get('show_clearance_mask'):
    from PIL import Image
    import numpy as np
    blocked=np.asarray(Image.open(BASE.parent/'power-board-review/plug_depth_hardware_mask.png')).astype(float)
    blocked=np.ma.masked_where(blocked==0,blocked)
    from matplotlib.colors import ListedColormap
    ax.imshow(blocked,origin='lower',extent=(0,L,0,H),cmap=ListedColormap(['#cc6455']),alpha=.65,interpolation='nearest',zorder=1)
grid=c['grid_reference'];gu,gv=grid['first_uv_mm']
for row,letter in enumerate(grid['rows']):
    u=gu+row*grid['pitch_mm']
    for col in range(grid['columns']):
        v=gv+col*grid['pitch_mm'];ax.add_patch(Circle((u,v),.27,facecolor='#c9ddcd',edgecolor='none',alpha=.65))
    ax.text(u,H+1.0,letter,ha='center',va='bottom',fontsize=7,color='#334155')
for col in range(grid['columns']):
    ax.text(-.8,gv+col*grid['pitch_mm'],str(col+1),ha='right',va='center',fontsize=7,color='#334155')
if not outward:
    # Actual frame rail inner edges at this side: zero-tilt world Z 235.5 and 259.5.
    # These bands show where the frame occupies the board's inner face.
    for low, high in ((0,235.5-v0),(259.5-v0,H)):
        ax.add_patch(Rectangle((0,low),L,high-low,facecolor='#d6b39d',alpha=.35,hatch='///',edgecolor='#e5c7ac'))
    ax.text(30,2,'LOWER FRAME RAIL — interior label space',ha='center',fontsize=9,color='#fff1da')
    ax.text(30,37,'UPPER FRAME RAIL — interior label space',ha='center',fontsize=9,color='#fff1da')
for u,v in holes:ax.add_patch(Circle((u,v),c['mounting_hole_diameter_mm']/2,color='#f2f5f8'))
colors={'GND':'#cbd5e1','5V':'#ff9a95','SDA':'#f8db72','SCL':'#8fcbff'}
for option in c['connector_options']:
    u,v=option['center_uv_mm'];preferred=option['id']=='A'
    ax.add_patch(Rectangle((u-j['body_length_mm']/2,v-j['body_width_mm']/2),j['body_length_mm'],j['body_width_mm'],
                          facecolor='#fff2b0' if preferred else '#dbe5ed',alpha=.85,edgecolor='#151f2b',linestyle='-' if preferred else '--',linewidth=1.3))
    ax.text(u,v,'JST-XH',ha='center',va='center',fontsize=10,weight='bold',color='#253345')
for h in c['headers']:
    u,v=h['first_pin_uv_mm'];du,dv=(c['header_pitch_mm'],0) if h['axis']=='horizontal' else (0,c['header_pitch_mm'])
    for i in range(h['count']):
        pu,pv=u+i*du,v+i*dv;w=c['header_width_mm']
        ax.add_patch(Rectangle((pu-w/2,pv-w/2),w,w,facecolor='#1c2028',edgecolor=colors[h['net']],linewidth=1))
        ax.add_patch(Rectangle((pu-.5,pv-.5),1,1,facecolor='#090b0e'))
    if h['net'] in ('GND','5V'):tx,ty=u+(h['count']-1)*du/2,v-4
    elif h['net']=='SCL':tx,ty=u,v+(h['count']-1)*dv+3
    else:tx,ty=u,v-4
    ax.text(tx,ty,h['net']+' ×'+str(h['count']),color=colors[h['net']],ha='center',va='center',weight='bold',fontsize=11)
ax.annotate('',xy=(60,44),xytext=(0,44),arrowprops={'arrowstyle':'|-|','color':'#334155'})
ax.text(30,45,'60 mm',ha='center',color='#334155',fontsize=11)
ax.annotate('',xy=(-4,40),xytext=(-4,0),arrowprops={'arrowstyle':'|-|','color':'#334155'})
ax.text(-6,20,'40 mm',rotation=90,ha='center',va='center',color='#334155',fontsize=11)
ax.text(0,-4,'CARRIER END  ·  u = 0',ha='left',color='#334155',fontsize=10)
ax.text(60,-4,'SCREEN END  ·  u = 60',ha='right',color='#334155',fontsize=10)
ax.set_title(c.get('layout_title','Masthead accessory power + I²C board\nSELECTED PHOTO LAYOUT — 11 GND · 10 5V · 4 SCL · 4 SDA'),loc='left',fontsize=15,fontweight='bold',pad=24,color='#18283b')
fig.text(.11,.065,c.get('layout_footer','Net columns + SCL N8–N11 / SDA S8–S11 confirmed • Power counts/end letters differ by one hole\n1.5 mm PCB / 25 mm potential plugged stack • Centered grid datum and JST center estimated'),fontsize=10,color='#4b5563')
ax.set_aspect('equal');ax.set_xlim(-9,65);ax.set_ylim(-7,49);ax.axis('off')
fig.savefig(OUT/'Board_layout_PROVISIONAL.png',dpi=160,bbox_inches='tight');plt.close(fig)

# Render the actual reference solids in board-local coordinates to expose the measured depth.
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch
fig=plt.figure(figsize=(11,7.5));ax=fig.add_subplot(111,projection='3d')
fig.patch.set_facecolor('#f2f5f8');ax.set_facecolor('#f2f5f8')
render_items=[(pcb.Shape,'#217350',1.0)]+[(o.Shape,'#252a32',1.0) for o in parts[1:]]+[(o.Shape,'#438ac5',.6) for o in plug_parts]
render_items.append((jst_options[0]['body'],'#e9c768',1.0))
from matplotlib.colors import to_rgba
all_faces=[];all_colors=[]
for shape,color,alpha in render_items:
    vertices,triangles=shape.tessellate(.25)
    coords=[(p.y-u0,p.z-v0,p.x-x_outer) for p in vertices]
    faces=[[coords[i] for i in tri] for tri in triangles]
    all_faces.extend(faces);all_colors.extend([to_rgba(color,alpha)]*len(faces))
ax.add_collection3d(Poly3DCollection(all_faces,facecolors=all_colors,edgecolors='#1d2c3a',linewidths=.12,zsort='average'))
ax.plot([61,61],[0,0],[0,25],color='#b43d34',linewidth=2)
ax.text(61,0,26,'25 mm total',color='#9c302b',fontsize=10)
ax.set_xlim(0,64);ax.set_ylim(0,40);ax.set_zlim(0,28);ax.set_box_aspect((64,40,28))
ax.view_init(elev=27,azim=-65)
ax.set_xlabel('Carrier → screen (mm)',labelpad=10);ax.set_ylabel('Board height (mm)',labelpad=10);ax.set_zlabel('Inward depth (mm)',labelpad=8)
ax.set_title(c.get('stack_title','Selected photo layout + optional all-ports plug envelopes\nNot actual installed wiring; precise pin positions await confirmation'),loc='left',fontsize=14,pad=20,color='#18283b')
ax.legend(handles=[Patch(color='#217350',label='PCB: measured 1.5 mm'),Patch(color='#252a32',label='Female sockets: nominal split'),
                   Patch(color='#438ac5',alpha=.6,label='Plug envelopes: total depth measured'),Patch(color='#e9c768',label='JST-XH A: reference envelope')],loc='upper left',bbox_to_anchor=(0,.93),fontsize=8)
fig.savefig(OUT/'Stack_and_JST_A_3D.png',dpi=160,bbox_inches='tight');plt.close(fig)
for op in plug_parts:doc.removeObject(op.Name)
doc.removeObject(plug_group.Name)
doc.recompute();doc.saveAs(str(OUT/'Masthead_Accessory_PDB_PROVISIONAL.FCStd'))
print(json.dumps({'output':str(OUT),'header_overlaps':overlaps,'potential_full_occupancy_overlaps':plug_overlaps,'jst_options':option_results,'motion_hit_count':len(motion),'status':c['status']},indent=2),flush=True)
A.closeDocument(doc.Name);A.closeDocument(source.Name)
