"""Complete electrical graph with explicit evidence and design-only physical allocations."""
import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parents[1]
r=json.loads((O/'source-evidence/connections-baseline.json').read_text())
r.update(revision=5,date='2026-11-23')
for c in r['components']:
 if c['ref']=='U9':c.update(name='C4001 radar - NOT INSTALLED',status='Radar NEVER INSTALLED per Jim November20 development record. All radar ports intentionally unwired.')
 if c['ref']=='U10':c['name']='5V buck - model and rating unrecorded'
 if c['ref']=='M1':c['status']='Jim2026-11-23: LEFT motor connection at FRONT (+Y). Exact contact coordinates, polarity and lead dimensions unmeasured.'
 if c['ref']=='M2':c['status']='Jim2026-11-23: RIGHT motor leads route to BACK through power bay, via custom extended leads. Length, splice/extension details and contact coordinates unmeasured.'
 if c['ref'] in ['M3','M4']:c['status']='Repaired rotor/ring and stronger neck FITTED per Jim November23. Current saved mast contract revision14; no motion permission implied.'

# ---- Revision 6 (2026-11-30, Claude): charging cassette under the lower deck. Jim 2026-11-30: "use ecad to integrate
# wiring". Cells stay in the open holder on top; the cassette holds the AITIAO 4S 40A BMS and the DWEII USB-C charger.
# Low-side BMS: the robot's GND becomes the BMS P- output; cell negative (CELL_NEG) only goes to the BMS.
r.update(revision=6,date='2026-11-30')
for c in r['components']:
 if c['ref']=='BT1':
  c['name']='4S holder / cells (open holder on top of the lower deck)'
  c['pins']=[{'pin':'PLUS','net':'VBATT_RAW'},{'pin':'MINUS','net':'CELL_NEG'},{'pin':'TAP_4V2','net':'CELL_TAP_1'},
   {'pin':'TAP_8V4','net':'CELL_TAP_2'},{'pin':'TAP_12V6','net':'CELL_TAP_3'}]
  c['status']='Rev6 2026-11-30: MINUS now goes to the BMS B- (through J8), not to robot GND. The three middle taps are NEW balance leads soldered to the holder cell links (cells in series inside the holder). PLUS still feeds the switch.'
SRC_CAS='cad/battery-cassette/charge-cassette-v4-20261206 (Claude 2026-12-06); part sizes: measurements/outstanding-20261204.md'
r['components']+=[
 dict(ref='U11',name='AITIAO 4S 40A BMS - charging cassette',cad_object='Ref_BMS_U11',source=SRC_CAS,
  status='Rev6 design 2026-11-30. Pads per listing: B-, P-, balance 0V/4.2/8.4/12.6/16.8. Top-bleed balancing (43 ohm above 4.2 V) only while charging. Measured 2026-12-05: 60x45, 3.2 total. Pads on both 45 ends (0V, 8.4, 12.6 / 4.2, -, +, 16.8); pad positions estimated from photos. The 0V pad is B-; + is not used.',
  pins=[{'pin':'B_MINUS','net':'CELL_NEG'},{'pin':'P_MINUS','net':'GND'},{'pin':'B0_0V','net':'CELL_NEG'},
   {'pin':'B1_4V2','net':'CELL_TAP_1'},{'pin':'B2_8V4','net':'CELL_TAP_2'},{'pin':'B3_12V6','net':'CELL_TAP_3'},{'pin':'B4_16V8','net':'VBATT_RAW'}]),
 dict(ref='U12',name='DWEII USB-C 4S charger - charging cassette',cad_object='Ref_Charger_U12',source=SRC_CAS,
  status='Rev6 design 2026-11-30. Own USB-C port faces forward, 4 mm past the deck front edge; the board lies flat in a pod at the front-right (v4, no fin); the cable plugs in from the front, under the chassis. 16.8 V CC/CV about 0.56 A; no balancing. Robot must be switched OFF while charging.',
  pins=[{'pin':'USB_C_IN','net':'OPEN_USB_C_EXTERNAL_INPUT'},{'pin':'OUT_PLUS','net':'VBATT_RAW'},{'pin':'OUT_MINUS','net':'GND'}]),
 dict(ref='J8',name='XT30 cassette power plug (B- in, P- out)',cad_object=None,source=SRC_CAS,
  status='Rev6 PROPOSED: one XT30 so the cassette unplugs. Pin 1 = cell negative to BMS B-, pin 2 = BMS P- to robot GND. Location above the lead windows proposed.',
  pins=[{'pin':'B_MINUS','net':'CELL_NEG'},{'pin':'P_MINUS','net':'GND'}]),
 dict(ref='J9',name='JST-XH 5P balance plug',cad_object=None,source=SRC_CAS,
  status='Rev6 PROPOSED: balance leads from the holder links to the BMS, unpluggable. Pin 5 (16.8 V) also carries the 0.56 A charge current.',
  pins=[{'pin':'BAL0','net':'CELL_NEG'},{'pin':'BAL1','net':'CELL_TAP_1'},{'pin':'BAL2','net':'CELL_TAP_2'},{'pin':'BAL3','net':'CELL_TAP_3'},{'pin':'BAL4','net':'VBATT_RAW'}])]
