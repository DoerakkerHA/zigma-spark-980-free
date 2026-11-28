const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../../src/web/app.js'),'utf8');
const handlers={},canvas={style:{},setPointerCapture(){},addEventListener(k,f){(handlers[k]??=[]).push(f);}},calls=[];
const map={available:true,map_id:'a',width:100,height:100,map_origin:[40,50]};
const context={app:{tool:'goto',map,view:{panX:0,panY:0}},$:()=>canvas,showMapCoordinates(){},toEditGrid:e=>({x:e.clientX,y:e.clientY}),gotoReady:()=>true,mapContext:m=>({map_id:m.map_id,width:m.width,height:m.height,map_origin:m.map_origin}),setTool(t){context.app.tool=t;},sendCommand:(action,body)=>calls.push({action,body}),drawMap(){},renderSelection(){},insideSelection:()=>false};
vm.createContext(context);vm.runInContext(source.slice(source.indexOf('function gotoCoordinates('),source.indexOf('function detailedCursorCoordinates(')),context);
vm.runInContext(source.slice(source.indexOf("const canvas=$('map');"),source.indexOf('new ResizeObserver(drawMap)')),context);
function fire(type,extra={}){const e={button:0,pointerId:1,clientX:28,clientY:70,...extra};for(const f of handlers[type]||[])f(e);}
fire('pointerdown');assert.equal(calls.length,0);fire('pointerup');assert.equal(calls.length,1);assert.equal(calls[0].action,'goto');assert.equal(calls[0].body.x,-12);assert.equal(calls[0].body.y,20);assert.equal(context.app.tool,'pan');
for(const scenario of ['drag','cancel','lost','mapchange','outside','right']){
 context.app.tool='goto';fire('pointerdown',scenario==='right'?{button:2}:{});
 if(scenario==='drag')fire('pointermove',{clientX:45});
 if(scenario==='cancel')fire('pointercancel');
 if(scenario==='lost')fire('lostpointercapture');
 if(scenario==='mapchange')map.map_id='b';
 fire('pointerup',scenario==='outside'?{clientX:-1}:{});assert.equal(calls.length,1,scenario);
}
assert.equal(context.gotoCoordinates({x:NaN,y:1},map,'map'),null);
console.log('Go-to map interaction PASS: release sends once; drag, cancellation, lost capture, changed map, outside and right-click send nothing');
