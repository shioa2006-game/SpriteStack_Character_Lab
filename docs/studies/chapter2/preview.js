"use strict";

(async function () {
  const el=id=>document.getElementById(id);
  async function json(path) {
    const response=await fetch(path);
    if (!response.ok) throw Error(path);
    return response.json();
  }
  const base="studies/chapter2/", layouts=await json(base+"scenes.json");
  const key=new URLSearchParams(location.search).get("scene")==="snow" ? "snow" : "road";
  const snow=key==="snow", layout=layouts[key], dirs=layouts.scale.direction_order;
  el("title").textContent=layout.title; document.title=layout.title+" | SpriteStack Asset Lab";
  el("basis").textContent=layout.basis; el(key+"-controls").hidden=false;
  document.querySelector('.scene-links a[href="?scene='+key+'"]').setAttribute("aria-current","page");
  for (const d of dirs) el("yaw").add(new Option(d,d));
  el("yaw").value="SW";
  const sheets={}, names={}, character={};
  const index=Object.fromEntries(AssetCatalog.assets.map(a=>[a.id,a]));
  const galleries=new Set(layout.items.map(i=>i.id));
  for (const id of galleries) {
    const asset=index[id]; names[id]=asset.displayName;
    if (asset.type==="object") {
      const link=document.createElement("a");link.href=Lab.assetUrl(asset);
      link.textContent=asset.displayName;el("assets").append(link);
    } else {
      const [image,meta]=await Promise.all([Lab.loadImage(asset.directory+"idle.png"),json(asset.directory+"metadata.json")]);
      character[id]={idle:{image,...meta.neutral},camera:meta.camera};
      if (snow && id==="nagi") {
        const view=asset.views.find(v=>v.id==="attack");
        const [sheet,metadata]=await Promise.all([Lab.loadImage(asset.directory+view.sheet),json(asset.directory+view.metadata)]);
        character[id].attack={image:sheet,...metadata.animations.attack};
        const link=document.createElement("a");
        link.href=Lab.assetUrl(asset);link.textContent="風守りナギ";el("assets").append(link);
      }
    }
  }
  await Promise.all(["studies/chapter2/","studies/chapter1/","studies/objects01/"].map(async dir=>{
    const [atlas,image]=await Promise.all([json(dir+"game.json"),Lab.loadImage(dir+"game.png")]);
    for (const [state,rows] of Object.entries(atlas)) sheets[state]={image,rows};
  }));
  const canvas=el("scene"), ctx=canvas.getContext("2d"), terrain=document.createElement("canvas");
  terrain.width=canvas.width; terrain.height=canvas.height;
  const bg=terrain.getContext("2d"), palette=snow ? "#34495b" : "#263c39";
  canvas.parentElement.style.background=palette;
  let c,s,cam,fallStart=0,rollStart=0,windAngle=.4,lastTime=performance.now(),request=0,terrainKey="";
  const attack=character.nagi?.attack;
  const release=attack?.events.find(e=>e.name==="waft");
  const sender=layout.items.find(o=>o.id==="nagi");
  const target=layout.items.find(o=>o.id==="wind_chime" && o.rune===1);
  let waftStart=null, flightMs=0, reach=0;
  if (snow) {
    // Distance from the moving face to the stone along the ability's world heading.
    const worldDir=dirs[(8-sender.heading)%8];
    const [dx,dy]=release.direction_by_row[worldDir];
    reach=((target.xy[0]-sender.xy[0])*dx+(target.xy[1]-sender.xy[1])*dy)*layouts.scale.tile_model
      - release.position_model_xyz[1];
    flightMs=reach/140*1000;
  }
  const millDelay=160;
  const clipEnd=attack?.durations_ms.reduce((a,b)=>a+b,0);
  function attackFrame(elapsed) {
    let boundary=0;
    return attack.durations_ms.findIndex(duration=>(boundary+=duration)>elapsed);
  }
  const depth=(x,y)=>-x*s+y*c;
  function project(x,y,z=0) {
    return [Math.round(200+Math.SQRT2*16*((x-5)*c+(y-3.5)*s)),
            Math.round(118+Math.SQRT2*8*depth(x-5,y-3.5)-z)];
  }
  function ground(x,y) {
    const h=layout.heights[Math.round(y)]?.[Math.round(x)];
    return h && h!=="." ? Number(h)*8 : -12;
  }
  // Fill pixel centres. Shared tile vertices meet even at the four cardinal views.
  function polygon(g,points,color) {
    g.fillStyle=color;
    const ys=points.map(p=>p[1]);
    for(let y=Math.min(...ys);y<Math.max(...ys);y++) {
      const cuts=[];
      points.forEach(([x0,y0],i)=>{
        const [x1,y1]=points[(i+1)%points.length], row=y+.5;
        if ((y0<=row && row<y1)||(y1<=row && row<y0)) cuts.push(x0+(row-y0)*(x1-x0)/(y1-y0));
      });
      cuts.sort((a,b)=>a-b);
      for(let i=0;i+1<cuts.length;i+=2) {
        const lo=Math.ceil(cuts[i]-.5);
        g.fillRect(lo,y,Math.ceil(cuts[i+1]-.5)-lo,1);
      }
    }
  }
  function patch(g,x,y,z,points,color) {
    polygon(g,points.map(([u,v])=>project(x+u,y+v,z)),color);
  }
  function fleck(x,y,z,color,w=2) {
    const [u,v]=project(x,y,z); bg.fillStyle=color; bg.fillRect(u,v,w,1);
  }
  function tile(x,y,z,type) {
    const corners=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]];
    const seed=(x*17+y*23)%11;
    for(const [i,dx,dy,visible] of [[0,0,-1,c<0],[1,1,0,s<0],[2,0,1,c>0],[3,-1,0,s>0]]) {
      if (!visible) continue;
      const nz=ground(x+dx,y+dy), lo=Math.max(-12,nz);
      if (lo>=z) continue;
      const p=corners[i],q=corners[(i+1)%4];
      const face=(bottom,top,color)=>polygon(bg,[[p,bottom],[q,bottom],[q,top],[p,top]].map(([[u,v],h])=>project(x+u,y+v,h)),color);
      face(lo,z,snow ? (dx?"#718799":"#586e84") : (dx?"#816c55":"#675747"));
      face(Math.max(lo,z-3),z,snow?"#c4d5d9":type==="d"?"#b19e79":"#858c60");
      for(let seam=z-8;seam>lo;seam-=8) face(seam,seam+1,snow?"#62798e":"#776150");
    }
    const greens=["#879568","#8c9d70","#91a174"], whites=["#d4dfe0","#cddcde","#dce4e2"];
    const colors={g:greens,r:greens,f:["#a18b5b","#988555"],d:snow?["#b4c6c9","#b9cace"]:["#c9b28a","#c3ad83","#ccb68e"],
                  n:whites,i:["#a6c6d2","#9dbfcd","#b4d1d8"],w:["#6994aa","#719bb1"]};
    const tones=colors[type]; patch(bg,x,y,z,corners,tones[seed%tones.length]);
    if (type==="f") {
      for(let j=0;j<4;j++) {
        const u=-.48+j*.25;
        patch(bg,x,y,z,[[u,-.48],[u+.11,-.48],[u+.11,.48],[u,.48]],"#bda16a");
        for (let k=0;k<3;k++) fleck(x+u+.07,y-.32+k*.33,z,"#7f8250");
      }
    } else if(type==="g" || type==="r") {
      for(let k=0;k<3;k++) {
        const u=((seed*7+k*5)%13)/16-.38,v=((seed*3+k*7)%11)/15-.33;
        fleck(x+u,y+v,z, k===2?"#a4b17a":"#72885f",2+k%2);
        if((seed+k)%5===0) fleck(x+u,y+v,z+1,"#d8c88b",1);
      }
    } else if(type==="i" || type==="w") {
      patch(bg,x,y,z,[[-.38,.16],[.01,.06],[.3,-.18],[.04,.13]],type==="i"?"#d6e9e9":"#8eb3c0");
    } else {
      fleck(x+(seed%3-1)*.22,y-.15,z,type==="d"?(snow?"#a9bbbe":"#ac9778"):"#bdcfd2",2);
      if(seed%3===0) fleck(x+.22,y+.23,z,type==="d"?"#d2c6a6":"#eaf0ed",3);
    }
  }
  function paintTerrain(outcome) {
    const cache=cam+"/"+outcome;
    if(cache===terrainKey) return;
    terrainKey=cache; bg.fillStyle=palette;bg.fillRect(0,0,terrain.width,terrain.height);
    const tiles=[];
    layout.tiles.forEach((row,y)=>[...row].forEach((kind,x)=>{
      if(kind!==".") tiles.push({x,y,kind,depth:depth(x,y)});
    }));
    for(const {x,y,kind} of tiles.sort((a,b)=>a.depth-b.depth)) {
      const target=snow && x===1 && y===4;
      let surface=kind;
      if(target && outcome==="water") surface="i";
      if(target && outcome==="land") surface="n";
      tile(x,y,ground(x,y),surface);
    }
  }
  function crop(id,state,dir,frame,px,py) {
    if(character[id]) {
      const clip=character[id][state], {image,cell:[w,h],anchor:[ax,ay]}=clip;
      const row=(clip.rows || clip.directions).indexOf(dir);
      const rect=clip.rows ? [frame*w,row*h,w,h] : [row*w,0,w,h];
      return {image,rect,x:px-ax,y:py-ay};
    }
    const sheet=sheets[id+"/"+state], rows=sheet.rows[dir];
    const {rect,offset}=rows[frame%rows.length];
    return {image:sheet.image,rect,x:px+offset[0],y:py+offset[1]};
  }
  function stamp(g,sprite) {
    const {image,rect,x,y}=sprite;
    g.drawImage(image,...rect,x,y,rect[2],rect[3]);
  }
  const silhouettes=new Map();
  function outline(actor) {
    const key=[actor.id,actor.dir,actor.state,actor.frame].join("/");
    if(!silhouettes.has(key)) {
      const {image,rect}=actor.sprite, [, , w,h]=rect;
      const layer=document.createElement("canvas");layer.width=w;layer.height=h;
      const g=layer.getContext("2d");g.drawImage(image,...rect,0,0,w,h);
      const face=g.getImageData(0,0,w,h), alpha=face.data.filter((_,i)=>i%4===3);
      for(let i=0;i<alpha.length;i++) if(alpha[i]) {
        const edge=[i-1,i+1,i-w,i+w].some(j=>!alpha[j]);
        face.data.set([255,230,176,edge?210:36],i*4);
      }
      g.putImageData(face,0,0);silhouettes.set(key,layer);
    }
    return silhouettes.get(key);
  }
  const mask=document.createElement("canvas"), maskCtx=mask.getContext("2d");
  function reveal(sprite,actors) {
    const {x,y,rect:[,,w,h]}=sprite;
    const overlap=actors.filter(({sprite:a})=>a.x<x+w && x<a.x+a.rect[2] && a.y<y+h && y<a.y+a.rect[3]);
    if(!overlap.length) return;
    mask.width=w;mask.height=h;
    for(const actor of overlap) maskCtx.drawImage(outline(actor),actor.sprite.x-x,actor.sprite.y-y);
    maskCtx.globalCompositeOperation="destination-in";
    maskCtx.drawImage(sprite.image,...sprite.rect,0,0,w,h);
    ctx.drawImage(mask,x,y);
  }
  function drawGust(actor,fraction) {
    // Use the same camera and yaw as the character sheet so the first pixel is
    // anchored to the feather face even for rear views and the padded attack sheet.
    const {pitch_deg,pixels_per_unit:k}=character.nagi.camera;
    const pitch=pitch_deg*Math.PI/180, theta=-dirs.indexOf(actor.dir)*Math.PI/4;
    const [x,y,z]=release.position_model_xyz;
    const ox=actor.px+k*(x*Math.cos(theta)+y*Math.sin(theta));
    const oy=actor.py+k*((y*Math.cos(theta)-x*Math.sin(theta))*Math.sin(pitch)-z*Math.cos(pitch));
    const [dx,dy,dz]=release.direction_by_row[actor.dir];
    const vx=k*dx, vy=k*(dy*Math.sin(pitch)-dz*Math.cos(pitch));
    const length=Math.hypot(vx,vy), nx=-vy/length, ny=vx/length;
    for (const lane of [-1,0,1]) {
      for(let i=0;i<9;i++) {
        const t=Math.max(0,fraction-i*.025);
        const spread=lane*(1+2.8*Math.sin(t*Math.PI));
        ctx.fillStyle=i<3?"#f8fbec":"#79a6a9";
        ctx.fillRect(Math.round(ox+vx*reach*t+nx*spread),Math.round(oy+vy*reach*t+ny*spread),2,1);
      }
    }
  }
  function render(time) {
    request=0; cam=dirs.indexOf(el("yaw").value);
    c=Math.cos(-cam*Math.PI/4);s=Math.sin(-cam*Math.PI/4);
    canvas.style.width=canvas.width*Number(el("zoom").value)+"px";
    const elapsed=waftStart===null ? null : Math.max(0,time-waftStart);
    const flight=elapsed===null ? -1 : (elapsed-release.time_ms)/flightMs;
    const rang=elapsed!==null && flight>=1;
    const millTime=release ? release.time_ms+flightMs+millDelay : 0;
    const millReady=elapsed===null || elapsed>=millTime;
    if(rang) el("runes").value="1";
    const runes=Number(el("runes").value), drop=el("drop").value, size=el("size").value;
    const progress=Math.min(1,Math.max(0,(time-fallStart)/285));
    const falling=snow && drop!=="idle" && progress<1;
    const turning=snow && runes>0 && millReady, rolling=snow && el("roll").checked && size!=="mound";
    const previousTurn=elapsed===null ? lastTime : Math.max(lastTime,waftStart+millTime);
    windAngle=turning ? windAngle+Math.max(0,time-previousTurn)/1000*(.8+1.1*runes) : .4;
    lastTime=time;
    paintTerrain(snow && drop==="land" ? "land" : falling?"idle":drop);
    ctx.drawImage(terrain,0,0);
    const entities=[];
    for(const obj of layout.items) {
      let id=obj.id,state="idle",frame=0, dz=0;
      let [x,y]=obj.behind && el("side").value==="back" ? obj.behind : obj.xy;
      let z=obj.grade ?? ground(x,y);
      if(id==="nagi" && elapsed!==null && elapsed<clipEnd) {state="attack";frame=attackFrame(elapsed);}
      if(id==="rice_granary" && el("sacks").value!=="3") state="sacks"+el("sacks").value;
      if(id==="hook_lever") state=el("lever").value;
      if(id==="drawbridge" && el("lever").value==="pulled") state="lowered";
      if(id==="wind_chime" && obj.rune<=runes) {
        state="ringing";frame=Math.floor(Math.max(0,rang ? elapsed-release.time_ms-flightMs : time)/110);
      }
      if(id==="village_windmill" && turning) {
        state=runes===3?"full_turn":"turn";frame=Math.round(windAngle/(Math.PI/6));
      }
      if(id==="snowball") {
        state=size==="1"?"idle":size==="mound"?"mound":"size"+size;
        if(rolling) {
          const distance=1.35*(1-Math.cos((time-rollStart)/800))/2;
          y+=distance;state="roll"+size;
          frame=Math.round(distance*14/[0,5,7.5,9.5][Number(size)]*4/Math.PI);
        }
      }
      if(id==="ice_pillar") state=el("pillar").value;
      if(id==="hanging_icicle" && drop!=="idle") {
        if(falling) {state="falling";dz=-12*progress*progress;}
        else if(drop==="land") {id="ice_pillar";state="broken";}
        else continue;
      }
      const dir=dirs[(cam-obj.heading+8)%8], [px,py]=project(x,y,z+dz);
      entities.push({id,dir,state,frame,px,py,depth:depth(x,y),sprite:crop(id,state,dir,frame,px,py),x,y,z});
    }
    entities.sort((a,b)=>a.depth-b.depth);
    for(const e of entities) {
      patch(ctx,e.x,e.y,e.z,[[-.34,-.2],[.27,-.25],[.43,.1],[.1,.27],[-.3,.14]],snow?"#8fa7b5":"#76825c");
    }
    const actors=[];
    for(const e of entities) {
      stamp(ctx,e.sprite);
      if(character[e.id]) actors.push(e);
      else reveal(e.sprite,actors);
    }
    if(flight>=0 && flight<1 && el("gust").checked) drawGust(entities.find(e=>e.id==="nagi"),flight);
    if(el("labels").checked) for(const e of entities.filter(e=>!character[e.id])) {
      ctx.font="10px sans-serif";ctx.textAlign="center";
      const label=names[e.id],w=ctx.measureText(label).width+5;
      ctx.fillStyle="#273735";ctx.fillRect(e.px-w/2,e.py+1,w,13);
      ctx.fillStyle="#ffefd8";ctx.fillText(label,e.px,e.py+11);
    }
    const phase=elapsed===null ? "" : flight<0 ? "構え・溜め" : !rang ? "風の発動" : !millReady ? "風鳴り石が反応" : "風車が回転";
    const status=["GUILDWARD 32×16 px",dirs[cam],el("zoom").value+"×",phase].filter(Boolean).join(" ／ ");
    if(el("status").textContent!==status) el("status").textContent=status;
    if(turning || rolling || falling || elapsed!==null && (elapsed<clipEnd || !millReady)) request=requestAnimationFrame(render);
  }
  function refresh(event) {
    if(request) cancelAnimationFrame(request);
    const now=performance.now();
    if(event?.target===el("drop")) fallStart=now;
    if(event?.target===el("runes")) waftStart=null;
    if(event?.target===el("roll") || event?.target===el("size")) rollStart=now;
    lastTime=now;render(now);
  }
  document.querySelectorAll("select,input").forEach(control=>control.addEventListener("change",refresh));
  if(snow) el("waft").addEventListener("click",()=>{
    el("runes").value="0";waftStart=performance.now();refresh();
  });
  refresh();
})().catch(error=>{document.getElementById("status").textContent="読み込みエラー · "+error.message;console.error(error);});
