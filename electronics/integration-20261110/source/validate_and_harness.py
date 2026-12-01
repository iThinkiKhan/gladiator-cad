import collections,json,xml.etree.ElementTree as E
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
reg=json.loads((OUT/'connections.json').read_text())
expected=collections.defaultdict(set)
for c in reg['components']:
 for p in c['pins']:expected[p['net']].add((c['ref'],p['pin']))
tree=E.parse(OUT/'netlist.xml')
actual={n.attrib['name'].lstrip('/'): {(p.attrib['ref'],p.attrib['pin']) for p in n.findall('node')} for n in tree.findall('.//nets/net')}
erc=json.loads((OUT/'erc.json').read_text());violations=[v for s in erc['sheets'] for v in s['violations']]
checks={'exact_netlist_membership':dict(expected)==actual,
 'no_erc_errors':not any(v['severity']=='error' for v in violations),
 'only_documented_open_terminal_warnings':all(v['type']=='isolated_pin_label' and all('OPEN_' in item['description'] for item in v['items']) for v in violations),
 'all_open_nets_stay_isolated':all(len(v)==1 for k,v in actual.items() if k.startswith('OPEN_')),
 'left_enables_tied':actual['LEFT_EN']=={('U1','GPIO2'),('U3','R_EN'),('U3','L_EN')},
 'right_enables_separate':actual['RIGHT_REN']=={('U1','GPIO16'),('U4','R_EN')} and actual['RIGHT_LEN']=={('U1','GPIO11'),('U4','L_EN')},
 'display_reset_is_cam_3v3':actual['3V3_CAM']=={('U8','3V3'),('DS1','RES')},
 'display_dc_corrected_gpio2':actual['TFT_DC']=={('U8','GPIO2_DC'),('DS1','DC')},
 'uart_crossed':actual['S3_TO_C6']=={('U1','GPIO4_TX'),('U2','GPIO17_RX')} and actual['C6_TO_S3']=={('U1','GPIO5_RX'),('U2','GPIO16_TX')},
 'no_battery_voltage_on_masthead':all(('J1',p) not in actual.get('VBATT_FUSED',set()) for p in ['V1','V2','V3','V4']),
 'radar_remains_unverified':all(len(actual['OPEN_RADAR_'+p])==1 for p in ['SDA','SCL','VCC','GND']),
 'battery_switch_series':actual['VBATT_RAW']=={('BT1','PLUS'),('SW1','FUNCTIONAL_IN')},
 'switch_ina_series':actual['VBATT_SWITCHED']=={('SW1','FUNCTIONAL_OUT'),('U5','SHUNT_IN')},
 'ina_fuse_series':actual['VBATT_MONITORED']=={('U5','SHUNT_OUT'),('F1','IN')},
 'fuse_before_distro_and_drivers':{('F1','OUT'),('J6','INPUT'),('U3','B_PLUS'),('U4','B_PLUS')}<=actual['VBATT_FUSED'],
 'buck5v_supplies_joined':{('U10','VOUT_5V'),('U1','SUPPLY'),('U2','SUPPLY'),('U5','VCC'),('M3','VPLUS'),('M4','VPLUS'),('J1','V1')}<=actual['5V_REGULATED'],
 'sense_tap_not_guessed':actual['VBATT_SENSE_HEADER_TAP_TBD']=={('U5','BUS_SENSE'),('J7','VBATT')},
 'buck_tap_not_guessed':actual['VBATT_BUCK_TAP_TBD']=={('J6','BUCK_FEED_TAP_TBD'),('U10','VIN_PLUS')}}
report={'passed':all(checks.values()),'checks':checks,'modules':len(reg['components']),'terminals':sum(len(v) for v in expected.values()),'nets':len(expected),'erc_errors':sum(v['severity']=='error' for v in violations),'erc_warnings':len(violations),'erc_warning_types':dict(collections.Counter(v['type'] for v in violations)),
 'qualification':f'{len(violations)} isolated-label warnings are retained for unresolved terminals. Passing logical connectivity checks is not electrical/physical acceptance.'}
(OUT/'electrical-validation.json').write_text(json.dumps(report,indent=2)+'\n')
harness={
 'metadata':{'title':'Gladiator V2 - logical masthead harness','description':'VIEW LABELS ONLY. No physical cavity map, length, gauge or bend radius. Black GND colour retained from plan; verify.'},
 'connectors':{
 'J_HEAD':{'type':'Jim view: connector down, LEFT to RIGHT','pins':['V1','V2','V3','V4'],'pinlabels':['5V','GND','SCL','SDA'],'notes':'Not manufacturer pin numbering; map mated contacts by continuity.'},
 'BODY_NETS':{'type':'Functional destinations, NOT one physical connector','pins':['5V','GND','SCL','SDA'],'pinlabels':['Main PDB masthead 5V','Common ground','Upper-deck SCL bus','Upper-deck SDA bus'],'notes':'Power: lower mast window. Signals: upper window. Exact lower connector polarity/holes unassigned.'}},
 'cables':{'W_MAST':{'wirecount':4,'colors':['YE','BK','GN','BU'],'notes':'Route through yoke/mast before lower terminations. No cut length or wire size assigned; movement/service slack unmeasured.'}},
 'connections':[[{'J_HEAD':['V1','V2','V3','V4']},{'W_MAST':[1,2,3,4]},{'BODY_NETS':['5V','GND','SCL','SDA']}]]}
(OUT/'Masthead_Harness.yml').write_text(json.dumps(harness,indent=2)+'\n')
print(json.dumps(report,indent=2))
if not report['passed']:raise SystemExit(1)
