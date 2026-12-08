(()=>{'use strict';
const L=JSON.parse(document.getElementById('artfirst-level').textContent), C=document.getElementById('game'),g=C.getContext('2d',{alpha:false}),W=L.width,H=L.height,S=2;g.setTransform(S,0,0,S,0,0);g.imageSmoothingEnabled=true;g.imageSmoothingQuality="high";
const K=p=>p[0]+','+p[1],same=(a,b)=>a[0]===b[0]&&a[1]===b[1],add=(p,d)=>[p[0]+d[0],p[1]+d[1]],sub=(p,d)=>[p[0]-d[0],p[1]-d[1]],F=new Set(L.floors.map(K)),Walls=new Set(L.walls.map(K)),Goals=new Set(L.goals.map(K)),D=[[0,1],[0,-1],[-1,0],[1,0]],B=new Set((L.blocked||[]).flatMap(([a,b])=>[K(a)+'>'+K(b),K(b)+'>'+K(a)]));
const [OX,OY]=L.origin,[HW,HH]=L.basis;const base=p=>[OX+(p[1]-p[0])*HW,OY+(p[0]+p[1])*HH],proj=base;const inv=(x,y)=>[( (y-OY)/HH-(x-OX)/HW)/2,((y-OY)/HH+(x-OX)/HW)/2];
const can=(a,b)=>F.has(K(a))&&F.has(K(b))&&!Walls.has(K(a))&&!Walls.has(K(b))&&Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])===1&&!B.has(K(a)+'>'+K(b));
const load=src=>new Promise((resolve,reject)=>{const i=new Image();i.onload=()=>resolve(i);i.onerror=()=>reject(Error('Missing art: '+src));i.src=src;});
// Use the SAME original sprites/animation paths as index.html. No hero is
// extracted from a generated scene or baked into the background.
const characterPaths=['idle','walk_left','walk_right'];
const originalFrames={};
const loadCharacter=()=>Promise.all(characterPaths.map(async name=>{originalFrames[name]=await Promise.all(Array.from({length:10},(_,i)=>load('assets/character/'+name+'/'+String(i).padStart(2,'0')+'.png')));}));
let scene,crate,ready=false,player=[...L.start],boxes=L.boxes.map(p=>[...p]),moves=0,pushes=0,history=[],queue=[],tween=null,solved=false,won=false,gateStart=0,lastFacing=1,muted=false,audio=null,msgTimer=0,endingTimer=0;
const saveKey='darkness-artfirst-v2'; const snapshot=()=>({player:[...player],boxes:boxes.map(p=>[...p]),moves,pushes,solved,won});
function save(){try{localStorage.setItem(saveKey,JSON.stringify(snapshot()))}catch{}}function restore(s){clearTimeout(msgTimer);document.getElementById('message').classList.remove('show');player=[...s.player];boxes=s.boxes.map(p=>[...p]);moves=s.moves||0;pushes=s.pushes||0;solved=boxes.every(p=>Goals.has(K(p)));won=!!s.won;gateStart=solved?performance.now()-1000:0;tween=null;queue=[];clearTimeout(endingTimer);document.getElementById('ending').classList.toggle('show',won);announce();}
function valid(s){return s&&Array.isArray(s.player)&&F.has(K(s.player))&&!Walls.has(K(s.player))&&Array.isArray(s.boxes)&&s.boxes.length===L.boxes.length&&s.boxes.every(p=>F.has(K(p))&&!Walls.has(K(p))&&!same(p,L.exit))&&new Set(s.boxes.map(K)).size===s.boxes.length&&!s.boxes.some(p=>same(p,s.player))}
function announce(){document.getElementById('status').textContent=moves+' moves, '+pushes+' pushes, '+boxes.filter(p=>Goals.has(K(p))).length+' seals covered'}
function message(t){let n=document.getElementById('message');n.textContent=t;n.classList.add('show');clearTimeout(msgTimer);msgTimer=setTimeout(()=>n.classList.remove('show'),2500)}
function reset(){restore({player:L.start,boxes:L.boxes,moves:0,pushes:0,won:false});history=[];save();C.focus();}function undo(){if(!history.length)return;restore(history.pop());save();C.focus();}
function initAudio(){if(muted||audio)return;try{audio=new Audio(location.protocol==='file:'?'https://tomstercz.github.io/Darkness/assets/music/before_the_light_soft_soundblaster.ogg':'assets/music/before_the_light_soft_soundblaster.ogg');audio.loop=true;audio.volume=.32;audio.play().catch(()=>{});}catch{}}
function finish(){if(won)return;won=true;queue=[];save();try{audio?.pause();if(!muted){let a=new Audio(location.protocol==='file:'?'https://tomstercz.github.io/Darkness/assets/music/whisper_under_stone_soundblaster.ogg':'assets/music/whisper_under_stone_soundblaster.ogg');a.volume=.4;a.play().catch(()=>{})}}catch{}endingTimer=setTimeout(()=>document.getElementById('ending').classList.add('show'),650)}
function boxAt(p){return boxes.findIndex(b=>same(b,p))}function step(d,instant=false){if(!ready||won||(!instant&&tween))return false;if(!D.some(v=>same(v,d)))return false;let dest=add(player,d);if(!can(player,dest))return false;const i=boxAt(dest);let boxDest=null;if(i>=0){boxDest=add(dest,d);if(!can(dest,boxDest)||boxAt(boxDest)>=0||same(boxDest,L.exit))return false;}if(same(dest,L.exit)&&!solved){message('The door is locked.');return false}history.push(snapshot());let from=[...player],boxFrom=i>=0?[...boxes[i]]:null;player=dest;if(i>=0){boxes[i]=boxDest;pushes++}moves++;let delta=proj(dest)[0]-proj(from)[0];if(delta)lastFacing=delta>0?1:-1;let now=performance.now();if(!instant)tween={from,to:dest,boxIndex:i,boxFrom,boxTo:boxDest,start:now,duration:i>=0?175:145};const was=solved;solved=boxes.every(p=>Goals.has(K(p)));if(solved&&!was){gateStart=now;message('The seals awaken. The door is unlocked.');}if(!solved)gateStart=0;announce();save();if(solved&&same(player,L.exit))finish();return true;}
function route(target){if(!F.has(K(target))||boxAt(target)>=0)return null;let q=[player],seen=new Map([[K(player),null]]);for(let i=0;i<q.length;i++){let p=q[i];if(same(p,target))break;for(const d of D){let z=add(p,d);if(can(p,z)&&boxAt(z)<0&&!(same(z,L.exit)&&!solved)&&!seen.has(K(z))){seen.set(K(z),[p,d]);q.push(z)}}}if(!seen.has(K(target)))return null;let out=[],p=target;while(!same(p,player)){let r=seen.get(K(p));out.push(r[1]);p=r[0]}return out.reverse()}
function enqueue(d){initAudio();queue.length=0;if(!tween){step(d)}else queue.push(d)}
function go(p){let r=route(p);if(r){queue=r;initAudio();return true}return false}
function clickBox(i,world){const b=boxes[i],at=proj(b);let options=[];for(const d of D){let stand=sub(b,d),dest=add(b,d);if(!can(stand,b)||!can(b,dest)||boxAt(stand)>=0||boxAt(dest)>=0||same(dest,L.exit))continue;let r=route(stand);if(!r)continue;let v=proj(dest),u=[v[0]-at[0],v[1]-at[1]],dot=((world[0]-at[0])*u[0]+(world[1]-at[1])*u[1])/(Math.hypot(...u)||1);options.push({r,d,score:r.length-.018*dot});}if(options.length){options.sort((a,b)=>a.score-b.score);queue=[...options[0].r,options[0].d];initAudio();}}
// The visible doorway and its interactive area share the same silhouette.
const gatePoly=[[1191,681],[1197,663],[1214,649],[1231,644],[1250,652],[1269,673],[1289,708],[1289,848],[1191,793]];
function insidePolygon(x,y,points){
 let inside=false;
 for(let i=0,j=points.length-1;i<points.length;j=i++){
  const [ax,ay]=points[j],[bx,by]=points[i];
  if((ay>y)!==(by>y)&&x<ax+(bx-ax)*(y-ay)/(by-ay))inside=!inside;
 }
 return inside;
}
function clickGate(){if(solved)go(L.exit);else message('The door is locked.');}
function pointer(ev){if(!ready||won||tween)return;let r=C.getBoundingClientRect(),x=(ev.clientX-r.left)*W/r.width,y=(ev.clientY-r.top)*H/r.height;C.focus();
 const ix=Math.floor(x),iy=Math.floor(y),index=iy*W+ix;
 if(ix>=0&&iy>=0&&ix<W&&iy<H&&stamp[index]===frameStamp){const n=owner[index];if(n>=0&&n<boxes.length){clickBox(n,[x,y]);return}}
 let best=null,dd=Infinity;for(let p of L.floors){if(Walls.has(K(p)))continue;let a=proj(p),v=Math.abs(x-a[0])/HW+Math.abs(y-a[1])/HH;if(v<dd){dd=v;best=p}}
 // A foreground crate or visible tile wins over the doorway behind it.
 if(best&&dd<=1&&wallAt(x,y)<=proj(best)[1]+2){
  if(same(best,L.exit))clickGate();else go(best);
  return;
 }
 if(insidePolygon(x,y,gatePoly))clickGate();
}
C.addEventListener('pointerdown',pointer);const keys={ArrowRight:[0,1],ArrowLeft:[0,-1],ArrowUp:[-1,0],ArrowDown:[1,0],d:[0,1],a:[0,-1],w:[-1,0],s:[1,0]};window.addEventListener('keydown',e=>{let k=e.key.length===1?e.key.toLowerCase():e.key;if(keys[k]){e.preventDefault();enqueue(keys[k])}else if(k==='z'||k==='Backspace'){e.preventDefault();undo()}else if(k==='r'){reset()}else if(k==='m'){document.getElementById('sound').click()}});document.getElementById('undo').onclick=undo;document.getElementById('restart').onclick=reset;document.getElementById('again').onclick=reset;document.getElementById('sound').onclick=()=>{muted=!muted;if(audio)audio.muted=muted;else if(!muted)initAudio();document.getElementById('sound').textContent=muted?'♪':'♫';C.focus()};document.getElementById('back').onclick=()=>{try{if(parent!==window){parent.postMessage({type:'closeCellar'},'*');if(parent.document.getElementById('cellarFrame')){parent.document.getElementById('cellarFrame').remove();return}}}catch{}location.href='index.html'};
// Static wall depth field from the actual traced cap and visible stone faces.
// A surface vertex has screen X, screen Y and ground-plane depth. Interpolate
// depth along each visible face instead of assigning a single depth to a strip.
// The result contains masonry only. The original clean artwork is immutable.
const wallDepth=new Float32Array(W*H);wallDepth.fill(-Infinity);
function triangle(a,b,c){
 const det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(det)<.01)return;
 const x0=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0]))),x1=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0])));
 const y0=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1]))),y1=Math.min(H-1,Math.ceil(Math.max(a[1],b[1],c[1])));
 for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
  const px=x+.5,py=y+.5,u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/det,
        v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/det,w=1-u-v;
  if(u>=-.00001&&v>=-.00001&&w>=-.00001){const z=u*a[2]+v*b[2]+w*c[2],i=y*W+x;if(z>wallDepth[i])wallDepth[i]=z;}
 }
}
// Art-space landmarks for the reported wall corners. These replace only
// the projected silhouette vertices: their depth and logical cells stay put.
const wallLandmarks={
 A0:{'281.5,330.14':[272,345],'316.5,349.86':[299,357],
     '281.5,388.14':[272,393],'316.5,407.86':[299,412]},
 B1:{'349.2,408.54':[342,427],'382.8,427.46':[365,439],
     '349.2,467.54':[342,479],'382.8,486.46':[365,494]},
 B2:{'349.2,427.46':[342,427],'349.2,486.46':[342,479],
     '382.8,408.54':[368,411]},
 B5:{'533.2,573.54':[552,575],'566.8,592.46':[577,588],
     '566.8,651.46':[578,649]},
 C0:{'618.2,363.54':[612,376],'651.8,382.46':[637,388],
     '618.2,424.54':[624,431],'651.8,443.46':[639,441],
     '680.2,328.54':[697,327],'713.8,347.46':[724,340],
     '713.8,408.46':[725,403]},
 D0:{'562.2,498.54':[553,510],'595.8,517.46':[581,521],
     '562.2,560.54':[552,560],'595.8,579.46':[581,574]}
};
for(const o of L.surfaces){
 const m=wallLandmarks[o.id.match(/^[A-Z]+[0-9]+/)?.[0]];
 const v=m?o.v.map(([x,y,z])=>m[x+','+y]?[...m[x+','+y],z]:[x,y,z]):o.v;
 for(let i=1;i<v.length-1;i++)triangle(v[0],v[i],v[i+1]);
}
// Keep the bevel edge clean by sampling the complete silhouette, not the
// individual faces; touching faces must not leave a seam.
const tracedDepth=wallDepth.slice();
for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
 const i=y*W+x;if(!Number.isFinite(tracedDepth[i]))continue;
 if(!Number.isFinite(tracedDepth[i-1])||!Number.isFinite(tracedDepth[i+1])||
    !Number.isFinite(tracedDepth[i-W])||!Number.isFinite(tracedDepth[i+W]))
   wallDepth[i]=-Infinity;
}
function wallAt(x,y){x=Math.floor(x);y=Math.floor(y);return x<0||y<0||x>=W||y>=H?-Infinity:wallDepth[y*W+x];}
// Depth is evaluated per opaque sprite pixel, not per entire rectangular
// image. A hero is an upright billboard anchored at its feet; a crate is a
// prism, with true depth on its top and each front face. This also handles
// box/hero and box/box overlap at the same time as wall occlusion.
const owner=new Int16Array(W*H),entityDepth=new Float32Array(W*H),stamp=new Uint32Array(W*H);let frameStamp=0;
const cache=new WeakMap();
function frameFor(image,w,h,mirror=false){let map=cache.get(image);if(!map){map=new Map();cache.set(image,map)}const id=w+','+h+','+mirror;if(map.has(id))return map.get(id);
 const full=document.createElement('canvas');full.width=w*S;full.height=h*S;let f=full.getContext('2d');f.imageSmoothingEnabled=true;f.imageSmoothingQuality='high';if(mirror){f.translate(full.width,0);f.scale(-1,1)}// Keep only the wooden prism; the extraction has a few floor pixels
 // around the silhouette. Clip those before building the alpha/depth map.
 if(image===crate){const cw=full.width,ch=full.height;f.beginPath();
  [[.015,.255],[.52,.012],[.985,.245],[.985,.755],[.50,.982],[.015,.755]].forEach(([x,y],i)=>i?f.lineTo(x*cw,y*ch):f.moveTo(x*cw,y*ch));f.closePath();f.clip();}
 f.drawImage(image,0,0,full.width,full.height);
 const small=document.createElement('canvas');small.width=w;small.height=h;const c=small.getContext('2d',{willReadFrequently:true});c.drawImage(full,0,0,w,h);const data=c.getImageData(0,0,w,h).data,alpha=new Uint8Array(w*h);for(let i=0;i<alpha.length;i++)alpha[i]=data[i*4+3];
 const fr={full,w,h,alpha};map.set(id,fr);return fr;
}
const actorCanvas=document.createElement('canvas'),actorCtx=actorCanvas.getContext('2d');const maskCanvas=document.createElement('canvas'),maskCtx=maskCanvas.getContext('2d');
function poly(points){g.beginPath();for(let i=0;i<points.length;i++){const p=points[i];if(i===0)g.moveTo(...p);else g.lineTo(...p)}g.closePath()}
function actor(type,p,fr,id){const foot=type==='box'?HH*.95:0;return {type,p,fr,id,x:Math.round(p[0]-fr.w/2),y:Math.round(p[1]+foot-fr.h),foot};}
function depthOf(o,x,y){if(o.type==='hero')return o.p[1]+.05;
 const edge=o.p[1]+o.foot-Math.abs(x+.5-o.p[0])*o.foot/(o.fr.w/2);
 const z=y+.5+o.fr.h-2*o.foot;
 return Math.min(edge,z);
}
function scanActors(items){frameStamp++;if(frameStamp>=4294967294){stamp.fill(0);frameStamp=1}
 for(const o of items){const fr=o.fr;for(let iy=0;iy<fr.h;iy++){const y=o.y+iy;if(y<0||y>=H)continue;for(let ix=0;ix<fr.w;ix++){
  const x=o.x+ix;if(x<0||x>=W||fr.alpha[iy*fr.w+ix]<18)continue;const i=y*W+x,z=depthOf(o,x,y);
  if(wallDepth[i]>z+1.5)continue;
  if(stamp[i]!==frameStamp||z>entityDepth[i]+.001||(Math.abs(z-entityDepth[i])<=.001&&o.id>owner[i])){stamp[i]=frameStamp;entityDepth[i]=z;owner[i]=o.id;}
 }}}
}
function compositeActor(o){const fr=o.fr,w=fr.w,h=fr.h;
 if(actorCanvas.width!==w*S||actorCanvas.height!==h*S){actorCanvas.width=w*S;actorCanvas.height=h*S}if(maskCanvas.width!==w||maskCanvas.height!==h){maskCanvas.width=w;maskCanvas.height=h}
 actorCtx.globalCompositeOperation='source-over';actorCtx.clearRect(0,0,w*S,h*S);actorCtx.drawImage(fr.full,0,0);
 const mask=maskCtx.createImageData(w,h),out=mask.data;let hidden=0;
 for(let iy=0;iy<h;iy++){let y=o.y+iy;for(let ix=0;ix<w;ix++){
  const j=iy*w+ix,x=o.x+ix;if(!fr.alpha[j])continue;
  if(x<0||x>=W||y<0||y>=H){out[4*j+3]=255;hidden++;continue;}
  const i=y*W+x,z=depthOf(o,x,y);if(wallDepth[i]>z+1.5||(stamp[i]===frameStamp&&owner[i]!==o.id&&(entityDepth[i]>z+.001||(Math.abs(entityDepth[i]-z)<=.001&&owner[i]>o.id)))){out[4*j+3]=255;hidden++;}
 }}
 if(hidden){maskCtx.putImageData(mask,0,0);actorCtx.globalCompositeOperation='destination-out';actorCtx.imageSmoothingEnabled=false;actorCtx.drawImage(maskCanvas,0,0,w*S,h*S);actorCtx.globalCompositeOperation='source-over';}
 g.drawImage(actorCanvas,o.x,o.y,w,h);return hidden;
}
let debugGrid=new URLSearchParams(location.search).has('grid'),debugHideActors=false;
function drawDebugGrid(){g.save();g.lineWidth=.85;for(const p of [...L.floors,...L.walls]){const a=proj(p),points=[[a[0],a[1]-HH],[a[0]+HW,a[1]],[a[0],a[1]+HH],[a[0]-HW,a[1]]];poly(points);g.strokeStyle=Walls.has(K(p))?'#ff6339b0':'#72f6c0a0';g.stroke();if(Walls.has(K(p))){g.fillStyle='#ff3b2425';g.fill()}}g.restore();}
function door(now){if(!solved)return;let t=Math.min(1,Math.max(0,(now-gateStart)/750));g.save();poly(gatePoly);g.clip();let grd=g.createLinearGradient(1190,650,1288,850);grd.addColorStop(0,'#09080b');grd.addColorStop(.72,'#151018');grd.addColorStop(1,'#291810');g.fillStyle=grd;g.fillRect(1180,630,130,230);if(t<1){g.save();g.translate(1190,0);g.scale(Math.max(.02,1-t),1);g.translate(-1190,0);g.drawImage(scene,1175/1408*scene.naturalWidth,630/1056*scene.naturalHeight,140/1408*scene.naturalWidth,240/1056*scene.naturalHeight,1175,630,140,240);g.restore()}g.restore()}
// The clean plate still contains some vertical crate-colored scars. Repair
// only those strokes. Sample along the diagonal grout in both directions
// so neighboring joints, artwork, shadows and existing tile spacing survive.
let polishedScene=null;
const floorRepairs=[
 // x, y, width, height, slope of the adjacent grout, donor span
 [1012,481,11,19,.58,19],
 [722,574,12,22,.58,20],
 [747,566,8,12,-.57,15],
 [642,696,8,15,.58,15],
 [756,306,8,15,-.58,15]
];
const smooth=t=>{t=Math.min(1,Math.max(0,t));return t*t*(3-2*t)};
function polishFloor(image){
 const c=document.createElement('canvas');c.width=W;c.height=H;
 const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(image,0,0,W,H);
 const im=ctx.getImageData(0,0,W,H),src=im.data.slice(),dst=im.data;
 const solid=(x,y)=>Number.isFinite(tracedDepth[y*W+x]);
 for(const [cx,cy,rx,ry,slope,span] of floorRepairs){
  for(let y=cy-ry;y<=cy+ry;y++)for(let x=cx-rx;x<=cx+rx;x++){
   const r=Math.hypot((x-cx)/rx,(y-cy)/ry), ax=cx-span,bx=cx+span;
   const ay=Math.round(y+slope*(ax-x)),by=Math.round(y+slope*(bx-x));
   if(r>=1||solid(x,y)||solid(ax,ay)||solid(bx,by))continue;
   const t=(x-ax)/(bx-ax),w=smooth((1-r)/.55);
   const i=(y*W+x)*4,j=(ay*W+ax)*4,k=(by*W+bx)*4;
   for(let ch=0;ch<3;ch++){
    // Preserve the neighboring floor texture without repeating a fixed cutout.
    const blend=src[j+ch]*(1-t)+src[k+ch]*t;
    const grain=(src[i+ch]-(src[i+ch-4]+src[i+ch+4]+src[i+ch-4*W]+src[i+ch+4*W])*.25);
    dst[i+ch]=src[i+ch]*(1-w)+(blend+.35*Math.max(-8,Math.min(8,grain)))*w;
   }
  }
 }
 ctx.putImageData(im,0,0);return c;
}
function lerp(a,b,t){return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]}
let lastDrawInfo=[];
function render(now){if(!ready){requestAnimationFrame(render);return}
 g.setTransform(S,0,0,S,0,0);g.globalCompositeOperation='source-over';g.globalAlpha=1;
 // A complete, immutable, prop-free environment is drawn first EVERY frame.
 // No previous sprite, frame or wall pixels can be left behind.
 g.clearRect(0,0,W,H);g.drawImage(polishedScene||scene,0,0,W,H);door(now);
 const t=tween?Math.min(1,Math.max(0,(now-tween.start)/tween.duration)):1;
 const q=tween?lerp(proj(tween.from),proj(tween.to),t):proj(player);
 let items=[];const crateFr=frameFor(crate,74,89);
 for(let i=0;i<boxes.length;i++){const p=tween&&i===tween.boxIndex?lerp(proj(tween.boxFrom),proj(tween.boxTo),t):proj(boxes[i]);items.push(actor('box',p,crateFr,i));}
 // Match the opening scene's character, including directional walk frames.
 // Idle motion remains deliberately restrained; no perpetual bouncing.
 const walking=tween&&t<1,dir=lastFacing<0?'walk_left':'walk_right';
 const f=walking?Math.min(9,Math.floor(t*10)):(now%7000<6300?0:Math.min(9,Math.floor((now%7000-6300)/70)));
 const him=walking?originalFrames[dir][f]:originalFrames.idle[f];
 const h=112,w=Math.round(h*him.naturalWidth/him.naturalHeight);
 items.push(actor('hero',q,frameFor(him,w,h,!walking&&lastFacing<0),boxes.length));
 scanActors(items);lastDrawInfo=[];
 if(!debugHideActors){items.sort((a,b)=>a.p[1]-b.p[1]||a.id-b.id);for(const item of items){const hidden=compositeActor(item);lastDrawInfo.push({id:item.id,type:item.type,foot:item.p.slice(),hidden,frame:[item.x,item.y,item.fr.w,item.fr.h]});}}
 if(debugGrid)drawDebugGrid();
 if(tween&&t>=1)tween=null;if(!tween&&queue.length&&!won){let d=queue.shift();if(!step(d))queue=[]}
 requestAnimationFrame(render);
}
// Pure game-state checks and debug overlay, available only through the
// inspector or automated tests. No grid is visible during normal play.
for(const p of L.floors)if(Walls.has(K(p)))throw Error('Floor/wall overlap '+K(p));
for(const p of [L.start,L.exit,...L.goals,...L.boxes])if(!F.has(K(p))||Walls.has(K(p)))throw Error('Invalid puzzle entity '+K(p));
window.__artfirst={get ready(){return ready},get state(){return snapshot()},get level(){return L},project:proj,can,step:(d)=>step(d,true),route,reset,undo,get solved(){return solved},get won(){return won},get occlusionCount(){return L.surfaces.length},get floorCount(){return F.size},get wallCount(){return Walls.size},get sprites(){return lastDrawInfo},wallDepthAt:wallAt,showGrid(v){debugGrid=!!v},hideActors(v){debugHideActors=!!v},runSolution(){reset();let n=0;for(let d of L.moves){if(!step(d,true))throw Error('Solution blocked at move '+n);n++}return snapshot()}};
Promise.all([load('assets/artfirst/scene-clean-v2.webp'),load('assets/artfirst/crate-v2.png'),loadCharacter()]).then(([a,b])=>{scene=a;crate=b;polishedScene=polishFloor(scene);ready=true;try{let s=JSON.parse(localStorage.getItem(saveKey)||'null');if(valid(s))restore(s)}catch{}document.getElementById('loading').classList.add('hidden');C.focus();announce();requestAnimationFrame(render)}).catch(e=>{document.getElementById('loading').classList.add('hidden');document.getElementById('error').textContent='The cellar artwork could not be loaded.';console.error(e)});

})();
