"use strict";

async function openSnowBoard() {
  const el = id => document.getElementById(id);
  const query = new URLSearchParams(location.search);
  async function loadCoat(id) {
    const base = "assets/" + id + "/";
    const {clips,camera} = window.spriteStackLayouts[new URL(base,document.baseURI).href];
    const entries = await Promise.all(Object.entries(clips).map(async ([name,clip]) => {
      const image = await Lab.loadImage(base+name+".png");
      const mask = document.createElement("canvas");
      mask.width=image.width; mask.height=image.height;
      const ctx=mask.getContext("2d");
      ctx.drawImage(image,0,0);
      ctx.globalCompositeOperation="source-in";
      ctx.fillStyle="#343a49"; ctx.fillRect(0,0,mask.width,mask.height);
      return [name,{...clip,image,mask}];
    }));
    return {clips:Object.fromEntries(entries),camera};
  }
  const [frost,bare,gard,wolf]=await Promise.all([loadCoat("boar"),loadCoat("boarbare"),
    Lab.loadImage("assets/gard/idle.png"),Lab.loadImage("assets/wolf/idle.png")]);
  const {clips,camera}=frost;
  const dirs=clips.breathe.rows;
  dirs.forEach(d=>el("direction").add(new Option(d,d)));
  el("direction").value=dirs.includes(query.get("direction"))?query.get("direction"):"SW";
  if(query.get("coat")==="boarbare") el("coat").value="boarbare";
  const approach=["breathe","aim","hold","launch","sprint","sprint","sprint"];
  const scenes={
    compare:["still"],walk:["walk"],aim:["aim","hold"],
    brake:[...approach,"brake","breathe"],
    collision:[...approach,"collide","dizzy","dizzy","dizzy","recover","breathe"],
    swipe:["breathe","attack",...approach,"brake","breathe"]
  };
  let timeline=[],duration=0,travel=0,scene,elapsed=0,playing=true,previous=null,lastDraw="";
  function schedule() {
    scene=el("scene").value;
    timeline=[];duration=0;travel=0;elapsed=0;
    for(const name of scenes[scene]) {
      const hold=name==="hold",still=name==="still";
      const clipName=hold?"aim":still?"breathe":name;
      const clip=clips[clipName];
      const count=hold||still?1:clip.columns;
      for(let i=0;i<count;i++) {
        const frame=hold?clip.columns-1:i;
        timeline.push({clipName,frame,start:duration,distance:travel});
        duration+=hold?850:still?1000:(clip.durations_ms?.[frame]??1000/clip.fps);
        travel+=clip.floor_advance_after_frame?.[frame]??clip.suggested_forward_per_frame_model_units??0;
      }
    }
    lastDraw="";setPlaying(true);
  }
  function index() {
    const t=scene==="aim"?Math.min(elapsed,duration-.001):elapsed%duration;
    return timeline.findLastIndex(k=>k.start<=t+.000001);
  }
  function field(ctx,dx,dy) {
    ctx.fillStyle="#e9eff1";ctx.fillRect(0,0,220,144);
    // The pattern repeats after eight diamonds in each screen axis.
    const ox=110-dx%128,oy=94-dy%64;
    for(let i=-18;i<=18;i++) for(let j=-18;j<=18;j++) {
      const x=ox+(i-j)*16,y=oy+(i+j)*8;
      if(x< -16||x>236||y< -8||y>152) continue;
      ctx.beginPath();ctx.moveTo(x-16,y);ctx.lineTo(x,y-8);ctx.lineTo(x+16,y);ctx.lineTo(x,y+8);ctx.closePath();
      ctx.fillStyle=((i+j)&3)===0?"#e4ebef":"#eaf1f3";ctx.fill();
      ctx.strokeStyle="#c6d7df";ctx.stroke();
      if(((i-j)&3)===0 && ((i+j)&3)===2) {
        ctx.fillStyle="#b6cad6";ctx.fillRect(x-4,y+2,4,1);ctx.fillRect(x+1,y+1,2,1);
      }
    }
  }
  function panel(canvas,skin,row,key,distance) {
    const ctx=canvas.getContext("2d");
    const yaw=-Math.PI*row/4;
    const dx=distance*camera.pixels_per_unit*Math.sin(yaw);
    const dy=distance*camera.pixels_per_unit*Math.cos(yaw)*Math.sin(camera.pitch_deg*Math.PI/180);
    // Give the first strides screen space, then track the actor as the floor passes.
    const camX=Math.round(dx-Math.max(-38,Math.min(38,dx)));
    const camY=Math.round(dy-Math.max(-18,Math.min(18,dy)));
    field(ctx,camX,camY);
    const x=110+Math.round(dx)-camX,y=94+Math.round(dy)-camY;
    if(scene==="compare") {
      for(const [sheet,offset] of [[gard,-65],[wolf,65]]) {
        ctx.drawImage(sheet,row*64,0,64,64,x+offset-32,y-57,64,64);
      }
    }
    const clip=skin.clips[key.clipName], [w,h]=clip.cell;
    ctx.drawImage(el("mask").checked?clip.mask:clip.image,key.frame*w,row*h,w,h,
                  x-clip.anchor[0],y-clip.anchor[1],w,h);
    canvas.dataset.clip=key.clipName;
    canvas.dataset.frame=String(key.frame);
    canvas.dataset.floor=String(distance);
    canvas.dataset.coat=skin===frost?"boar":"boarbare";
  }
  function draw() {
    const key=timeline[index()];
    const cycle=scene==="aim"?0:Math.floor(elapsed/duration);
    const distance=cycle*travel+key.distance;
    const row=dirs.indexOf(el("direction").value),first=el("coat").value==="boar";
    const stamp=[scene,key.clipName,key.frame,distance,row,first,el("mask").checked].join("/");
    if(stamp===lastDraw) return;
    lastDraw=stamp;
    panel(el("board"),first?frost:bare,row,key,distance);
    panel(el("other"),first?bare:frost,row,key,distance);
  }
  function setPlaying(on) {
    playing=on;previous=on?performance.now():null;el("pause").textContent=on?"一時停止":"再生";draw();
  }
  function step(delta) {
    setPlaying(false);
    const n=timeline.length;
    const currentCycle=scene==="aim"?0:Math.floor(elapsed/duration);
    const dest=Math.max(0,currentCycle*n+index()+delta);
    elapsed=scene==="aim"?timeline[Math.min(n-1,dest)].start:Math.floor(dest/n)*duration+timeline[dest%n].start;
    draw();
  }
  el("scene").value=Object.hasOwn(scenes,query.get("scene"))?query.get("scene"):"collision";
  el("scene").onchange=schedule;
  el("coat").onchange=el("mask").onchange=el("direction").onchange=draw;
  el("pause").onclick=()=>setPlaying(!playing);
  el("back").onclick=()=>step(-1);el("next").onclick=()=>step(1);
  schedule();
  function tick(now) {
    if(playing && previous!==null) elapsed+=Math.max(0,now-previous);
    previous=now;draw();requestAnimationFrame(tick);
  }
  document.addEventListener("visibilitychange",()=>{previous=null;});
  requestAnimationFrame(tick);
}

openSnowBoard().catch(e=>{document.getElementById("error").textContent="雪原の素材を読み込めませんでした。";console.error(e);});
