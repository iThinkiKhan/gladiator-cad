// Manual / Assisted / Precision selector of the C6 control page. Fixtures only; no hardware.
// Usage: node test_drive_modes.cjs <out-folder> [still.jpg used as a fake video frame]
const fs=require('fs'),path=require('path'),assert=require('assert');
const {chromium}=require(process.env.GLADIATOR_NODE_MODULES+'/playwright');
const root=path.resolve(__dirname,'..','..'),out=path.resolve(process.argv[2]||path.join(__dirname,'out'));fs.mkdirSync(out,{recursive:true});
const still=process.argv[3]&&fs.existsSync(process.argv[3])?fs.readFileSync(process.argv[3]):null;
const html=fs.readFileSync(path.join(root,'gateway/src/ControlPage.h'),'utf8').split('R"HTML(')[1].split(')HTML"')[0];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.GLADIATOR_CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[],commands=[];page.on('pageerror',e=>errors.push(e.message));
  let epoch=7,armed=false,client=0,last=0,assist=null;const key='k'.repeat(32),now=()=>Date.now()%10000000;
  const meta={health:'OK',ageMs:12,rateHz:20,hasSample:true};
  const controller=()=>{if(armed&&now()-last>350){armed=false;client=0;++epoch;}const driving=armed&&commands.length&&commands.at(-1).deadman===1;return {s3Ms:now(),epoch,client,armed,state:driving?'DRIVE':armed?'ARMED':'SAFE',battery:'OK',power:25};};
  await page.route('http://gladiator.test/**',async route=>{
   const req=route.request(),u=new URL(req.url());let body='{}',type='application/json',status=200;
   if(u.pathname==='/')return route.fulfill({contentType:'text/html',body:html});
   if(u.pathname==='/stream')return still?route.fulfill({contentType:'image/jpeg',body:still}):route.fulfill({status:404,body:''});
   if(u.pathname==='/api/field')body=JSON.stringify({requiresKey:true,connected:true,interface:'C6 field · UART to S3',transport:'UART',telemetryAgeMs:6,powerValid:true,volts:15.84,controller:controller(),sensors:{...(assist?{assist}:{}),power:{meta},imu:{meta,derived:{valid:true,headingValid:true,yawDeg:63}},tofFront:{meta,derived:{valid:true,nearestMm:1240}},presence:{meta:{...meta,health:'OFFLINE'}}}});
   else if(u.pathname==='/api/control'){const c=req.postDataJSON();if(req.headers()['x-gladiator-key']!==key){status=401;body='key';}else{commands.push(c);if(c.epoch===epoch){if(c.operation===1&&!armed){armed=true;client=c.client;}if(c.operation===0){armed=false;client=0;++epoch;}last=now();}body='{"queued":true}';}}
   else if(u.pathname==='/api/visual')body=JSON.stringify({schema:1,mode:'ready',cameraIp:'192.168.8.2',streamUrl:'http://gladiator.test/stream'});
   else if(u.pathname==='/api/camera/status')body=JSON.stringify({cameraReady:true,streaming:false,rssi:-41});
   else if(u.pathname==='/api/camera/light')body='{"level":0}';
   else if(u.pathname==='/api/mast')body=JSON.stringify({fresh:true,enabled:false,calibrated:false,positionsReady:true,controlMode:'saved-positions',safe:true,testActive:false,owner:0,session:0,sequence:0,commandedPanUs:1500,commandedTiltUs:1450,positionProfile:{setupRevision:14}});
   await route.fulfill({status,contentType:type,body});
  });
  const drive=()=>commands.filter(c=>c.operation===2),hidden=id=>page.evaluate(i=>document.getElementById(i).hidden,id);
  await page.goto('http://gladiator.test/');await page.waitForFunction(()=>document.querySelector('#state').textContent==='SAFE');
  assert(await hidden('modeRow'),'no mode selector until the robot reports drive modes');
  assist={active:false,mode:0,headingOk:true,holding:false,turnControl:false,tiltLimited:false,limit:100,tiltDeg:1,headingErrorDeg:0,yawRate:0,correction:0};
  await page.waitForFunction(()=>!document.querySelector('#modeRow').hidden);
  assert.equal(await page.locator('#modeSeg .on').textContent(),'Manual','starts in Manual');
  await page.locator('#keyBox summary').click();await page.locator('#key').fill(key);await page.locator('#keyBox summary').click();
  await page.click('#arm');await page.waitForFunction(()=>document.querySelector('#reply').textContent.startsWith('Armed'));
  await page.keyboard.down('KeyW');await sleep(200);await page.keyboard.up('KeyW');await sleep(150);
  assert(drive().length&&commands.every(c=>!('mode' in c)),'Manual sends no mode field');
  await page.click('[data-mode="1"]');const n=commands.length;
  await page.keyboard.down('KeyW');await sleep(200);
  assert(await page.locator('[data-mode="2"]').isDisabled(),'mode is locked while driving');
  assist={...assist,active:true,mode:1,holding:true};await page.waitForFunction(()=>document.querySelector('#assistText').textContent==='Holding heading');
  await page.screenshot({path:path.join(out,'control-modes-assisted.png')});
  assert(commands.slice(n).some(c=>c.deadman===1&&c.mode===1),'Assisted reaches the robot');
  await page.keyboard.up('KeyW');await sleep(150);assist={...assist,active:false,holding:false};
  await page.click('[data-mode="2"]');const m=commands.length;await page.keyboard.down('KeyW');await sleep(200);await page.keyboard.up('KeyW');
  assert(commands.slice(m).some(c=>c.deadman===1&&c.mode===2),'Precision reaches the robot');
  await page.focus('#arm');await page.keyboard.press('Space');await sleep(200);
  const stop=commands.filter(c=>c.operation===0).at(-1);assert(stop&&!('mode' in stop),'Stop never carries a mode');
  assist=null;await page.waitForFunction(()=>document.querySelector('#modeRow').hidden);await sleep(200);
  assist={active:false,mode:0,headingOk:true,tiltDeg:0,limit:100};await page.waitForFunction(()=>!document.querySelector('#modeRow').hidden);
  assert.equal(await page.locator('#modeSeg .on').textContent(),'Manual','losing the mode report returns the page to Manual');
  await page.setViewportSize({width:390,height:844});await sleep(200);await page.screenshot({path:path.join(out,'control-modes-phone.png'),fullPage:true});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,'no sideways scroll on a phone');
  assert.deepEqual(errors,[]);console.log('Drive modes passed: hidden without robot support, Manual sends no mode, locked while driving, Assisted and Precision sent, Stop never carries one, falls back to Manual.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
