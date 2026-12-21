from layout import *
import struct
meta=json.loads((root/'Records/plates.json').read_text())
notes=[
'Check deck holes, key fit, sliding lip and wing nut before moving on.',
'Two identical clamps per run. Inspect the 31.4 mm solder-tail bridge for sag.',
'Try one frame with both clamps and a real driver before making the other side.',
'Rails down. Check the 20.4 mm mast socket bridge and clear the keyways.',
'Floor down. Test one side on the spine first. Turn the second tub 180° for the right side.',
'Outside faces down. Use the same print on both sides.',
'Slide lids and both end panels. Check the screw recesses and the center seam.',
'Flat face down. Fit the washer and M3 wing nut after engaging the front tabs.',
'Keep the four sensor light paths and the small sliding board slots open.',
'Install the power tray first, then the distribution board.',
'Encoder mounts and slotted plugs. Verify one unglued plug fit first.',
'Mount lock and V shoe before fitting the neck.',
'Upright tube. Check brim clearance and keep the windows clear.',
'Support the servo pad, arm, ribs and flange. Keep the wire gutter accessible.',
'Support the overhanging deck. Keep the central hub path clear.',
'Check axle fit and the yoke bridges. Keep bearings and screw seats clear.',
'Use one set of alignment tools for both wheels.',
'Only if required after checking actual encoder spacing.']
def projection(path):
    # Orthographic projections from the delivered STL facets.
    buf=path.read_bytes()
    ct=struct.unpack_from('<I',buf,80)[0]
    assert len(buf)==84+50*ct
    triangles=np.ndarray((ct,3,3),dtype='<f4',buffer=buf,offset=96,strides=(50,12,4)).astype(float)
    a,b,c=triangles.transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    lines=[]
    for corners in triangles[normals[:,2]>1e-8]:
        pts=corners[:,:2].copy();pts[:,1]=220-pts[:,1]
        lines.append('M%.2f %.2fL%.2f %.2f %.2f %.2fZ'%tuple(pts.flatten()))
    return '<svg viewBox="0 0 220 220" aria-label="Plate top view"><rect width="220" height="220" fill="url(#grid)"/><path fill="currentColor" d="'+''.join(lines)+'"/></svg>'
html="""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Gladiator A2 · Print checklist</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1140px;padding:26px 4%;color:#24312b;background:#f2f3ec;font:16px/1.45 system-ui}header{background:#1d332c;padding:22px 28px;color:white;border-radius:12px}h1{font-size:30px;margin:0}header a{color:#fff}header b{color:#ffbc72}header p{margin:10px 0}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(285px,100%),1fr));gap:14px;margin-top:18px}article{display:flex;flex-direction:column;border:1px solid #cbd3c6;border-radius:10px;break-inside:avoid;padding:14px 16px;background:white}article svg{width:100%;max-height:160px;color:#426857}article h3{font-size:17px;margin:0 0 10px}article p{font-size:14px;margin:8px 0}article small{font-size:13px;color:#515f55}article footer{margin-top:auto;padding-top:12px;border-top:1px solid #ddd;display:flex;gap:14px}input{width:17px;height:17px;accent-color:#246655;vertical-align:text-bottom}label{font-size:14px;cursor:pointer}article.done{background:#e2efdf}a{color:inherit}h2{margin-bottom:0;font-size:21px}
@media print{body{padding:0;background:white}h2{break-after:avoid}section{display:block}article{display:inline-flex;width:48%;margin:1%;vertical-align:top;min-height:270px}article svg{max-height:110px}header,header a,header b{background:white;color:black}}
</style><svg width="0" height="0" style="position:absolute"><defs><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M0 20V0H20" fill="none" stroke="#bdc9bf" stroke-width=".9"/></pattern></defs></svg>
<header><h1>Gladiator A2 · M3</h1><p>220 × 220 mm bed &nbsp; / &nbsp; 38 installed parts &nbsp; / &nbsp; <b id="counter">Print checklist</b></p>
<p>Start with 00. Try 01 and 02 once before repeating them. Only 01, 02 and 04 need two runs. The last shim is optional.</p>
<a href="START_HERE.md">Build guide</a> &nbsp; · &nbsp; <a href="Hardware.csv">Hardware</a> &nbsp; · &nbsp; <a href="Reference/Battery.png">Wing nut</a></header>"""
for i,p in enumerate(meta):
    if i in (0,3,11,16):
        if i:html+='</section>'
        html+='<h2>'+{0:'Start with the fit checks',3:'Body and electronics',11:'Mast and tilt',16:'Setup tools'}[i]+'</h2><section>'
    title=p['name'].split('/')[1].replace('_print_twice','').replace('_',' ')
    parts=collections.Counter(q['part'].replace('_',' ') for q in p['pieces'])
    desc=' · '.join((str(q)+' × ' if q>1 else '')+k for k,q in parts.items())
    filename=p['name']+'.stl'
    html+='<article><h3><a href="'+filename+'">'+title+'</a></h3>'+projection(root/filename)+'<small>'+desc+'</small><p>'+notes[i]+'</p><footer>'
    for k in range(p['qty']):
        html+='<label><input type="checkbox" id="p%d-%d" %s> %s</label>'%(i,k,'data-optional' if i==17 else '', ('Optional' if i==17 else 'Run '+str(k+1) if p['qty']>1 else 'Done'))
    html+='</footer></article>'
html+="""</section><script>
const boxes=[...document.querySelectorAll('input')], required=boxes.filter(b=>!b.hasAttribute('data-optional'));
function refresh(){document.getElementById('counter').textContent=required.filter(b=>b.checked).length+' of '+required.length+' runs complete';document.querySelectorAll('article').forEach(a=>a.classList.toggle('done',!a.querySelector('input:not(:checked)')))}
for(let b of boxes){let key='GladiatorA2-M3-20261220-'+b.id;try{b.checked=localStorage.getItem(key)==='1'}catch{}b.onchange=()=>{try{localStorage.setItem(key,b.checked?'1':'0')}catch{}refresh()}}
refresh()</script></html>"""
(root/'Checklist.html').write_text(html)
# Group duplicate fastener rows by function and host.
hardware()
rows=list(csv.reader((root/'Joint_list.csv').open()))
sums={}
for a,b,c,d,e,f,g in rows[1:]:
    key=(a,b,c,e,f);v=sums.setdefault(key,[0,0]);v[0]+=int(d);v[1]+=int(g)
tab('Joint_list.csv',[rows[0]]+[[a,b,c,v[0],e,f,v[1]] for (a,b,c,e,f),v in sums.items()])
print('guide',len(html),html.count('<article>'),html.count('type="checkbox"'))
