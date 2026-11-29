const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../../src/web/app.js'),'utf8');
const ids=['primary-command','pause-command','dock-command','clean-fan-power'];
const assignments=source.split('\n').filter(line=>ids.some(id=>line.trimStart().startsWith(`$('${id}').disabled=`))).join('\n');
assert.equal(assignments.split('\n').length,4);
const elements=Object.fromEntries(ids.map(id=>[id,{}]));
const ctx={app:{busy:false,connected:true},s:{capabilities:{basic_control:true}},$:id=>elements[id]};vm.createContext(ctx);
for(const status of ['Hibernating','AutoClean','PileCharging','BackCharging','unknown']){
 ctx.s.working_status=status;ctx.s.fresh=true;ctx.s.legacy_spatial=true;vm.runInContext(assignments,ctx);
 for(const id of ids)assert.equal(elements[id].disabled,false,`${id}: ${status}`);
}
ctx.app.busy=true;vm.runInContext(assignments,ctx);for(const id of ids)assert.equal(elements[id].disabled,true);
console.log('Control buttons remain available independently of firmware and cached activity: PASS');
