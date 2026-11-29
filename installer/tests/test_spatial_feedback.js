const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync(require('path').join(__dirname,'../../src/web/app.js'),'utf8');const c={};vm.createContext(c);vm.runInContext(source.split('\n').find(s=>s.startsWith('function nextAreaState(')),c);
const a={at:100,locked:true,started:false};assert.strictEqual(c.nextAreaState(a,{fresh:true,observed_at:200,working_status:'Standby',server_time:200}),a);
const s={command_feedback:{action:'area_clean',dispatched_at:100,phase:'running_reported'}};const running=c.nextAreaState(a,s);assert(running.started&&running.locked);
s.command_feedback.phase='ended_unconfirmed';const ended=c.nextAreaState(running,s);assert(!ended.locked&&ended.phase==='ended_unconfirmed');assert.strictEqual(c.nextAreaState(ended,s),ended);
s.command_feedback.phase='completion_reported';assert.equal(c.nextAreaState(running,s).phase,'completion_reported');
console.log('Area UI: cache/timeout never silently completes; explicit outcomes retained PASS');

// A later command replaces the single feedback slot. Its terminal report must
// release the abandoned area lock, without claiming that area completed.
for(const phase of ['interrupted','unconfirmed_timeout','error_reported','completion_reported']){
 const result=c.nextAreaState(a,{command_feedback:{action:'dock',dispatched_at:101,phase}});
 assert(!result.locked&&result.phase==='superseded_unconfirmed');
}
for(const feedback of [{action:'dock',dispatched_at:99,phase:'interrupted'},{action:'dock',dispatched_at:100,phase:'interrupted'},{action:'dock',dispatched_at:101,phase:'dispatched'},{action:'dock',phase:'interrupted'}])assert.strictEqual(c.nextAreaState(a,{command_feedback:feedback}),a);