r['open_items']+=['Rev6 charging: exact BMS pad positions; charger LED visibility; XT30/JST placement on the robot; wire gauges (B-/P- carry full robot current).']
r['stock_catalog']={
 'Dupont117':{'overall_length_mm':117,'includes_both_connectors':True,'end_genders':'mixture; individual lead end types unrecorded','use':'body same-deck connections'},
 'Dupont220':{'overall_length_mm':220,'includes_both_connectors':True,'end_genders':'mixture; individual lead end types unrecorded','use':'body top-to-bottom-deck connections ONLY'},
 'CustomMast':{'overall_length_mm':None,'use':'mast custom leads; individual lengths unrecorded'},
 'CustomPower':{'overall_length_mm':None,'use':'battery/motor/high-current runs; do not classify as Dupont'},
 'Coax':{'overall_length_mm':None,'use':'C6 RF; not Dupont'}}
components={c['ref']:c for c in r['components']}
ports={c['ref']+'.'+p['pin']:{'net':p['net'],'module':c['ref'],'terminal':p['pin'],'canonical':True,'wire_colour':p.get('wire_colour','')} for c in r['components'] for p in c['pins']}
decks={ref:('Mast' if ref in ['U7','U8','DS1','M3','M4','J1','J2','J3','J4','J5'] else 'Bottom' if ref in ['BT1','SW1','F1','U5','U10','J6','J7','M1','M2','U11','U12','J8','J9'] else 'Uninstalled' if ref in ['LS1','U9'] else 'Top') for ref in components}
virtual_components={}
def vport(name,net,component,deck):
 ports[name]=dict(net=net,module=component,terminal=name.split('.',1)[1],canonical=False,wire_colour='')
 decks[component]=deck
 virtual_components.setdefault(component,dict(ref=component,name=component+' design distribution datum',deck=deck))
 return name
edges=[]
def connect(a,b,evidence='Proposed physical branch; electrical net source-recorded',kind='External',category=None):
 assert ports[a]['net']==ports[b]['net'],(a,b)
 net=ports[a]['net'];ma=ports[a]['module'];mb=ports[b]['module']
 if kind=='LogicalBus':cls='LogicalBus'
 elif kind=='SolderBridge':cls='CustomInternal'
 elif category=='Power' or net.startswith('VBATT') and not ('SENSE' in net):cls='CustomPower'
 elif net=='RF_C6':cls='Coax'
 elif 'Mast' in [decks[ma],decks[mb]]:cls='CustomMast'
 else:cls='Dupont220' if decks[ma]!=decks[mb] and {decks[ma],decks[mb]}=={'Top','Bottom'} else 'Dupont117'
 edge=dict(id='W%03d'%(len(edges)+1),from_port=a,to_port=b,net=net,length_class=cls,kind=kind,mapping_status=evidence,
  stock_length_mm=117 if cls=='Dupont117' else 220 if cls=='Dupont220' else None,
  installed_length_mm=None,installed_lead_identification='Per-wire installed lead not traced; stock class follows user deck rule',
  length_evidence='Jim November23 overall connector-inclusive stock length and deck-use rule' if cls.startswith('Dupont') else 'Not measured; model uses editable design length',
  end_a_type='Unknown',end_b_type='Unknown',coordinate_status='Planning anchor/proposed contact allocation until separately surveyed')
 edges.append(edge);return edge

