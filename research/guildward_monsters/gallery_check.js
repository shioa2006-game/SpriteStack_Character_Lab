// Compare the live viewer to the authored sheet, including its padded attack cell.
async ({id, mode, layout, anchor}) => {
  const get = key => document.getElementById(key);
  const canvas = get("sprite"), ctx = canvas.getContext("2d");
  const ref = document.createElement("canvas");
  ref.width = canvas.width;
  ref.height = canvas.height;
  const sample = ref.getContext("2d",{willReadFrequently:true});
  const sheet = await Lab.loadImage("assets/"+id+"/"+mode+".png");
  const rect = canvas.getBoundingClientRect();
  if (rect.width!==canvas.width || rect.height!==canvas.height || get("speed").value!=="1")
    throw Error("native size or speed");
  for (const link of get("files").querySelectorAll("a")) {
    if (!(await fetch(link.href)).ok) throw Error(link.href);
  }
  const idle = mode === "idle", cols = idle ? 1 : layout.columns;
  const [w,h] = layout.cell;
  const duration = layout.durations_ms?.reduce((a,b)=>a+b,0) || 1000*cols/(layout.fps||1);
  for (const [row,d] of (layout.directions || layout.rows).entries()) {
    document.querySelector('[data-direction="'+d+'"]').click();
    const seen = [];
    const until = performance.now()+3*duration+1000;
    while (performance.now()<until) {
      const f = parseInt(get("frame").textContent)-1;
      if (f!==seen.at(-1)) {
        sample.clearRect(0,0,ref.width,ref.height);
        sample.drawImage(sheet,(idle?row:f)*w,(idle?0:row)*h,w,h,
                         anchor[0]-layout.anchor[0],anchor[1]-layout.anchor[1],w,h);
        const actual=ctx.getImageData(0,0,ref.width,ref.height).data;
        const expect=sample.getImageData(0,0,ref.width,ref.height).data;
        if (!actual.every((v,i)=>v===expect[i])) throw Error([id,mode,d,f,"pixels"]);
        if (seen.length && f!==(seen.at(-1)+1)%cols) throw Error([id,mode,d,seen.at(-1),f]);
        seen.push(f);
      }
      if (idle || seen.length===3*cols+1) break;
      await new Promise(requestAnimationFrame);
    }
    if (!idle && seen.length!==3*cols+1) throw Error([id,mode,d,"incomplete cycle"]);
  }
}
