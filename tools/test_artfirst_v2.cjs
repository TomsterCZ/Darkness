const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync('cellar-artfirst.html','utf8');
const L=JSON.parse(html.match(/<script type="application\/json" id="artfirst-level">([\s\S]*?)<\/script>/)[1]);
const K=p=>p.join(','),F=new Set(L.floors.map(K)),W=new Set(L.walls.map(K)),add=(p,d)=>[p[0]+d[0],p[1]+d[1]];
assert.equal(F.size,L.floors.length);assert.equal(W.size,L.walls.length);
for(const k of F)assert.ok(!W.has(k),'solid/floor overlap '+k);
for(const p of [L.start,L.exit,...L.goals,...L.boxes])assert.ok(F.has(K(p))&&!W.has(K(p)));
let p=L.start,boxes=new Set(L.boxes.map(K)),pushes=0;
for(const d of L.moves){assert.equal(Math.abs(d[0])+Math.abs(d[1]),1);const n=add(p,d),k=K(n);assert.ok(F.has(k)&&!W.has(k),'blocked move '+k);
 if(boxes.has(k)){const q=add(n,d),j=K(q);assert.ok(F.has(j)&&!W.has(j)&&!boxes.has(j),'blocked push '+j);boxes.delete(k);boxes.add(j);pushes++}p=n;}
assert.deepEqual([...boxes].sort(),L.goals.map(K).sort());assert.equal(K(p),K(L.exit));assert.equal(pushes,L.testPushCount);
assert.equal(L.blocked.length,0);assert.ok(L.surfaces.length>0);
const src=fs.readFileSync('assets/js/cellar-artfirst.js','utf8');new Function(src);
assert.ok(src.includes("assets/character/"));assert.ok(src.includes("wallDepth"));assert.ok(src.includes("g.clearRect(0,0,W,H)"));
assert.ok(fs.statSync('assets/artfirst/scene-clean-v2.webp').size>100000);
console.log('PASS:',F.size,'walkable cells',W.size,'solid cells',L.moves.length,'moves',pushes,'pushes');
