// One-miss poll tolerance of the C6 control page. Fixtures only; no hardware.
// Jim, 2026-11-20: "tolerate one miss". One failed /api/field or /api/mast poll is
// ridden through; two in a row end the session exactly as before; commands stay strict.
const fs=require('fs'),path=require('path'),assert=require('assert');
const {chromium}=require(process.env.GLADIATOR_NODE_MODULES+'/playwright');
const root=path.resolve(__dirname,'..','..');
const html=fs.readFileSync(path.join(root,'gateway/src/ControlPage.h'),'utf8').split('R"HTML(')[1].split(')HTML"')[0];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.GLADIATOR_CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[],commands=[],mastPosts=[];page.on('pageerror',e=>errors.push(e.message));
  let epoch=7,armed=false,client=0,last=0,failField=0,failMast=0,failControl=0;const key='k'.repeat(32),now=()=>Date.now()%10000000;
  const m={fresh:true,enabled:false,calibrated:true,positionsReady:false,controlMode:'angles',safe:true,testActive:false,owner:0,session:0,sequence:0,commandedPanDeg:0,commandedTiltDeg:0,panMinDeg:-9,panMaxDeg:7,tiltMinDeg:-1.5,tiltMaxDeg:2};
  const controller=()=>{if(armed&&now()-last>350){armed=false;client=0;++epoch;}return {s3Ms:now(),epoch,client,armed,state:armed?'ARMED':'SAFE',battery:'OK',power:25};};
  await page.route('http://gladiator.test/**',async route=>{
   const req=route.request(),u=new URL(req.url());let body='{}',status=200;
   if(u.pathname==='/')return route.fulfill({contentType:'text/html',body:html});
   if(u.pathname==='/api/field'){if(failField>0){failField--;return route.abort('timedout');}
    body=JSON.stringify({requiresKey:true,connected:true,interface:'C6 field · UART to S3',transport:'UART',telemetryAgeMs:6,powerValid:true,volts:15.8,controller:controller(),sensors:{}});}
   else if(u.pathname==='/api/control'){const c=req.postDataJSON();if(failControl>0){failControl--;return route.abort('failed');}
    commands.push(c);if(c.epoch===epoch){if(c.operation===1&&!armed){armed=true;client=c.client;}if(c.operation===0){armed=false;client=0;++epoch;}last=now();}body='{"queued":true}';}
   else if(u.pathname==='/api/mast'){
    if(req.method()==='POST'){const c=req.postDataJSON();mastPosts.push(c);if(c.operation===7){m.enabled=true;m.owner=c.session;m.session=55;}else if(c.operation===0){m.enabled=false;m.owner=0;m.session=0;}else m.sequence=c.sequence;}
    else if(failMast>0){failMast--;return route.fulfill({status:502,body:'gateway busy'});}
    body=JSON.stringify(m);}
   else if(u.pathname==='/api/visual')body=JSON.stringify({schema:1,mode:'ready',cameraIp:'',streamUrl:''});
   else if(u.pathname==='/api/camera/light')body='{"level":0}';
   await route.fulfill({status,contentType:'application/json',body});
  });
  const reply=()=>page.textContent('#reply');
  await page.goto('http://gladiator.test/');await page.waitForFunction(()=>document.querySelector('#state').textContent==='SAFE');
  await page.locator('#keyBox summary').click();await page.locator('#key').fill(key);await page.locator('#keyBox summary').click();
  await page.click('#arm');await page.waitForFunction(()=>document.querySelector('#reply').textContent.startsWith('Armed'));
  // Drive: hold forward, drop ONE field poll -> still armed and still driving.
  await page.keyboard.down('KeyW');await sleep(250);
  failField=1;await sleep(900);
  assert.equal(failField,0,'fixture dropped one poll');
  assert(!/(Connection lost|stale)/.test(await reply()),'one missed field poll does not end the session: '+await reply());
  assert(await page.locator('[data-drive=f].held').count()===1,'still holding forward');
  const after=commands.length;await sleep(300);assert(commands.slice(after).some(c=>c.deadman===1&&c.left===25),'deadman renewals continue after the miss');
  assert.equal(await page.getAttribute('#linkChip','data-ok'),'yes','link light back to green after recovery');
  await page.keyboard.up('KeyW');await sleep(150);
  // Drive: TWO consecutive misses -> session ends exactly as before.
  failField=2;await page.waitForFunction(()=>document.querySelector('#reply').textContent.includes('Connection lost'),null,{timeout:3000});
  assert(await page.isDisabled('[data-drive=f]'),'drive controls disabled after two misses');
  // Commands stay strict: one failed command ends the session.
  await page.waitForFunction(()=>!document.querySelector('#arm').disabled);await page.click('#arm');
  await page.waitForFunction(()=>document.querySelector('#reply').textContent.startsWith('Armed'));
  failControl=1;await page.keyboard.down('KeyW');
  await page.waitForFunction(()=>document.querySelector('#reply').textContent.includes('Control interrupted'),null,{timeout:3000});await page.keyboard.up('KeyW');
  // Mast: arm, drop ONE mast poll -> mast session kept; TWO -> 'Mast connection lost'.
  await page.check('#enableConfirm');await page.click('#mastEnable');await page.waitForFunction(()=>!document.querySelector('[data-aim=right]').disabled);
  failMast=1;await sleep(700);assert.equal(failMast,0);
  assert(!(await page.textContent('#mastReply')).includes('connection lost'),'one missed mast poll keeps the mast session');
  assert(!(await page.isDisabled('[data-aim=right]')),'aim controls still live');
  failMast=2;await page.waitForFunction(()=>document.querySelector('#mastReply').textContent.includes('connection lost'),null,{timeout:3000});
  assert(await page.isDisabled('[data-aim=right]'),'two missed mast polls end the mast session');
  assert.deepEqual(errors,[]);
  console.log('Poll tolerance passed: one missed field poll rides through (deadman renewals continue, link light recovers), two disarm; failed command still strict; one missed mast poll keeps the session, two end it.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
