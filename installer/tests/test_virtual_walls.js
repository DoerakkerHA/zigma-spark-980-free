const fs=require('fs'),vm=require('vm'),assert=require('assert');
const s=fs.readFileSync(require('path').join(__dirname,'../../src/web/app.js'),'utf8');
const c={Math,Number,Boolean};vm.createContext(c);
for(const name of ['wallZone','wallSelection','zoneRectangle','insideSelection','movedSelection','snapGridCell']){const line=s.split('\n').find(x=>x.startsWith(`function ${name}(`));assert(line,name);vm.runInContext(line,c);}
const r=c.wallSelection({x:80,y:5},{x:10,y:90},{width:100,height:100});assert.equal(r.width,-70);assert.equal(r.height,85);
const z=c.wallZone(r);assert.equal(z.points[1].x,10);assert.equal(z.points[1].y,90);
assert(c.insideSelection({x:45,y:47.5},r));assert(!c.insideSelection({x:5,y:5},r));
const moved=c.movedSelection(r,{x:0,y:0},{x:-200,y:200},{width:100,height:100});assert(moved.x+moved.width>=0&&moved.y+moved.height<=99);
for(const [a,b] of [[{x:2,y:3},{x:2,y:80}],[{x:1,y:4},{x:80,y:4}]]){const line=c.wallSelection(a,b,{width:100,height:100});assert(Math.hypot(line.width,line.height)>0);assert.equal(c.zoneRectangle(c.wallZone(line)).wall,true);}
console.log('Virtual walls: signed endpoints, horizontal/vertical lines, picking and bounded movement PASS');
