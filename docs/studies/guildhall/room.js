"use strict";

(async function () {
  const byId = id => document.getElementById(id);
  const root = "studies/guildhall/";
  const json = async url => {
    const res = await fetch(url);
    if (!res.ok) throw new Error(url);
    return res.json();
  };
  const [layout, atlas, image, references, referenceImage, fire, fireImage] = await Promise.all([
    json(root+"room.json"), json(root+"game.json"), Lab.loadImage(root+"game.png"),
    json("studies/objects01/game.json"), Lab.loadImage("studies/objects01/game.png"),
    json(root+"fire.json"), Lab.loadImage(root+"fire-game.png"),
  ]);
  const dirs = ["S","SW","W","NW","N","NE","E","SE"];
  const room = byId("room"), ctx = room.getContext("2d");
  const yaw = byId("yaw"), zoom = byId("zoom"), inspect = byId("inspect"), state = byId("state");
  const options = (select, pairs) => select.replaceChildren(...pairs.map(([value,name]) => new Option(name,value)));
  options(yaw, dirs.map(d=>[d,d===layout.default_camera ? d+" · 入口" : d]));
  yaw.value = layout.default_camera;
  const furniture = Array.from(new Set(layout.items.filter(i=>!i.reference).map(i=>i.id)));
  const record = id => AssetCatalog.assets.find(asset=>asset.id===id);
  const name = id => record(id)?.displayName || id;
  options(inspect, furniture.map(id=>[id,name(id)]));
  const sprites = {};
  const scene = new URLSearchParams(location.search).get("scene");
  let people = layout.people;
  if (["residents", "chapter2", "wolves"].includes(scene)) {
    people = scene === "chapter2" ? layout.chapter2_comparison :
      [...layout.people.filter(person => record(person.id).subtype === "npc"),
       ...(scene === "wolves" ? layout.wolves_comparison : layout.resident_comparison)];
    byId(scene).href = "guildhall.html";
    byId(scene).textContent = "通常の広間に戻る";
    zoom.value = "1";
  }
  await Promise.all(people.map(async ({id, motion}) => {
    const loc = "assets/"+id+"/";
    const view = record(id).views.find(v=>v.id===(motion || "idle"));
    const [sheet,meta] = await Promise.all([Lab.loadImage(loc+view.sheet), json(loc+view.metadata)]);
    sprites[id] = {sheet, frame:0, ...(motion ? meta.animations[motion] : meta.neutral)};
  }));
  const chosen = Object.fromEntries(layout.items.map(item=>[item.id,item.state || "idle"]));
  let a, c, s;
  // Map units are cells; 32x16 diamond at SW, vertical distances in model units.
  function project(x,y,z=0) {
    const dx=x-6, dy=y-5;
    return [Math.round(210+Math.SQRT2*16*(dx*c+dy*s)),
            Math.round(146+Math.SQRT2*8*(-dx*s+dy*c)-z)];
  }
  // Rasterize flat scenery at pixel centres so diagonal seams survive integer zoom.
  function poly(points, color) {
    ctx.fillStyle=color;
    const low=Math.min(...points.map(p=>p[1])), high=Math.max(...points.map(p=>p[1]));
    for(let y=low;y<high;y++) {
      const cuts=[];
      points.forEach(([x0,y0],i)=>{
        const [x1,y1]=points[(i+1)%points.length], row=y+.5;
        if ((row>=y0 && row<y1)||(row>=y1 && row<y0)) cuts.push(x0+(row-y0)*(x1-x0)/(y1-y0));
      });
      cuts.sort((l,r)=>l-r);
      for(let k=0;k+1<cuts.length;k+=2) {
        const lo=Math.ceil(cuts[k]-.5);
        ctx.fillRect(lo,y,Math.ceil(cuts[k+1]-.5)-lo,1);
      }
    }
  }
  function floor(x0,y0,x1,y1,z,color) {
    poly([[x0,y0],[x1,y0],[x1,y1],[x0,y1]].map(([x,y])=>project(x,y,z)),color);
  }
  function wall(x0,y0,x1,y1,lo,hi,color) {
    poly([project(x0,y0,lo),project(x1,y1,lo),project(x1,y1,hi),project(x0,y0,hi)],color);
  }
  function panel(axis,at,start,end,lo,hi,color) {
    if(axis==="x") wall(at,start,at,end,lo,hi,color);
    else wall(start,at,end,at,lo,hi,color);
  }
  function architecture() {
    const [l,b,r,t]=layout.floor_bounds_xy;
    floor(l,b,r,t,-8,"#44333b");
    for(const [axis,min,max] of [["x",b,t],["y",l,r]]) {
      const at=axis==="x" ? (-s>=0?r:l) : (c>=0?t:b);
      panel(axis,at,min,max,-7,0,"#604531");
      panel(axis,at,min,max,-6,-4,"#896445");
      for(let i=min;i<max;i++) panel(axis,at,i,i+.04,-4,0,"#453439");
    }
    floor(l,b,r,t,0,"#77573f");
    const woods=["#aa8158","#a98056","#a17a54","#af885f","#a58058"];
    for(let row=0;row<18;row++) {
      const y=b+row*.5;
      for(let j=-1;j<6;j++) {
        const x=l+j*2+(row%3)*.67, start=Math.max(l,x), end=Math.min(r,x+2);
        if(end<=start+.05) continue;
        const seed=(row*17+j*7+53)%woods.length;
        floor(start+.03,y+.045,end,y+.49,0,woods[seed]);
        if((j+row)%3===0 && end-start>.6)
          floor(start+.16,y+.28,start+.57,y+.31,0,"#98734f");
      }
    }
    // A shallow entry step and a madder runner establish the return route.
    const [ex,ey]=layout.entry_xy;
    floor(ex-.78,ey,ex+.78,ey+.65,-3,"#8c8073");
    floor(ex-.85,ey+.18,ex+.85,ey+.75,-5,"#a69a83");
    floor(ex-.76,6,ex+.76,ey,0,"#69423b");
    floor(ex-.67,6.07,ex+.67,ey-.04,0,"#aa7953");
    floor(ex-.56,6.17,ex+.56,ey-.09,0,"#864c41");
    for(let yy=6.44;yy<ey;yy+=.66) {
      poly([[ex,yy-.13],[ex+.14,yy],[ex,yy+.13],[ex-.14,yy]].map(([x,y])=>project(x,y)),"#bf9061");
    }
    for (const xx of [ex-.88,ex+.76]) {
      wall(xx,ey+.15,xx+.13,ey+.15,0,11,"#574439");
      wall(xx+.13,ey,xx+.13,ey+.15,0,11,"#7c5a40");
      floor(xx,ey,xx+.13,ey+.15,11,"#ccad78");
    }
    // The real room has two permanent walls. Cut away a wall on the camera side.
    for(const [axis,at,min,max,visible] of [["x",l,b,t,-s],["y",b,l,r,c]]) {
      if(visible<.01) continue;
      const edge=(p,q,z0,z1,color)=>panel(axis,at,p,q,z0,z1,color);
      edge(min,max,0,38,axis==="y"?"#ad9274":"#91816e");
      edge(min,max,0,9,"#705847");
      edge(min,max,8,10,"#4f3e39");
      edge(min,max,10,11.5,"#987654");
      edge(min,max,35,38,"#584339");
      for(let t0=min;t0<max;t0+=2.25) {
        edge(t0,Math.min(max,t0+.18),0,37,"#675040");
        edge(t0,Math.min(max,t0+.05),10,35,"#9a7855");
      }
      if (axis==="x") {
        for(const mid of [2,7.8]) {
          edge(mid-.6,mid+.6,15,32,"#554a46");
          edge(mid-.5,mid+.5,16,31,"#566d70");
          edge(mid-.42,mid+.42,17,24,"#91a7a0");
          edge(mid-.04,mid+.04,16,31,"#5e5043");
          edge(mid-.5,mid+.5,23,24.5,"#5e5043");
          edge(mid-.67,mid+.67,14,16,"#b3956b");
        }
      }
    }
  }
  function facing(yawIndex, heading) {
    return dirs[(yawIndex-heading+8)%8];
  }
  function noteBorder(item) {
    const turn=item.heading*Math.PI/4, co=Math.cos(turn), si=Math.sin(turn);
    const corner=(x,z)=>project(item.xy[0]+(co*x+si*2.8)/14,item.xy[1]+(-si*x+co*2.8)/14,z);
    const points=[corner(-13,9.5),corner(13,9.5),corner(13,33.5),corner(-13,33.5)];
    ctx.strokeStyle="#f5cc70"; ctx.lineWidth=1; ctx.beginPath();
    points.forEach(([x,y],i)=>i ? ctx.lineTo(x+.5,y+.5) : ctx.moveTo(x+.5,y+.5));
    ctx.closePath(); ctx.stroke();
  }
  function drawItem(item,yawIndex) {
    const dir=facing(yawIndex,item.heading);
    const [px,py]=project(...item.xy), id=item.id;
    if(sprites[id]) {
      const sp=sprites[id], [w,h]=sp.cell;
      const column = sp.rows ? sp.frame : sp.directions.indexOf(dir);
      const row = sp.rows ? sp.rows.indexOf(dir) : 0;
      ctx.drawImage(sp.sheet,column*w,row*h,w,h,px-sp.anchor[0],py-sp.anchor[1],w,h);
    } else {
      const lit=id==="guild_hearth" && chosen[id]==="lit";
      const table=item.reference ? references : atlas;
      const {rect,offset}=table[id+"/"+(lit?"idle":chosen[id])][dir][0];
      ctx.drawImage(item.reference?referenceImage:image,...rect,px+offset[0],py+offset[1],rect[2],rect[3]);
      if (id==="quest_board" && byId("fresh").checked && ["S","SW","SE"].includes(dir)) noteBorder(item);
      if (lit) {
        const [w,h]=fire.neutral.cell, [ax,ay]=fire.neutral.anchor;
        ctx.drawImage(fireImage,dirs.indexOf(dir)*w,0,w,h,px-ax,py-ay,w,h);
      }
    }
  }
  function strip() {
    const canvas=byId("strip"), id=inspect.value;
    const row=atlas[id+"/"+chosen[id]];
    const records=dirs.map(d=>row[d][0]);
    const sides=[0,1].map(k=>Math.max(...records.map(r=>-r.offset[k]))+3);
    const [w,h]=[0,1].map(k=>sides[k]+3+Math.max(...records.map(r=>r.rect[2+k]+r.offset[k])));
    canvas.width=(w+2)*8; canvas.height=h+16;
    canvas.style.width=canvas.width*Number(zoom.value)+"px";
    const g=canvas.getContext("2d");
    records.forEach(({rect,offset},i)=>{
      const x=i*(w+2)+sides[0];
      g.drawImage(image,...rect,x+offset[0],sides[1]+offset[1],rect[2],rect[3]);
      g.fillStyle="#344642"; g.font="10px monospace"; g.textAlign="center"; g.fillText(dirs[i],x,h+11);
    });
  }
  function drawRoom() {
    const i=dirs.indexOf(yaw.value);
    a=-i*Math.PI/4; c=Math.cos(a); s=Math.sin(a);
    room.style.width=room.width*Number(zoom.value)+"px";
    ctx.fillStyle="#211e29"; ctx.fillRect(0,0,room.width,room.height);
    architecture();
    const entities=[...layout.items,...people].map(item=>({
      item, depth:-(item.xy[0]+(item.sort_offset_xy?.[0]||0))*s+(item.xy[1]+(item.sort_offset_xy?.[1]||0))*c
    })).sort((l,r)=>l.depth-r.depth);
    for (const {item} of entities) {
      const [x,y]=item.xy, r=item.id==="reception_counter" ? .85 : .44;
      poly([[x-r,y],[x,y-r*.75],[x+r*1.2,y],[x,y+r*.85]].map(p=>project(...p)),"#906b4e");
    }
    entities.forEach(({item})=>drawItem(item,i));
    if(byId("labels").checked) {
      for(const item of layout.items.filter(i=>!i.reference)) {
        const [x,y]=project(...item.xy);
        ctx.font="10px sans-serif";ctx.textAlign="center";
        ctx.fillStyle="#2d262a";ctx.fillRect(x-25,y+1,50,13);
        ctx.fillStyle="#fff2d9";ctx.fillText(name(item.id),x,y+11);
      }
    }
  }
  function draw() {
    drawRoom();
    strip();
    byId("status").textContent="GUILDWARD 32×16 px ／ "+yaw.value+" ／ "+zoom.value+"×";
  }
  function selectItem() {
    const id=inspect.value;
    const views=Object.keys(atlas).filter(k=>k.startsWith(id+"/")).map(k=>k.split("/")[1]);
    options(state,views.map(v=>[v,record(id)?.views.find(s=>s.id===v)?.label||v]));
    state.value=chosen[id]; byId("viewer").href="viewer.html?id="+id; draw();
  }
  inspect.onchange=selectItem;
  state.onchange=()=>{chosen[inspect.value]=state.value;draw();};
  for(const control of [yaw,zoom,byId("labels"),byId("fresh")]) control.onchange=draw;
  const animated = Object.values(sprites).filter(sp=>sp.rows);
  const breathing = byId("breathing");
  let timer;
  function play() {
    clearTimeout(timer);
    const start = performance.now();
    function next() {
      const elapsed = performance.now()-start;
      let delay = Infinity;
      for (const sp of animated) {
        const index = Math.floor(elapsed*sp.fps/1000);
        sp.frame = breathing.checked ? index%sp.columns : 0;
        delay = Math.min(delay,(index+1)*1000/sp.fps-elapsed);
      }
      drawRoom();
      if (breathing.checked && !document.hidden && animated.length)
        timer = setTimeout(next,Math.max(1,Math.ceil(delay)));
    }
    next();
  }
  breathing.onchange=play;
  document.addEventListener("visibilitychange",play);
  selectItem();
  play();
})().catch(err=>{document.getElementById("status").textContent="読み込みエラー · "+err.message;console.error(err);});
