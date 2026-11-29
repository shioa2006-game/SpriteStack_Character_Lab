async ({scene,record}) => {
  const c=document.querySelector("#board"), ctx=c.getContext("2d");
  if(c.width!==c.getBoundingClientRect().width || c.height!==c.getBoundingClientRect().height)
    throw Error("board is not at native size");
  const layout=window.spriteStackLayouts[new URL("assets/turtle/",location.href).href].clips;
  const sequence = scene==="cycle"?["breathe","flip","struggle","struggle","struggle","right","breathe"]:
    scene==="slam"?["breathe","attack","breathe"]:["walk"];
  const keys=sequence.flatMap(n=>Array.from({length:layout[n].columns},(_,f)=>({
    name:n,f,duration:layout[n].durations_ms?.[f] ?? 1000/layout[n].fps
  })));
  document.querySelector('[data-scene="'+scene+'"]').click();
  const result=[], start=performance.now();
  let previous="", end=0;
  while(result.length<keys.length && performance.now()-start<12000) {
    const name=c.dataset.clip,f=Number(c.dataset.frame), label=name+'/'+f;
    if(label!==previous) {
      const expected=keys[result.length];
      if(expected.name!==name || expected.f!==f) throw Error("missed frame "+label+" expected "+JSON.stringify(expected));
      const observed=performance.now()-start;
      if(Math.abs(observed-end)>90) throw Error("unscheduled frame "+label+" "+observed+" vs "+end);
      const entry={...expected,duration:Math.round((end+expected.duration)/10)*10-Math.round(end/10)*10};
      if(record) entry.image=c.toDataURL().split(",")[1];
      result.push(entry);
      previous=label; end+=expected.duration;
    }
    await new Promise(requestAnimationFrame);
  }
  if(result.length!==keys.length || !ctx.getImageData(78,70,1,1).data[3]) throw Error("incomplete board");
  return result;
}