# Source-recorded point-to-point signals. Colours remain candidate groups where untraced.
for a,b in [('U1.GPIO4_TX','U2.GPIO17_RX'),('U1.GPIO5_RX','U2.GPIO16_TX'),
 ('U1.GPIO42','U3.RPWM'),('U1.GPIO41','U3.LPWM'),('U1.GPIO16','U4.R_EN'),('U1.GPIO11','U4.L_EN'),('U1.GPIO17','U4.RPWM'),('U1.GPIO12','U4.LPWM'),
 ('U8.GPIO2_DC','DS1.DC'),('U8.GPIO13_MOSI','DS1.SDA_MOSI'),('U8.GPIO15_CS','DS1.CS'),('U8.GPIO14_SCLK','DS1.SCL_SCLK'),('U8.3V3','DS1.RES'),
 ('U1.GPIO10','M3.PWM'),('U1.GPIO13','M4.PWM'),('U1.3V3','U6.VCC'),('U2.RF_UFL','AE1.RF')]:
 connect(a,b,'Endpoint functions recorded in firmware/user wiring; physical connector contacts/genders still need survey')
connect('U1.GPIO2','U3.R_EN','Both left enables tied toGPIO2; physical tie location unverified')
connect('U3.R_EN','U3.L_EN','Design tie at driver; both enables onGPIO2 confirmed, actual tie location unverified',kind='SolderBridge')
for a,b in [('BT1.PLUS','SW1.FUNCTIONAL_IN'),('SW1.FUNCTIONAL_OUT','U5.SHUNT_IN'),('U5.SHUNT_OUT','F1.IN'),('F1.OUT','J6.INPUT')]:
 connect(a,b,'Jim November10 confirms switch -> INA -> fuse -> distribution chain; factory contact map unresolved',category='Power')
connect('J6.INPUT','J6.DRIVER_FEED','Logical distribution equivalence; actual copper/branch geometry unrecorded',kind='LogicalBus')
for ref in ['U3','U4']:connect('J6.DRIVER_FEED',ref+'.B_PLUS','VBATT driver feed confirmed; exact branch contact layout proposed',category='Power')
for ref,motor in [('U3','M1'),('U4','M2')]:
 for a,b in [('M_PLUS','LEAD_A'),('M_MINUS','LEAD_B')]:connect(ref+'.'+a,motor+'.'+b,('JimNov23: LEFT motor connection FRONT (+Y)' if motor=='M1' else 'JimNov23: RIGHT custom extended motor leads through power bay to BACK')+'; A/B descriptive, physical polarity/gauge/length/contact coordinates not surveyed',category='Power')
connect('J6.BUCK_FEED_TAP_TBD','U10.VIN_PLUS','Buck input onVBATT confirmed; takeoff relative to fuse/shunt not assigned',category='Power')
connect('U10.VOUT_5V','J6.REGULATED_5V','Buck-to5V supply reported; exact board/header contact and rating unknown')
connect('J6.REGULATED_5V','J6.SERVO_5V','Logical5V equivalence, actual distribution geometry unresolved',kind='LogicalBus')

