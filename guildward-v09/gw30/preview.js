"use strict";
const byId = id => document.getElementById(id);
const {assets,batches,groups} = window.GuildwardPreview;
const dirs = ["S","SW","W","NW","N","NE","E","SE"];
const images = new Map();
let selected, batch, mode, elapsed = 0, comparisonTime = 0, previous = null, playing = true, lastKey;
const options = (el,values) => el.replaceChildren(...values.map(v=>new Option(v,v)));
function bitmap(path) {
  if (!images.has(path)) {
    const img = new Image();
    img.onload = () => { lastKey = null; };
    img.onerror = () => { byId("error").textContent = "画像を読み込めません　"+path; };
    img.src = path; images.set(path,img);
  }
  return images.get(path);
}
function sample(d, time) {
  const total = d.times.reduce((a,b)=>a+b,0);
  let t = d.loop ? time%total : Math.min(time,total-.001);
  for (let i=0;i<d.times.length;i++) {
    if (t<d.times[i]) return i;
    t-=d.times[i];
  }
  return 0;
}
function paint(canvas,d,dir,f,ox,oy,tile,points=[]) {
  const ctx=canvas.getContext("2d");
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const yaw=-dir*Math.PI/4, p=32/(14*Math.SQRT2);
  const project=([x,y,z])=>[ox+p*(x*Math.cos(yaw)+y*Math.sin(yaw)),
    oy+p*.5*(-x*Math.sin(yaw)+y*Math.cos(yaw))-d.g*z];
  if(tile) {
    ctx.beginPath();
    [[-7,-7,0],[7,-7,0],[7,7,0],[-7,7,0]].map(project).forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    ctx.closePath();ctx.fillStyle="#abb39b";ctx.fill();ctx.strokeStyle="#88927f";ctx.stroke();
  }
  const [w,h]=d.cell, im=bitmap(d.png);
  if(im.complete && im.naturalWidth) ctx.drawImage(im,(d.moving?f:dir)*w,(d.moving?dir:0)*h,w,h,ox-d.anchor[0],oy-d.anchor[1],w,h);
  points.forEach(pt=>{const [x,y]=project(pt);ctx.fillStyle="#7c2442";ctx.fillRect(Math.round(x)-1,Math.round(y)-1,3,3);ctx.fillStyle="#fff1b5";ctx.fillRect(Math.round(x),Math.round(y),1,1);});
}
function panel(parent,label){
  const fig=document.createElement("figure"), cv=document.createElement("canvas"), cap=document.createElement("figcaption");
  cap.textContent=label;fig.append(cv,cap);parent.append(fig);return cv;
}
function chooseMode(v){
  mode=v;byId("motion").value=v;elapsed=0;lastKey=null;
}
function chooseAsset(name){
  selected=name;
  const a=assets[name];byId("title").textContent=a.title+"　"+name;
  options(byId("motion"),Object.keys(a.clips));
  chooseMode(a.clips.breathe?"breathe":Object.keys(a.clips)[0]);
  byId("shelf").style.display=name==="display_shelf"?"inline-flex":"none";
  for(const el of byId("cards").children)el.setAttribute("aria-pressed",el.dataset.asset===name);
}
function chooseBatch(i){
  batch=i;
  [...byId("batches").children].forEach((b,n)=>b.setAttribute("aria-pressed",n===i));
  const cards=byId("cards");cards.replaceChildren();
  const names=Object.keys(assets).filter(n=>assets[n].batch===i+1);
  names.forEach(name=>{
    const a=assets[name],button=document.createElement("button"),cv=document.createElement("canvas");
    const d=a.clips.idle || Object.values(a.clips)[0];
    cv.width=68;cv.height=80;const draw=()=>paint(cv,d,1,0,34,64,false);
    const im=bitmap(d.png);if(im.complete) draw();else im.addEventListener("load",draw,{once:true});
    button.dataset.asset=name;button.append(cv,a.title);button.onclick=()=>chooseAsset(name);cards.append(button);
  });chooseAsset(names[0]);
}
function changeGroup(){
  const names=groups[byId("group").value];
  const modes=[...new Set(names.flatMap(n=>Object.keys(assets[n].clips)))];
  options(byId("compareMode"),modes);comparisonTime=0;lastKey=null;
}
function redraw(timestamp){
  if(previous!==null && playing){elapsed+=timestamp-previous;comparisonTime+=timestamp-previous;}
  previous=timestamp;
  let d=assets[selected].clips[mode];
  if(playing && d.next && elapsed>=d.times.reduce((a,b)=>a+b,0)){
    const remainder=elapsed-d.times.reduce((a,b)=>a+b,0);
    chooseMode(d.next);elapsed=remainder;d=assets[selected].clips[mode];
  }
  const f=sample(d,elapsed),fac=Number(byId("scale").value), cap=Number(byId("capacity").value);
  const names=groups[byId("group").value],cm=byId("compareMode").value;
  const comparisons=names.map(n=>{const a=assets[n].clips;const k=a[cm]?cm:a.idle?"idle":Object.keys(a)[0];return [n,k,a[k],sample(a[k],comparisonTime)];});
  const key=[selected,mode,f,fac,cap,byId("markers").checked,byId("dir").value,cm,...comparisons.map(c=>c[0]+c[3])].join("/");
  if(key!==lastKey){
    lastKey=key;
    const strip=byId("strip");strip.replaceChildren();
    let pts=byId("markers").checked?[...(d.points||[]),...(d.events||[]).filter(e=>e.frame===f).map(e=>e.position_model_xyz)]:[];
    if(selected==="display_shelf"){
      const n=cap<=6?2:cap<=9?3:4;
      for(let i=1;i<=cap;i++)pts.push(d.slots["slots"+n+"_"+i]);
    }
    dirs.forEach((label,i)=>{
      const cv=panel(strip,label);cv.width=d.cell[0]+12;cv.height=d.cell[1]+16;
      cv.style.width=cv.width*fac+"px";cv.style.height=cv.height*fac+"px";
      paint(cv,d,i,f,d.anchor[0]+6,d.anchor[1]+5,true,pts);
    });
    byId("details").textContent=(f+1)+" / "+d.times.length+" コマ　セル "+d.cell.join(" × ")+" px　アンカー ("+d.anchor.join(", ")+")　制作倍率 "+assets[selected].scale+"　標準速度 1×";
    const deck=byId("compare");deck.replaceChildren();
    const top=Math.max(38,...comparisons.map(c=>c[2].anchor[1]))+2;
    const below=Math.max(11,...comparisons.map(c=>c[2].cell[1]-c[2].anchor[1]));
    comparisons.forEach(([name,k,clip,frame])=>{
      const cv=panel(deck,assets[name].title+" · "+k);
      cv.width=Math.max(40,clip.cell[0]+4);cv.height=top+below;
      cv.style.width=cv.width*fac+"px";cv.style.height=cv.height*fac+"px";
      paint(cv,clip,dirs.indexOf(byId("dir").value),frame,clip.anchor[0]+Math.floor((cv.width-clip.cell[0])/2),top,true);
    });
  }
  requestAnimationFrame(redraw);
}
batches.forEach((title,i)=>{const b=document.createElement("button");b.textContent=title;b.onclick=()=>chooseBatch(i);byId("batches").append(b);});
options(byId("group"),Object.keys(groups));options(byId("dir"),dirs);byId("dir").value="SW";
options(byId("capacity"),[0,1,6,7,9,10,16,17]);changeGroup();
byId("group").onchange=changeGroup;
byId("compareMode").onchange=()=>{comparisonTime=0;lastKey=null;};
byId("motion").onchange=e=>chooseMode(e.target.value);
byId("play").onclick=()=>{playing=!playing;byId("play").textContent=playing?"停止":"再生";};
byId("step").onclick=()=>{playing=false;byId("play").textContent="再生";const d=assets[selected].clips[mode];const next=(sample(d,elapsed)+1)%d.times.length;elapsed=d.times.slice(0,next).reduce((a,b)=>a+b,0);};
chooseBatch(0);requestAnimationFrame(redraw);
