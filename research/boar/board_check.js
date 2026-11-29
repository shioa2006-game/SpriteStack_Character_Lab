async ({scene,direction,keys,record}) => {
  const el=id=>document.getElementById(id);
  await document.fonts.ready;
  await new Promise(requestAnimationFrame);
  const select=(id,value)=>{el(id).value=value;el(id).dispatchEvent(new Event("change"));};
  select("direction",direction);
  const start=performance.now();
  select("scene",scene);
  const a=el("board"),b=el("other");
  const proof=document.createElement("canvas");
  proof.width=a.width+b.width;proof.height=a.height;
  const ctx=proof.getContext("2d");
  if(a.clientWidth!==a.width||a.clientHeight!==a.height) throw Error("native board size");
  let previous="",seen=0;
  const pics=[];
  while(seen<keys.length && performance.now()-start<20000) {
    const tag=a.dataset.clip+"/"+a.dataset.frame;
    if(tag!==previous) {
      const k=keys[seen];
      if(tag!==k.tag || b.dataset.clip+"/"+b.dataset.frame!==tag ||
         Math.abs(Number(a.dataset.floor)-k.floor)>1e-6 || a.dataset.floor!==b.dataset.floor)
        throw Error([scene,direction,seen,tag,k.tag,a.dataset.floor,k.floor]);
      if(Math.abs(performance.now()-start-k.start)>100)
        throw Error(["frame clock",tag,performance.now()-start,k.start]);
      if(record) {
        ctx.drawImage(a,0,0);ctx.drawImage(b,a.width,0);
        pics.push(proof.toDataURL().split(",")[1]);
      }
      if(k.tag==="dizzy/3" || k.tag==="sprint/2") {
        const first=a.toDataURL(),second=b.toDataURL(),before=el("coat").value;
        select("coat",before==="boar"?"boarbare":"boar");
        if(a.toDataURL()!==second||b.toDataURL()!==first||a.dataset.frame!==b.dataset.frame)
          throw Error("appearance switch changed pose or floor");
        if(record) select("coat",before);
      }
      previous=tag;seen++;
    }
    await new Promise(requestAnimationFrame);
  }
  if(seen!==keys.length) throw Error("incomplete schedule "+seen);
  return pics;
}
