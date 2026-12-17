// Orthographic cellar. All dimensions in 2x art pixels. Build surfaces once,
// then merge standing sprites with the moving actors in cell depth order.
function buildVault({walls,floor,goals,EXIT,k,P}) {
  const make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h});
  const base=make(2170,1132), pieces=[], lights=[];
  let c=base.getContext('2d'), seed=417;
  function rand(n){ seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n); }
  function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h);}
  function poly(color,...points){
    c.fillStyle=color;c.beginPath();for(const p of points)c.lineTo(...p);c.closePath();c.fill();
  }
  function glow(x,y,r,col,a=1,s=1){
    c.save();c.translate(x,y);c.scale(1,s);c.globalCompositeOperation='lighter';
    const g=c.createRadialGradient(0,0,0,0,0,r);
    for(const [t,f] of [[0,1],[.18,.66],[.5,.23],[1,0]])g.addColorStop(t,'rgba('+col+','+a*f+')');
    rect(-r,-r,r*2,r*2,g);c.restore();
  }
  const fire='255,111,19', blue='38,126,255';
  // Each ashlar has an upper bevel, a chipped lower edge and mineral flecks.
  function stone(x,y,w,h,b){
    const tint=rand(10)-5;
    const rgb=v=>'rgb('+[v+tint+5,v*.85+tint,v*.88+11-tint]+')';
    b+=rand(17)-8;
    rect(x,y,w+.5,h+.5,rgb(13));
    rect(x+1,y+1,w-2,h-2,rgb(b*.56));
    rect(x+1,y+1,w-3,h-4,rgb(b));
    rect(x+2,y+1,w-5,1.6,rgb(b*1.48));
    rect(x+1,y+2,1,h-6,rgb(b*1.22));
    for(let i=0;i<w*h/23;i++)rect(x+2+rand(w-5),y+2+rand(h-5),1+rand(3),1+rand(2),rgb(b+rand(18)-10));
    rect(x+3+rand(w-7),y+1,2,2,rgb(b*.7));
  }
  function plane(x,y,z,axis){
    c.save();c.translate(x-y,(x+y)/2-z);
    if(axis==='top')c.transform(1,.5,-1,.5,0,0);
    else c.transform(axis==='x'?1:-1,.5,0,1,0,0);
  }
  function face(x,y,len,h,axis,b,extra=0){
    plane(x,y,h,axis);
    c.beginPath();c.rect(-.4,0,len+.8,h+extra);c.clip();
    for(let j=0;j<(h+extra)/16;j++){
      for(let u=j%2?-17:0;u<len;u+=34)stone(u,j*16,34,16,b*(j===0?1.24:j===1?.7:1)*Math.min(1,.32+(h-j*16)/65));
    }
    c.restore();
  }
  function cap(x,y,w,d,h,b){
    plane(x,y,h,'top');
    const nx=h?Math.max(1,Math.round(w/34)):2,ny=h?Math.max(1,Math.round(d/34)):2;
    for(let i=0;i<nx;i++)for(let j=0;j<ny;j++)stone(i*w/nx,j*d/ny,w/nx,d/ny,b);
    if(h){
      rect(0,0,w,2,'#77534e');rect(0,0,2,d,'#715055');
      for(let i=0;i<8;i++){
        const a=rand(w-6),b=rand(d-5);
        rect(a,b,4,2,i%2?'#9c856933':'#19142a55');
      }
      rect(w-2,0,2,d,'#322434');rect(0,d-2,w,2,'#362433');
    }
    c.restore();
  }
  function line(color,w,...pts){
    c.beginPath();for(const p of pts)c.lineTo(...p);
    c.strokeStyle=color;c.lineWidth=w;c.stroke();
  }
  function ivy(x,y){
    for(let n=0;n<5;n++){
      let u=x+n*5,l=18+rand(63),phase=rand(8);
      for(let i=0;i<l;i+=6){
        const v=y+i,a=u+Math.round(Math.sin(phase+i*.11)*4);
        line('#192122',2,[u,v],[a,v+7]);u=a;
        const sign=rand(2)?1:-1,w=(4+rand(7))*sign;
        poly('#0c101b99',[a+3,v+5],[a+w+4,v+3],[a+w+5,v+15]);
        poly(['#44632b','#254934','#52752e','#2a573a'][rand(4)],
          [a,v],[a+w*.6,v-3],[a+w,v],[a+w*.8,v+9],[a,v+4]);
        poly('#a3b84d',[a,v],[a+w*.6,v-3],[a+w*.84,v+5]);
      }
    }
  }
  function web(){
    const ray=(j,r)=>[Math.cos(j*Math.PI/12)*r,Math.sin(j*Math.PI/12)*r];
    for(let j=0;j<=6;j++){
      line('#c4c5dc85',1,[0,0],ray(j,72+rand(23)));
      if(j)for(const d of [14,26,42,64])line('#bcc9dc75',1,ray(j-1,d),ray(j-.5,d-4),ray(j,d));
    }
  }
  function torch(x,y){
    c.save();c.translate(x,y);
    // Offset iron bracket, bowl and bands project from the wall.
    rect(-8,-3,16,34,'#130f18');rect(-6,0,12,28,'#533536');
    for(const v of [3,23])rect(-2,v,4,3,'#e69339');
    line('#1a121b',7,[0,18],[-13,28],[-13,6]);line('#aa6331',2,[0,16],[-15,26],[-15,6]);
    c.translate(-13,10);c.transform(1,-.5,0,1,0,0);
    poly('#2a1820',[-13,-5],[13,-5],[6,12],[-6,12]);
    for(let i=-9;i<=9;i+=6)line('#a15a28',2,[i,-4],[i*.55,9]);
    for(const [w,v] of [[14,-6],[8,7]]){
      rect(-w,v,2*w,5,'#352025');rect(-w,v,2*w,2,'#de8731');rect(-w+2,v,5,2,'#ffe077');
    }
    c.restore();
  }
  function flame(x,y,now){
    c.save();c.translate(x,y);
    const sway=Math.round(4*Math.sin(now/113+x)),h=31+Math.round(4*Math.sin(now/71));
    poly('#f64a0c',[-8,1],[-12,-14],[-7,-10],[sway,-h-8],[5,-17],[10,-24],[9,-4],[5,1]);
    poly('#ffb413',[-6,1],[-8,-10],[sway,-h],[2,-10],[7,-16],[6,0]);
    poly('#fff9ad',[-4,0],[1,-17],[4,0]);
    for(let i=0;i<3;i++){
      const v=(now/19+i*21+x)%62;
      rect(Math.round(Math.sin(v*.21+i)*9),-8-v,2,3,'#ffb934');
    }
    glow(0,-12,42,fire,.9);c.restore();
  }
  function cube(){
    const img=make(136,132);c=img.getContext('2d');c.translate(68,64);
    for(const [a,b,side,t] of [[8,60,'x',1],[60,8,'y',.65],[8,8,'top',1.22]]){
      plane(a,b,52,side);
      const oak=v=>'rgb('+[v*t,v*t*.48,v*t*.2]+')';
      rect(0,0,52,52,'#1a1016');
      for(let u=3;u<50;u+=9){
        rect(u,3,8,46,oak(123+rand(40)));
        rect(u,5,1,43,oak(200));
        for(let i=0;i<9;i++)rect(u+rand(7),6+rand(32),1,rand(10),oak(98+rand(60)));
      }
      if(side!=='top'){
        line('#351821',10,[4,46],[47,5]);line( oak(184),7,[4,46],[47,5]);
        line(oak(245),1.6,[3,43],[45,3]);
      }
      for(let i=0;i<4;i++){
        rect(0,0,52,8,'#3b1b19');rect(1,1,50,5,oak(182));rect(1,1,50,1,oak(255));
        rect(2,2,4,4,'#291923');rect(2,2,2,2,'#ffd688');
        c.translate(52,0);c.rotate(Math.PI/2);
      }
      c.restore();
    }
    return img;
  }
  function treasure(ctx,p,free,now){
    c=ctx;c.save();c.translate(p.x,p.y);c.scale(.5,.5);
    if(!free){
      plane(-34,-34,0,'y');
      for(let i=3;i<68;i+=10){
        rect(i,-62,5,62,'#191620');rect(i,-61,2,58,'#878090');
        poly('#ad905d',[i-2,-6],[i+3,0],[i+7,-6]);
      }
      for(const v of [-58,-22]){rect(0,v,68,6,'#312433');rect(0,v,68,2,'#bd8961');}
      c.restore();
    }else{
      face(-18,18,36,49,'x',86);face(18,-18,36,49,'y',62);
      cap(-18,-18,36,36,49,97);
      c.translate(0,-56);
      glow(0,-4,72,'255,150,18',.63+.13*Math.sin(now/264),.61);
      for(let j=0;j<4;j++){
        const a=now/970+j*1.57;
        rect(Math.cos(a)*28,Math.sin(a*2)*16-10,3,3,'#ffec93');
      }
      c.scale(1,.62);c.rotate(-.63);
      for(const [v,col,w] of [[4,'#773510',7],[0,'#ffb312',6],[-2,'#fff9af',2]]){
        c.beginPath();c.arc(14,v,10,0,7);c.strokeStyle=col;c.lineWidth=w;c.stroke();
        line(col,w,[-24,v],[5,v]);
        for(const x of [-21,-13])line(col,w,[x,v],[x,v+10]);
      }
    }
    c.restore();
  }
  // Draw the tunnel lining and inset leaf behind radial arch stones.
  function arch(kind,open){
    const door=kind==='gate',r=door?34:44,spring=door?98:87;
    const cut=radius=>{
      c.beginPath();c.moveTo(-radius,0);c.arc(0,-spring,radius,Math.PI,2*Math.PI);c.lineTo(radius,0);c.closePath();
    };
    c.save();cut(r+2);c.clip();rect(-60,-160,120,165,'#100d19');
    if(door&&!open){
      c.save();c.translate(5,-6);
      for(let u=-r;u<r;u+=10){
        rect(u,-130,9,130,'#60301f');rect(u+1,-115,2,115,'#a85b2a');
        for(let j=0;j<10;j++)rect(u+rand(8),-rand(108),1,rand(24),'#44221d');
      }
      for(const v of [-88,-25]){
        rect(-r,v,2*r,9,'#231a21');rect(-r,v,2*r,1,'#b08557');
        for(let u=-21;u<26;u+=11)rect(u,v+2,3,3,'#e1a34b');
      }
      for(const v of [-99,-46,-11]){
        poly('#211726',[-r,v-5],[-8,v],[-r,v+6]);rect(-r,v-4,14,2,'#cf9044');
      }
      rect(-13,-69,26,29,'#211624');
      rect(-11,-68,22,25,'#50251c');rect(-9,-66,18,21,'#e29337');
      rect(-9,-66,18,2,'#ffec9e');rect(-9,-64,2,19,'#ffcc6d');
      for(const u of [-7,6])for(const v of [-63,-49])rect(u,v,2,2,'#5e2715');
      c.beginPath();c.arc(0,-59,4,0,7);c.fillStyle='#1a0c12';c.fill();
      poly('#190b14',[0,-59],[-4,-49],[4,-49]);c.restore();
    }else if(kind==='moon'){
      rect(-r,-145,2*r,145,'#123479');glow(0,-85,77,blue,.96);
      for(let i=0;i<36;i++)rect(rand(80)-40,-rand(125),2,2,'#adcffa');
      c.beginPath();c.arc(0,-86,14,0,7);c.fillStyle='#cefaff';c.fill();
      for(let u=-44;u<44;u+=4){
        const h=14+rand(30);poly('#0b1638',[u-12,0],[u,-h],[u+10,0]);
      }
      for(const u of [-20,20]){rect(u,-141,6,141,'#13122d');rect(u,-141,1,141,'#74adfc');}
      rect(-44,-57,88,5,'#101531');
      rect(-44,-58,88,2,'#639ddd');
      for(let i=-48;i<46;i+=8){
        const h=12+rand(36);
        for(let j=0;j<4;j++)poly('#080e29',[i,-h+j*7],[i-4-j*2,-h+13+j*7],[i+4+j*2,-h+13+j*7]);
      }
      for(const u of [-20,20]){
        rect(u,-141,8,141,'#13122d');rect(u,-141,2,141,'#669acb');
        rect(u+2,-141,2,141,'#36456e');
      }
      glow(0,-86,42,'76,158,255',.5);
    }else if(kind==='shelf'){
      for(let v=-7;v>-115;v-=31){
        poly('#ad6b33',[-44,v],[-38,v-6],[44,v-6],[44,v]);
        rect(-44,v,88,6,'#713818');rect(-44,v,88,1,'#cd863c');
        rect(-42,v+4,84,5,'#280f1c');
        for(let u=-40;u<39;u+=8){
          if((u===-16||u===16)&&v!==-7){
            const col=u>0?'#29b5aa':'#be3c75';
            rect(u,v-20,5,10,col);rect(u-3,v-13,11,12,col);
            rect(u-1,v-20,7,3,'#c6945a');rect(u-2,v-11,2,5,'#d1fff7');u+=8;continue;
          }
          const h=12+rand(14);
          rect(u,v-h,7,h,['#923528','#30736b','#874821','#464487'][rand(4)]);
          rect(u,v-h+3,6,2,'#d39247');rect(u,v-5,6,1,'#eebb58');
        }
      }
    }else{
      for(let i=7;i>=0;i--){
        const l=-r+3+i*5,v=-i*14,w=2*r-10;
        rect(l,v-7,w,8,'#48252a');
        poly(i%2?'#975138':'#ae623d',[l,v-7],[l+w,v-7],[l+w+5,v-14],[l+5,v-14]);
        rect(l,v-8,w,2,'#efae5e');rect(l,v-2,w,2,'#25151e');
      }
      glow(18,-102,74,fire,.74);
    }
    if(door&&open){
      poly('#602e1b',[-r,0],[-r+13,-13],[-r+13,-118],[-r,-117]);
      rect(-r+11,-114,2,103,'#f3a347');
    }
    if(door||kind==='moon'){
      for(let v=0;v<6;v++){
        const a=-v*18;
        poly(v%2?'#362837':'#48313a',[-r,a],[-r+10,a-10],[-r+10,a-27],[-r,a-17]);
      }
      poly('#60444a',[-r,0],[-r+10,-10],[r,-10],[r,0]);
    }
    for(let i=0;i<10;i++){
      cut(r-i);c.lineWidth=2;c.strokeStyle='rgba(8,5,17,'+(.82-.08*i)+')';c.stroke();
    }
    c.restore();
    // Extrados visible behind the front ring, with a raised keystone.
    for(let i=0;i<13;i++){
      const a=Math.PI+i*Math.PI/13,b=a+Math.PI/13,R=r+(i===6?25:17);
      const edge=(t,off)=>[Math.cos(t)*R+off,Math.sin(t)*R-spring-off*.94];
      poly('#342435',edge(a,0),edge(a,13),edge(b,13),edge(b,0));
      poly('#80655a',edge(a+.012,1),edge(a+.012,12),edge(b-.012,12),edge(b-.012,1));
    }
    for(let j=0;j<5;j++){
      const v=-j*spring/5;
      poly('#382739',[r+17,v],[r+27,v-10],[r+27,v-10-spring/5],[r+17,v-spring/5]);
      line('#17111e',1,[r+17,v],[r+27,v-10]);
    }
    for(const u of [-r-17,r])for(let i=0;i<5;i++)stone(u,-spring+i*spring/5,17,spring/5,72);
    for(let i=0;i<13;i++){
      const a=Math.PI+i*Math.PI/13,b=a+Math.PI/13,R=r+(i===6?25:17);
      const pt=(t,l)=>[Math.cos(t)*l,Math.sin(t)*l-spring];
      poly('#1a141e',pt(a,r-1),pt(a,R),pt(b,R),pt(b,r-1));
      poly(i===6?'#ab8261':i%3?'#725555':'#58434b',pt(a+.014,r+1),pt(a+.014,R-1),pt(b-.014,R-1),pt(b-.014,r+1));
      poly('#c49066',pt(a,R-4),pt(a,R-1),pt(b,R-1),pt(b,R-4));
    }
    // Project the sill and the jamb bases beyond the wall plane.
    poly('#856454',[-r,0],[r,0],[r-10,10],[-r-10,10]);
    stone(-r-10,10,2*r,6,56);
    for(const u of [-r-17,r]){
      for(const v of [-spring,-14]){
        poly('#bb8e65',[u-3,v],[u+18,v],[u+13,v+5],[u-8,v+5]);
        stone(u-8,v+5,22,10,78);
      }
    }
  }
  const cells=set=>[...set].map(key=>key.split(',').map(Number));
  const wall=(x,y)=>walls.has(k(x,y));
  function high(x,y){return wall(x,y)&&(y===0||x===2&&y<=8||x===0||y===9&&x===1);}
  function origin(x,y){const p=P(x,y);c.setTransform(1,0,0,1,p.x*2,p.y*2);}
  rect(0,0,2170,1132,'#090810');
  for(const [x,y] of [...cells(walls),...cells(floor)]){
    origin(x,y);cap(0,0,68,68,0,55+rand(9));
    if(!wall(x,y)&&rand(6)===0){
      plane(0,0,0,'top');
      let u=rand(45)+10;
      for(let v=0;v<30;v+=3){rect(u,v,2,4,'#221b29');u+=rand(5)-2;}
      c.restore();
    }
    if(wall(x,y))continue;
    plane(0,0,0,'top');
    for(let i=0;i<4;i++){
      if([wall(x,y-1),wall(x+1,y),wall(x,y+1),wall(x-1,y)][i])for(let v=0;v<18;v++)rect(0,v,68,1,'rgba(6,4,13,'+(.74-v*.04)+')');
      c.translate(68,0);c.rotate(Math.PI/2)
    }
    c.restore();
  }
  // Wall modules share one footprint. Only arms with a neighbour reach the edge.
  const features={'6,0':'shelf','11,0':'stairs','2,6':'moon',[k(EXIT[0]-1,EXIT[1])]:'gate'};
  for(const [x,y] of cells(walls)){
    const id=k(x,y), back=high(x,y), axis=y===0||y===9&&x===1?'x':'y', feature=features[id];
    const front=y===12||x===14||x===13&&y>=8||y===11&&x<4;
    const h=back?160:front?48:64;
    const lamp=['3,0','8,0','12,0','2,2','2,7','0,9','0,11','6,5','10,5','6,9'].includes(id);
    const p=P(x,y);
    const side=back?axis:floor.has(k(x,y+1))?"x":"y";
    function module(open){
      const sprite=make(320,352);c=sprite.getContext('2d');c.translate(160,206);
      const m=back||front?0:16;
      const left=wall(x-1,y)?0:m,right=wall(x+1,y)?68:68-m;
      const top=wall(x,y-1)?0:m,bottom=wall(x,y+1)?68:68-m;
      const b=front?34:back?53:63;
      if(!m){
        face(0,68,68,h,'x',b,front?48:0);face(68,0,68,h,'y',b*.79,front?48:0);
        cap(0,0,68,68,h,front?48:57);
      }else{
        // Split the L, T or cross into bands, omitting internal faces.
        if(top===0)face(52,0,16,h,'y',49);
        if(bottom===68){
          if(!left)face(0,52,16,h,'x',b);
          if(right===68)face(52,52,16,h,'x',b);
          face(52,52,16,h,'y',49);face(16,68,36,h,'x',b);
        }else face(left,52,right-left,h,'x',b);
        face(right,16,36,h,'y',49);
        if(!top)cap(16,0,36,16,h,69);
        if(bottom===68)cap(16,52,36,16,h,69);
        cap(left,16,right-left,36,h,69);
      }
      // Projecting pilasters and overhanging stepped cornices on perimeter walls.
      if(back||front){
        const along=back?axis:y>=11?'x':'y';
        const post=back?['2,0','4,0','9,0','2,4','2,8'].includes(id)
          :y===12&&[4,8,13].includes(x)||x===14&&[4,7].includes(y);
        if(post){
          const a=along==='x'?16:48,b=along==='x'?48:16;
          face(a,b+28,28,h+16,'x',65,front?48:0);
          face(a+28,b,28,h+16,'y',46,front?48:0);
          cap(a,b,28,28,h+16,96);
          cap(a-3,b-3,34,34,h+22,92);
        }
        if(back&&!feature&&!post&&id!=='7,0'&&(rand(3)===0||['2,3','3,0','12,0'].includes(id))){
          plane(axis==='x'?0:68,axis==='y'?0:68,0,axis);
          ivy(8,-h+2);ivy(30,-h+3);c.restore();
        }
      }
      plane(side==='x'?0:68-m,side==='y'?0:68-m,0,side);
      if(['2,1','8,0','2,7','0,9'].includes(id)){
        c.save();c.translate(0,-148);web();c.restore();
      }
      if(feature){
        c.save();c.translate(feature==='gate'||feature==='stairs'?34:0,feature==='moon'||feature==='shelf'?-12:0);
        arch(feature,open);c.restore();
      }else if(lamp)torch(34,back?-81:-37);
      else if(id==='7,0'){
        poly('#8d2023',[9,-149],[59,-149],[59,-51],[34,-29],[9,-51]);
        rect(6,-150,56,4,'#bf853a');
        poly('#ffc464',[34,-125],[39,-96],[54,-91],[39,-86],[34,-59],[29,-86],[14,-91],[29,-96]);
      }else if((x*3+y*7)%5===0&&!front&&id!=='5,0')ivy(20,-h+3);
      c.restore();
      return sprite;
    }
    const startSeed=seed, closed=module(false);
    if(feature==='gate')seed=startSeed;
    const opened=feature==='gate'?module(true):closed;
    pieces.push({d:x+y,o:0,x:2*p.x-160,y:2*p.y-206,closed,opened});
    if(lamp||feature==='moon'||feature==='stairs'){
      const u=feature==='moon'?0:lamp?21:34,v=back?68:52;
      lights.push([p.x*2+(side==='x'?1:-1)*(u-v),p.y*2+(u+v)/2-(lamp?(back?76:32):86),feature==='moon'?blue:fire,feature?232:146,lamp]);
    }
  }
  c=base.getContext('2d');
  for(const [x,y] of goals){
    origin(x,y);plane(34,34,0,'top');
    rect(-24,-24,48,48,'#291923');rect(-22,-22,44,44,'#e28d36');rect(-20,-20,40,40,'#452733');
    poly('#ffd46d',[0,-18],[5,-5],[18,0],[5,5],[0,18],[-5,5],[-18,0],[-5,-5]);
    c.restore();
  }
  function light(ctx,now){
    c=ctx;c.save();c.resetTransform();
    for(const [x,y,color,r,lamp] of lights){
      if(lamp)flame(x,y+5,now);
      glow(x,y,r,color,.43+.045*Math.sin(now/135+x));
      glow(x,y+108,r*1.1,color,.27,.48);
      if(color===blue)glow(x-76,y+158,170,blue,.36,.48);
    }
    c.restore();
  }
  return {base,pieces,light,crate:cube(),treasure};
}
