async () => {
  const el=id=>document.getElementById(id), sprite=el("sprite");
  const result=[];
  const select=(id,value)=>{
    el(id).value=value;el(id).dispatchEvent(new Event("change"));
  };
  const board=document.createElement("canvas");
  board.width=sprite.width;board.height=sprite.height;
  const ref=board.getContext("2d",{willReadFrequently:true});
  const live=sprite.getContext("2d",{willReadFrequently:true});
  if(sprite.width!==sprite.clientWidth || el("speed").value!=="1") throw Error("native scale");
  const dirs=[...el("directions").children].map(b=>b.dataset.direction);
  const modes=[...el("views").children].map(b=>b.dataset.motion);
  for(const mode of modes) {
    document.querySelector('[data-motion="'+mode+'"]').click();
    if(!el("transport").hidden && el("play").textContent==="一時停止") el("play").click();
    const sheets=await Promise.all(["boar","boarbare"].map(id=>Lab.loadImage("assets/"+id+"/"+mode+".png")));
    const idle=mode==="idle",w=sprite.width,h=sprite.height;
    const count=idle?1:sheets[0].width/w;
    for(const [row,d] of dirs.entries()) {
      document.querySelector('[data-direction="'+d+'"]').click();
      for(let i=0;i<count;i++) {
        const indicator=el("frame").textContent,frame=parseInt(indicator)-1;
        for(const coat of [0,1]) {
          select("variant",String(coat));
          if(el("frame").textContent!==indicator || (!idle && el("play").textContent!=="再生")) throw Error("coat reset clock");
          ref.clearRect(0,0,w,h);
          ref.drawImage(sheets[coat],(idle?row:frame)*w,(idle?0:row)*h,w,h,0,0,w,h);
          const expected=ref.getImageData(0,0,w,h).data;
          if(!live.getImageData(0,0,w,h).data.every((p,j)=>p===expected[j])) throw Error([mode,d,frame,coat]);
        }
        if(!idle) el("next").click();
      }
    }
    result.push(mode);
  }
  return result;
}
