// Re-runs the existing Interface v1 browser suites against the C6 control page
// (gateway/src/ControlPage.h) instead of shared/FieldPage.h. Fixtures only; no
// hardware. Screenshots go to <out>, never over the original evidence files.
// Usage: node run_parity.cjs <out-folder> [--original]   (env CONTROL_PAGE=<repo-relative page> to test another copy)  (--original: unchanged FieldPage.h, e.g. after /dev edits)
const fs=require('fs'),path=require('path'),{spawnSync}=require('child_process');
const root=path.resolve(__dirname,'..','..'),out=path.resolve(process.argv[2]||path.join(__dirname,'out')),original=process.argv.includes('--original');
fs.mkdirSync(out,{recursive:true});
const suites=['test_interface_v1','test_link_ui','test_camera_status_ui','test_mast_positions_ui','test_spotlight_ui'];
let failed=0;
for(const name of suites){
 let src=fs.readFileSync(path.join(root,'tools',name+'.cjs'),'utf8');
 const before=src;
 src=src.split("path.resolve(__dirname,'..')").join(JSON.stringify(root));
 if(!original)src=src.split("'shared/FieldPage.h'").join(JSON.stringify(process.env.CONTROL_PAGE||'gateway/src/ControlPage.h'));
 src=src.split("path.join(root,'diagnostics/").join('path.join('+JSON.stringify(out)+",'"+name+'-');
 if(src===before||(!original&&!src.includes(process.env.CONTROL_PAGE||'ControlPage.h'))){console.log(name+': could not retarget');failed++;continue;}
 // Intentional ControlPage differences since gateway-2.4.22 ("manual controls", Jim 2026-11-20):
 // hiding the page sends mast off only when it holds the mast session.
 const adjustments={test_spotlight_ui:[["assert(mastPosts>=1,'hidden page also sends mast off as before');","assert.equal(mastPosts,0,'2.4.22: no mast off from a page that holds no mast session');"]]};
 if(!original)for(const [from,to] of adjustments[name]||[]){if(!src.includes(from)){console.log(name+': expected assertion not found, update run_parity.cjs');failed++;continue;}src=src.split(from).join(to);}
 const file=path.join(out,name+'.control.cjs');fs.writeFileSync(file,src);
 const r=spawnSync(process.execPath,[file],{encoding:'utf8',env:process.env});
 const ok=r.status===0&&!/Error|AssertionError/.test(r.stderr);
 console.log((ok?'PASS ':'FAIL ')+name+'\n  '+(r.stdout.trim()||'')+(ok?'':'\n'+r.stderr.trim().split('\n').slice(0,12).join('\n')));
 if(!ok)failed++;
}
process.exitCode=failed?1:0;console.log(failed?failed+' suite(s) failed':'All suites passed'+(original?' (original FieldPage.h)':' against ControlPage.h')+'');