# Every distribution outlet is a separate proposed contact, avoiding impossible stacked plugs.
for ref,terminal in [('U1','SUPPLY'),('U2','SUPPLY'),('U3','VCC'),('U4','VCC'),('U5','VCC')]:
 p=vport('PWR5.'+ref,'5V_REGULATED','PWR5','Bottom')
 connect('J6.REGULATED_5V',p,'Logical5V bus; outlet contact allocation PROPOSED',kind='LogicalBus')
 connect(p,ref+'.'+terminal,'5V feed reported; individual PDB outlet assignment PROPOSED')
for ref in ['M3','M4']:
 p=vport('PWR5.'+ref,'5V_REGULATED','PWR5','Bottom')
 connect('J6.SERVO_5V',p,'Logical5V servo bus; outlet allocation PROPOSED',kind='LogicalBus')
 connect(p,ref+'.VPLUS','Dedicated servo5V lead; custom mast length unmeasured')
connect('J6.REGULATED_5V','J1.V1','Custom accessory feed through lower mast window; connector view order recorded')
connect('J1.V1','J3.F11','Design feed tailF11 from prior plan; soldered-board actual contact unverified',kind='SolderBridge')
for socket,dest in [('B11','U7.VIN'),('C11','U8.5V'),('D11','DS1.VCC'),('E11','DS1.BLK')]:
 connect('J3.'+socket,dest,'Selected bank net confirmed; device-to-socket allocation PROPOSED for redesign')
for ref,bank in [('J2',['B4','C4','D4','E4','F4']),('J3',['B11','C11','D11','E11','F11']),('J4',['N10','O10','P10','Q10']),('J5',['S8','S9','S10','S11'])]:
 for a,b in zip(bank,bank[1:]):connect(ref+'.'+a,ref+'.'+b,'Bank commoning confirmed; exact solder bridge shape/design diameter not surveyed',kind='SolderBridge')

# Four-row commoned body buses with a one-empty-row buffer are recorded; row numbers are not.
for signal,num,bank,feed,pin in [('SDA','V4','J5','S8','GPIO8'),('SCL','V3','J4','Q10','GPIO9')]:
 net='I2C_'+signal;bus='BB_'+signal
 for i in range(1,5):vport(bus+'.ROW'+str(i),net,bus,'Top')
 for i in range(1,4):connect(bus+'.ROW'+str(i),bus+'.ROW'+str(i+1),'Four commoned rows confirmed; row numbering/positions PROPOSED',kind='SolderBridge')
 for row,dest in [(1,'U1.'+pin),(2,'U5.'+signal),(3,'U6.'+signal),(4,'J1.'+num)]:
  connect(bus+'.ROW'+str(row),dest,'Shared I2C function confirmed; body row/contact assignment PROPOSED')
 connect('J1.'+num,bank+'.'+feed,'Design feed tail from prior plan; actual solder contact unverified',kind='SolderBridge')
 connect(bank+'.'+('S9' if signal=='SDA' else 'N10'),'U7.'+('SDA_DT' if signal=='SDA' else 'SCL_CR'),'LiDAR I2C function confirmed; selected PDB socket PROPOSED')

connect('U5.BUS_SENSE','J7.VBATT','Jim reports ferrules toVBATT-header monitoring jumpers; exact tap/cavity unlocated')['end_a_type']='Ferrule'
connect('U5.SENSE_RETURN','J7.GND','Jim reports ferrule/jumper monitoring ground')['end_a_type']='Ferrule'
for ref,pin in [('J8','P_MINUS'),('U10','VIN_RETURN'),('U10','VOUT_RETURN'),('U1','GND'),('U2','GND'),('U3','GND'),('U3','B_MINUS'),('U4','GND'),('U4','B_MINUS'),('U5','GND'),('U6','GND'),('J7','GND'),('M3','GND'),('M4','GND')]:
 key=ref+'_'+pin;p=vport('RETURN.'+key,'GND','RETURN','Bottom')
 connect('J6.GND',p,'Logical common ground; physical distribution contact PROPOSED',kind='LogicalBus')
 connect(p,ref+'.'+pin,'Common GND confirmed; branch allocation/return routing PROPOSED',category='Power' if pin in ['MINUS','P_MINUS','B_MINUS','VIN_RETURN','VOUT_RETURN'] else None)
