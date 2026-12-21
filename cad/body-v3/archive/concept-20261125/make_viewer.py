"""Self-contained 3D viewer for the Gladiator V3 experimental model: meshes from mesh_export.py, packed and gzipped into the page.
three.js comes from a CDN, so the page needs internet; the model itself is inside the file."""
import base64, gzip, json, struct, sys
import numpy as np

src_json, src_bin, out = sys.argv[1], sys.argv[2], sys.argv[3]
objs = json.load(open(src_json))
raw = open(src_bin, "rb").read()
Q = 50.0  # int16 positions at 0.02 mm
blob = bytearray()
index = []
for o in objs:
    if o["t"] == "harness":
        index.append(dict(n=o["n"], l=o["l"], t="harness", pts=o["pts"]))
        continue
    p0, npts = o["p"]
    i0, ntri = o["i"]
    P = np.frombuffer(raw, dtype="<f4", count=npts * 3, offset=p0)
    I = np.frombuffer(raw, dtype="<u4", count=ntri * 3, offset=i0)
    q = np.round(P * Q).astype("<i2")
    while len(blob) % 4:
        blob += b"\0"
    po = len(blob)
    blob += q.tobytes()
    while len(blob) % 4:
        blob += b"\0"
    io = len(blob)
    wide = npts > 65535
    blob += I.astype("<u4" if wide else "<u2").tobytes()
    index.append(dict(n=o["n"], l=o["l"], t=o["t"], po=po, np=npts, io=io, ni=ntri * 3, w=int(wide)))
gz = gzip.compress(bytes(blob), 9)
b64 = base64.b64encode(gz).decode()

LEGEND = [
    ("Hub_", "#ed8c21", "Sensor hub: C6 + BNO08x soldered (replaces the breadboard)"),
    ("Pod_|Speaker|Amp_|Fuse_", "#7d5ac8", "Rear pod: speaker, amp, fuse, rear ultrasonic"),
    ("Cassette_", "#5c9e8c", "Charging cassette v2: BMS tray + charger fin, USB-C port forward"),
    ("ThirdDeck_", "#298aa6", "THIRD DECK on the driver-board top standoffs; keys the neck against twisting"),
    ("Ultrasonic_", "#1a99bf", "ONE ultrasonic per end: front on the third deck (12°), rear on the pod (30°)"),
    ("Beam_", "#33bfe6", "Ultrasonic beam (±15°) and the floor spot it sees"),
    ("Need_", "#e04040", "Floor ahead of each track it would need to see"),
    ("Keepout_", "#f29a1a", "Keep clear: USB-C charging plug path"),
    ("Encoder_", "#d92626", "Encoders: longest that fits at each motor's inner end (model needed)"),
    ("Liftoff_", "#d93399", "Lift-off connector strip"),
    ("Harness_", "#6b6b6b", "One cable per device (schematic routes)"),
    ("Cover_|Spare_", "#26b340", "Cover screws (middle insert), spare rear inserts"),
]
rows = "".join(
    f'<label><input type="checkbox" data-k="{k}" checked><i style="background:{c}"></i>{t}</label>' for k, c, t in LEGEND)
html = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Gladiator V3 experimental - 3D</title>
<style>
html,body{margin:0;height:100%;font:14px/1.4 system-ui,"Segoe UI",sans-serif;background:#f3f2ef;color:#1d1d1b;overflow:hidden}
#c{position:fixed;inset:0;width:100%;height:100%}
#p{position:fixed;left:12px;top:12px;max-width:390px;background:rgba(255,255,255,.94);border:1px solid #ddd;border-radius:8px;padding:12px 14px}
#p h1{font-size:16px;margin:0 0 2px}#p p{margin:0 0 8px;color:#666;font-size:12px}
#p label{display:flex;align-items:center;gap:7px;margin:3px 0;cursor:pointer}
#p i{display:inline-block;width:12px;height:12px;border-radius:3px;flex:none}
#p hr{border:0;border-top:1px solid #e3e3e3;margin:8px 0}
#p .row{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
#p button{font:inherit;font-size:12px;padding:4px 9px;border:1px solid #ccc;border-radius:6px;background:#fff;cursor:pointer}
#tip{position:fixed;pointer-events:none;background:#1d1d1b;color:#fff;font-size:12px;padding:3px 7px;border-radius:4px;display:none}
#msg{position:fixed;right:12px;bottom:10px;color:#777;font-size:12px}
</style></head><body><canvas id="c"></canvas>
<div id="p"><h1>Gladiator V3 experimental</h1>
<p>DRAFT on assembly rev6 (charging cassette v2, step 13 neck, camera v4), 4 Dec 2026 (unified V3 concept: third deck). Coloured = new, grey = existing. Positions are concept, not measured; not for print.
Drag to orbit, right-drag to pan, wheel to zoom, hover for part names.</p>
""" + rows + r"""<hr>
<label><input type="checkbox" id="sh"><i style="background:#c83a3a"></i>Show the current shell (see-through)</label>
<label><input type="checkbox" id="wi"><i style="background:linear-gradient(90deg,#e08a1e,#2a62c9,#2b9b48)"></i>Show today's jumpers as modelled in rev6</label>
<label><input type="checkbox" id="hd"><i style="background:#8d9096"></i>Show the head</label>
<label><input type="checkbox" id="xr"><i style="background:#ddd"></i>X-ray the existing parts</label>
<div class="row"><button data-v="rl">Rear left</button><button data-v="fr">Front right</button><button data-v="back">Behind</button>
<button data-v="top">Top</button><button data-v="under">Below</button></div>
</div><div id="tip"></div><div id="msg">loading...</div>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from "three";
import {OrbitControls} from "three/addons/controls/OrbitControls.js";
const IDX=__IDX__, B64="__B64__", Q=__Q__;
const msg=document.getElementById("msg");
const cv=document.getElementById("c"),R=new THREE.WebGLRenderer({canvas:cv,antialias:true});
R.setPixelRatio(Math.min(devicePixelRatio,2));R.setClearColor(0xf3f2ef);
const S=new THREE.Scene(),C=new THREE.PerspectiveCamera(30,1,2,6000);
S.add(new THREE.HemisphereLight(0xffffff,0x9a9a9a,1.4));
const d1=new THREE.DirectionalLight(0xffffff,1.5);d1.position.set(300,500,400);S.add(d1);
const d2=new THREE.DirectionalLight(0xffffff,.55);d2.position.set(-400,-150,-300);S.add(d2);
const ctl=new OrbitControls(C,cv);ctl.enableDamping=true;
function size(){R.setSize(innerWidth,innerHeight,false);C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix()}
addEventListener("resize",size);size();
// FreeCAD frame (+X right, +Y front/mast, +Z up) -> three.js Y-up: (x, z, -y)
const W=(x,y,z)=>new THREE.Vector3(x,z,-y);
const NEWC=[[/^Hub_Board/,0xed8c21],[/^Hub_XIAO/,0x2a2a2e],[/^Hub_BNO/,0x8c1f8c],[/^Hub_JST/,0xf2f2ea],[/^Hub_Caps/,0x2640bf],
 [/^Pod_Tray/,0xa08ae6],[/^Pod_Nuts/,0xbfbfbf],[/^Speaker/,0x4d3399],[/^Amp_/,0x1a7340],[/^Fuse_/,0x1f1f1f],
 [/^Pod_Fix/,0xbfbfbf],[/^Keepout_/,0xf29a1a],[/^ThirdDeck_Plate/,0x298aa6],[/^ThirdDeck_Stand/,0xede5cc],[/^ThirdDeck_/,0x4d4d4d],
 [/^Ultrasonic_.*bracket_M3/,0xbfbfbf],[/^Ultrasonic_.*bracket/,0x1a99bf],[/^Ultrasonic_.*PCB/,0x1a4da6],[/^Ultrasonic_.*Cans/,0xd0d2d6],
 [/^Beam_.*cone/,0x33bfe6],[/^Beam_.*footprint/,0x0d78b4],[/^Need_/,0xe04040],
 [/^Cassette_Tray/,0x5c9e8c],[/^Cassette_Lid/,0x8cc0b0],[/^Cassette_Washer/,0x5c9e8c],[/^Cassette_BMS/,0x2659b3],
 [/^Cassette_USB/,0x4d4d4d],[/^Cassette_/,0x262629],[/^Encoder_/,0xd92626],
 [/^Liftoff_Strip/,0xd93399],[/^Liftoff_JST/,0xf2f2ea],[/^Cover_/,0x26b340],[/^Spare_/,0xe0b020]];
const HC={Harness_Left_driver:0xf0f0f0,Harness_Right_driver:0xf0f0f0,Harness_Mast_trunk:0x33b34d,Harness_Strip_to_S3:0xd93399,
 Harness_Hub_to_S3:0xed8c21,Harness_Pod_audio:0x4d3399,Harness_Ultrasonic_front:0x1a99bf,Harness_Ultrasonic_rear:0x1a99bf,
 Harness_Encoder_front:0xd92626,Harness_Encoder_rear:0xd92626};
function wireCol(l){if(/GND|RETURN/.test(l))return 0x3a3a3a;if(/5V|VBAT|VIN|12V|BATT/.test(l))return 0xe0402a;if(/3V3/.test(l))return 0xe08a1e;
 if(/SCL/.test(l))return 0x2b9b48;if(/SDA/.test(l))return 0x2a62c9;return 0xa070d0}
const groups={new:[],body:[],head:[],shell:[],wire:[]};const pick=[];
async function load(){
  const bin=Uint8Array.from(atob(B64),c=>c.charCodeAt(0));
  const buf=await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  for(const o of IDX){
    let mesh;
    if(o.t==="harness"){
      const path=new THREE.CurvePath();const v=o.pts.map(p=>W(...p));
      for(let i=0;i<v.length-1;i++)path.add(new THREE.LineCurve3(v[i],v[i+1]));
      const g=new THREE.TubeGeometry(path,v.length*8,1.8,8,false);
      mesh=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:HC[o.n]??0x777777,roughness:.6}));
      o.t="new";
    }else{
      const q=new Int16Array(buf,o.po,o.np*3),pos=new Float32Array(o.np*3);
      for(let i=0;i<o.np;i++){const x=q[3*i]/Q,y=q[3*i+1]/Q,z=q[3*i+2]/Q;pos[3*i]=x;pos[3*i+1]=z;pos[3*i+2]=-y}
      const idx=o.w?new Uint32Array(buf,o.io,o.ni):new Uint16Array(buf,o.io,o.ni);
      const g=new THREE.BufferGeometry();g.setAttribute("position",new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(idx.slice(),1));
      g.computeVertexNormals();
      let col=0xb9bcc0,op={};
      if(o.t==="new"){for(const [re,c] of NEWC)if(re.test(o.n)){col=c;break}
        if(/^Beam_.*cone/.test(o.n))op={transparent:true,opacity:.28,depthWrite:false};
        if(/^Need_/.test(o.n))op={transparent:true,opacity:.6,depthWrite:false};
        if(/^Keepout_/.test(o.n))op={transparent:true,opacity:.3,depthWrite:false};}
      else if(o.t==="head")col=0x9da0a6;
      else if(o.t==="shell"){col=0xc83a3a;op={transparent:true,opacity:.22,depthWrite:false}}
      else if(o.t==="wire")col=wireCol(o.l);
      mesh=new THREE.Mesh(g,new THREE.MeshStandardMaterial(Object.assign({color:col,roughness:.75,metalness:0,side:THREE.DoubleSide,flatShading:o.t!=="wire"},op)));
      if(o.t!=="wire"&&o.t!=="shell"&&!/^(Beam_|Need_|Keepout_)/.test(o.n)){const e=new THREE.LineSegments(new THREE.EdgesGeometry(g,35),new THREE.LineBasicMaterial({color:o.t==="new"?0x222222:0x5d6066,transparent:true,opacity:o.t==="new"?.45:.3}));mesh.add(e)}
    }
    mesh.userData={n:o.n,l:o.l,t:o.t};groups[o.t].push(mesh);S.add(mesh);pick.push(mesh);
  }
  apply();const bb=new THREE.Box3();[...groups.new,...groups.body].forEach(m=>bb.expandByObject(m));
  bb.getCenter(ctr);rad=bb.getSize(new THREE.Vector3()).length()/2;view("rl");
  msg.textContent=IDX.length+" parts";
}
let ctr=new THREE.Vector3(),rad=150;
const $=id=>document.getElementById(id);
function apply(){
  groups.shell.forEach(m=>m.visible=$("sh").checked);groups.wire.forEach(m=>m.visible=$("wi").checked);
  groups.head.forEach(m=>m.visible=$("hd").checked);
  [...groups.body,...groups.head].forEach(m=>{m.material.transparent=$("xr").checked;m.material.opacity=$("xr").checked?.15:1;m.material.depthWrite=!$("xr").checked});
  document.querySelectorAll("[data-k]").forEach(cb=>{const re=new RegExp("^("+cb.dataset.k+")");groups.new.forEach(m=>{if(re.test(m.userData.n))m.visible=cb.checked})});
}
document.querySelectorAll("input").forEach(i=>i.onchange=apply);
function view(k){const d={rl:W(-1,-1.15,.8),fr:W(1,1.15,.8),back:W(-.35,-1,.3),top:W(0,-0.001,1),under:W(.7,1,-.55)}[k].normalize();
  C.position.copy(ctr).addScaledVector(d,rad*3.2);C.up.set(0,1,0);if(k==="top")C.up.copy(W(0,1,0));ctl.target.copy(ctr);C.lookAt(ctr);ctl.update()}
document.querySelectorAll("[data-v]").forEach(b=>b.onclick=()=>view(b.dataset.v));
const ray=new THREE.Raycaster(),mp=new THREE.Vector2(),tip=$("tip");
cv.addEventListener("pointermove",e=>{mp.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);ray.setFromCamera(mp,C);
  const h=ray.intersectObjects(pick.filter(m=>m.visible&&!(m.material.transparent&&m.material.opacity<.5)),false)[0];
  if(h){tip.style.display="block";tip.style.left=e.clientX+12+"px";tip.style.top=e.clientY+12+"px";
    tip.textContent=(h.object.userData.t==="new"?"NEW: ":"")+h.object.userData.l.replace(/_/g," ")}else tip.style.display="none"});
(function loop(){requestAnimationFrame(loop);ctl.update();R.render(S,C)})();
load().catch(e=>msg.textContent="Could not load the model: "+e);
</script></body></html>"""
page = html.replace("__IDX__", json.dumps(index, separators=(",", ":"))).replace("__Q__", str(Q)).replace("__B64__", b64)
open(out, "w", encoding="utf-8").write(page)
print(out, len(page) // 1000, "kB")
