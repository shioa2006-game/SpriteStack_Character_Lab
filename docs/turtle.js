"use strict";

async function openTurtleBoard() {
  const el = id => document.getElementById(id);
  const canvas = el("board"), dir = el("direction"), neighbor = el("neighbor");
  const load = async id => {
    const url = "assets/"+id+"/";
    const layout = window.spriteStackLayouts[new URL(url,document.baseURI).href];
    const clips = id==="gard" ? ["breathe"] : Object.keys(layout.clips);
    const entries = await Promise.all(clips.map(async name => [name,{
      ...layout.clips[name], image:await Lab.loadImage(url+name+".png")
    }]));
    return Object.fromEntries(entries);
  };
  const [boss,gard] = await Promise.all([load("turtle"),load("gard")]);
  const dirs = boss.breathe.rows;
  const params = new URLSearchParams(location.search);
  dirs.forEach(d => dir.add(new Option(d,d)));
  dir.value = dirs.includes(params.get("direction")) ? params.get("direction") : "SW";
  const schedules = {
    cycle:["breathe","flip","struggle","struggle","struggle","right","breathe"],
    slam:["breathe","attack","breathe"],
    travel:["walk"]
  };
  let scene="cycle", timeline=[], duration=0, elapsed=0, playing=true, previous=null, stamp="";
  const anchor=[78,83];
  function schedule(name) {
    scene=name;
    timeline=[]; duration=0; elapsed=0; previous=null; stamp="";
    for (const clipName of schedules[scene]) {
      const clip=boss[clipName];
      for (let frame=0;frame<clip.columns;frame++) {
        timeline.push({clipName,frame,start:duration});
        duration+=clip.durations_ms?.[frame] ?? 1000/clip.fps;
      }
    }
    document.querySelectorAll("[data-scene]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.scene===name)));
    neighbor.checked=name==="slam";
    toggle(true);
  }
  function index() {
    const t=(elapsed%duration+duration)%duration;
    return timeline.findLastIndex(key=>key.start<=t+.00001);
  }
  function tile(ctx,x,y,fill,line) {
    ctx.beginPath(); ctx.moveTo(x-16,y); ctx.lineTo(x,y-8); ctx.lineTo(x+16,y); ctx.lineTo(x,y+8); ctx.closePath();
    ctx.fillStyle=fill; ctx.fill(); ctx.strokeStyle=line; ctx.stroke();
  }
  function field(ctx,dx,dy) {
    ctx.fillStyle="#a4a89a"; ctx.fillRect(0,0,156,128);
    const px=anchor[0]-dx, py=anchor[1]-dy;
    for(let row=-12;row<=12;row++) for(let col=-12;col<=12;col++) {
      const x=px+(col-row)*16, y=py+(row+col)*8;
      if (x < -16 || x > 172 || y < -8 || y>136) continue;
      tile(ctx,x,y,(row+2*col)%3===0?"#bbc0ad":"#b0b5a3","#99a18e");
    }
  }
  function drawSprite(ctx,clip,row,frame,x,y) {
    const [w,h]=clip.cell;
    ctx.drawImage(clip.image,frame*w,row*h,w,h,x-clip.anchor[0],y-clip.anchor[1],w,h);
  }
  function panel(surface,row,key,live) {
    const ctx=surface.getContext("2d");
    const [x,y]=anchor;
    const yaw=-row*Math.PI/4;
    const speed=boss.walk.suggested_forward_per_frame_model_units*1.5;
    const steps=live && scene==="travel" ? Math.floor(elapsed*boss.walk.fps/1000+1e-9) : 0;
    const dx=Math.round(steps*speed*Math.sin(yaw)), dy=Math.round(steps*speed*Math.cos(yaw)*Math.sin(24*Math.PI/180));
    // Three tile periods preserve the paving shades as the camera follows the gait.
    field(ctx,dx%96,dy%48);
    const i=Math.round(dx/32+dy/16), j=Math.round(dy/16-dx/32);
    const centerX=x+(i-j)*16-dx, centerY=y+(i+j)*8-dy;
    tile(ctx,centerX,centerY,"#c8c5a8","#8a8b73");
    ctx.fillStyle="#807142";
    ctx.fillRect(centerX-2,centerY+9,5,1);
    ctx.fillRect(centerX,centerY+10,1,1);
    ctx.fillStyle="#686c5e77";
    ctx.beginPath(); ctx.ellipse(x,y,15,4,0,0,2*Math.PI); ctx.fill();
    // Keep the adjacent observer on the far side so his shield cannot mask both forefeet.
    const sx=row>=1 && row<=4 ? 16 : -16, sy=-8;
    const show=live && neighbor.checked;
    const heroX=x+sx-dx, heroY=y+sy-dy;
    const hero=()=>drawSprite(ctx,gard.breathe,dirs.indexOf(sx>0?"SW":"SE"),0,heroX,heroY);
    if(live && key.clipName==="attack" && boss.attack.phase_names[key.frame]==="slam") {
      const targetX=Math.sin(yaw)<-.01?-16:16;
      const targetY=Math.cos(yaw)<-.01?-8:8;
      tile(ctx,x+targetX,y+targetY,"#d5b77e","#927342");
    }
    if(show) {
      tile(ctx,heroX,heroY,"#bbb89d","#858771");
      if(heroY<y) hero();
    }
    drawSprite(ctx,boss[key.clipName],row,key.frame,x,y);
    if(show && heroY>=y) hero();
  }
  function draw() {
    const key=timeline[index()], row=dirs.indexOf(dir.value);
    const token=[scene,key.clipName,key.frame,row,neighbor.checked,scene==="travel"?Math.floor(elapsed*boss.walk.fps/1000):0].join("/");
    if(token===stamp) return;
    stamp=token;
    panel(el("reference"),row,{clipName:"breathe",frame:0},false);
    panel(canvas,row,key,true);
    canvas.dataset.clip=key.clipName;
    canvas.dataset.frame=String(key.frame);
  }
  function toggle(value) {
    playing=value; previous=null;
    el("pause").textContent=value?"一時停止":"再生";
    draw();
  }
  function step(n) {
    toggle(false);
    const dest=(index()+n+timeline.length)%timeline.length;
    elapsed=Math.max(0,Math.floor(elapsed/duration)+(dest===0 && n>0?1:dest===timeline.length-1 && n<0?-1:0))*duration+timeline[dest].start;
    draw();
  }
  document.querySelectorAll("[data-scene]").forEach(b=>b.onclick=()=>schedule(b.dataset.scene));
  el("pause").onclick=()=>toggle(!playing);
  el("back").onclick=()=>step(-1); el("next").onclick=()=>step(1);
  dir.onchange=draw; neighbor.onchange=draw;
  schedule(Object.hasOwn(schedules,params.get("scene"))?params.get("scene"):"cycle");
  function tick(now) {
    if(playing && previous!==null) elapsed+=now-previous;
    previous=now; draw(); requestAnimationFrame(tick);
  }
  document.addEventListener("visibilitychange",()=>{previous=null;});
  requestAnimationFrame(tick);
}

openTurtleBoard().catch(err=>{document.getElementById("error").textContent="素材を読み込めませんでした。";console.error(err);});