connect('J6.GND','J1.V2','Mast custom ground through lower window; exact wire dimensions unknown')
connect('J1.V2','J2.F4','Design feed tailF4 from prior plan; actual solder contact unverified',kind='SolderBridge')
for socket,dest in [('B4','U7.GND'),('C4','U8.GND'),('D4','DS1.GND')]:connect('J2.'+socket,dest,'Common GND bank confirmed; device socket allocation PROPOSED')

# Rev6 charging cassette wiring (Claude 2026-11-30). Lengths unmeasured; routes up through the lid windows / inner slits.
E6='Rev6 2026-11-30 charging cassette design; contacts per BMS/charger listing, lengths and gauges unmeasured'
connect('BT1.MINUS','J8.B_MINUS',E6+': holder negative to the cassette XT30',category='Power')
connect('J8.B_MINUS','U11.B_MINUS',E6+': XT30 to BMS B-',category='Power')
connect('U11.P_MINUS','J8.P_MINUS',E6+': BMS P- back out through the XT30',category='Power')
connect('U11.B_MINUS','U11.B0_0V','BMS board copper: B- and the 0V balance pad are one node',kind='LogicalBus')
for tap,bal,pad in [('MINUS','BAL0','B0_0V'),('TAP_4V2','BAL1','B1_4V2'),('TAP_8V4','BAL2','B2_8V4'),('TAP_12V6','BAL3','B3_12V6'),('PLUS','BAL4','B4_16V8')]:
 connect('BT1.'+tap,'J9.'+bal,E6+': balance lead soldered to the holder link',category='Power')
 connect('J9.'+bal,'U11.'+pad,E6+': balance lead to the BMS pad',category='Power')
connect('U12.OUT_PLUS','U11.B4_16V8',E6+': charger OUT+ soldered at the BMS 16.8 V pad (= pack +)',category='Power')
connect('U12.OUT_MINUS','U11.P_MINUS',E6+': charger OUT- to BMS P- so the charge passes through the BMS',category='Power')

# Every non-isolated source terminal must be covered. Fill only explicit same-net design gaps.
by_net={}
for key,p in ports.items():by_net.setdefault(p['net'],[]).append(key)
for net,nodes in by_net.items():
 if net.startswith('OPEN_'):continue
 parent={n:n for n in nodes}
 def find(n):
  while parent[n]!=n:parent[n]=parent[parent[n]];n=parent[n]
  return n
 for edge in edges:
  if edge['net']==net:parent[find(edge['from_port'])]=find(edge['to_port'])
 groups={}
 for n in nodes:groups.setdefault(find(n),[]).append(n)
 reps=list(groups)
 for x,y in zip(reps,reps[1:]):connect(x,y,'PROPOSED same-net physical realization; installed branch not traced')

data=dict(schema_version=1,date='2026-11-30',frame=r['frame'],components=r['components'],virtual_components=list(virtual_components.values()),ports=ports,connections=edges,stock_catalog=r['stock_catalog'],decks=decks,
 installed_updates={'neck':'step13 stronger neck FITTED per JimNov23','rotor_ring':'M2 nut rotor and split ring FITTED per JimNov23','dupont_end_types':'mixture; no per-wire gender assignments provided','long_use':'220mm only top/bottom deck;117mm other body Dupont leads; mast custom'},
 scope='Complete design electrical graph, not a fully surveyed as-built physical harness. Proposed branch/contact allocations and nominal envelopes remain explicit.')
(O/'wiring-design.json').write_text(json.dumps(data,indent=2)+'\n')
(O/'connections.json').write_text(json.dumps(r,indent=2)+'\n')
print('Plan:',len(ports),'ports including virtual junctions;',len(edges),'connections;',sum(e['kind']=='LogicalBus' for e in edges),'logical bus equivalences')
