const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../../src/web/app.js'),'utf8').split('const manualPad=')[1];
function element(){return {handlers:{},classList:{add(){},remove(){}},addEventListener(e,f){this.handlers[e]=f;},setPointerCapture(){}};}
const buttons=['forward','left','right','backward'].map(direction=>Object.assign(element(),{dataset:{drive:direction}}));
const stop=element(),note={},win=element(),doc=element(),calls=[],timers=new Map();let id=0,now=0,pendingStart=null,delayStart=false,failRenew=false;
doc.hidden=false;doc.querySelectorAll=()=>buttons;
const context={document:doc,window:win,app:{connected:true,page:'control'},$:id=>id==='manual-stop'?stop:note,performance:{now:()=>now},setTimeout:(f,ms)=>{timers.set(++id,{f,ms});return id;},clearTimeout:id=>timers.delete(id),api:async(url,options)=>{const action=url.split('/').pop(),body=JSON.parse(options.body);calls.push({action,body});if(action==='start'){if(delayStart)return new Promise(resolve=>pendingStart=resolve);return {session:'session'};}if(action==='renew'){if(failRenew)throw Error('expired');return {state:'awaiting_renewal'};}return {state:'ended',exit_code:0};}};
vm.runInNewContext('const manualPad='+source,context);
const flush=async()=>{for(let i=0;i<12;i++)await Promise.resolve();};
const down=()=>buttons[0].handlers.pointerdown({button:0,pointerId:1,preventDefault(){}});
(async()=>{
 delayStart=true;down();buttons[0].handlers.pointerup();pendingStart({session:'late'});await flush();assert.deepEqual(calls.map(x=>x.action),['start','stop']);assert.equal(timers.size,0);
 calls.length=0;delayStart=false;down();await flush();
 for(let i=0;i<80;i++){assert.equal(timers.size,1);const [key,timer]=timers.entries().next().value;timers.delete(key);now+=timer.ms;timer.f();await flush();}
 assert(now>=12000);const renewals=calls.filter(x=>x.action==='renew');assert.equal(renewals.length,81);renewals.forEach((c,i)=>assert.equal(c.body.sequence,i+1));
 buttons[0].handlers.pointerup();await flush();assert.equal(timers.size,0);assert.equal(calls.at(-1).action,'stop');
 for(const event of ['pointercancel','lostpointercapture','blur']){down();await flush();buttons[0].handlers[event]();await flush();assert.equal(calls.at(-1).action,'stop');assert.equal(timers.size,0);}
 down();await flush();win.handlers.pagehide();await flush();assert.equal(calls.at(-1).action,'stop');
 down();await flush();doc.hidden=true;doc.handlers.visibilitychange();await flush();doc.hidden=false;assert.equal(calls.at(-1).action,'stop');
 failRenew=true;down();await flush();assert.equal(calls.at(-1).action,'stop');assert.equal(timers.size,0);
 console.log('manual web UI PASS: long hold, release before start, cancellation, page exit, failed renewal');
})().catch(e=>{console.error(e);process.exitCode=1;});
