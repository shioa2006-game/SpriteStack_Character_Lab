// Sample the native floor preview at display time, including both support intervals.
async ({poses, moving, views}) => {
  const expect = (ok, message) => { if (!ok) throw Error(message); };
  const next = () => new Promise(requestAnimationFrame);
  const draws = new Map();
  const drawImage = ctx.drawImage;
  ctx.drawImage = function(image, sx, sy, sw, sh, dx, dy, dw, dh) {
    const id = image.src?.match(/assets\/([^/]+)\/(?:walk|breathe)\.png$/)?.[1];
    if (id) draws.set(id, {col:sx/sw, row:sy/sh, dx, dy, dw, dh, walk:image.src.endsWith("/walk.png")});
    return drawImage.apply(this, arguments);
  };
  const error = (a,b) => Math.max(...a.map((v,i)=>Math.abs(v-b[i])));
  const point = (a, joint) => {
    const yaw = -directions.indexOf(facing(a))*Math.PI/4;
    const [x,y,z] = joint, p = a.camera.pitch_deg*Math.PI/180, k = a.camera.pixels_per_unit;
    return [a.groundX+k*(Math.cos(yaw)*x+Math.sin(yaw)*y),
      a.groundY+k*((-Math.sin(yaw)*x+Math.cos(yaw)*y)*Math.sin(p)-z*Math.cos(p))];
  };
  let maxSlide = 0, maxHandoff = 0, maxPaint = 0;
  try {
    for (const direction of views) {
      document.querySelector('[data-direction="'+direction+'"]').click();
      travel.checked = moving;
      travel.dispatchEvent(new Event("change"));
      const rest = actors.map(a => point(a,poses[a.id].rest[0].toe_R));
      document.querySelector('[data-motion="walk"]').click();
      draws.clear();
      const seen = new Map();
      const deadline = performance.now()+5000;
      while (performance.now() < deadline) {
        await next();
        for (const [i,a] of actors.entries()) {
          const walk = a.clips.walk, stamp = draws.get(a.id);
          if (!stamp?.walk || a.mode !== "walk") continue;
          const f = a.step % walk.columns;
          expect(stamp.col===f && stamp.row===walk.rows.indexOf(facing(a)) &&
                 stamp.dw===64 && stamp.dh===64, JSON.stringify({id:a.id,stamp,f,facing:facing(a)}));
          let list = seen.get(a.id);
          if (!list) seen.set(a.id, list=[]);
          if (list.at(-1)?.step===a.step) continue;
          const joints = poses[a.id].walk[f];
          const feet = Object.fromEntries(["R","L"].map(s=>[s,point(a,joints["toe_"+s])]));
          const camera = [Math.round(actors[0].groundX),Math.round(actors[0].groundY)];
          const painted = Object.fromEntries(["R","L"].map(s => [s,feet[s].map((v,j)=>
            Math.round(v-[a.groundX,a.groundY][j]) + [stamp.dx,stamp.dy][j] + camera[j])]));
          const prev = list.at(-1);
          if (!prev && moving) maxHandoff = Math.max(maxHandoff,error(rest[i],feet.R));
          if (prev) {
            expect(a.step===prev.step+1,a.id+" missed real-time frame");
            for (const s of ["R","L"]) {
              if (moving && walk.stance[s].includes(prev.f) && walk.stance[s].includes(f)) {
                maxSlide=Math.max(maxSlide,error(feet[s],prev.feet[s]));
                maxPaint=Math.max(maxPaint,error(painted[s],prev.painted[s]));
              }
            }
          }
          list.push({step:a.step,f,feet,painted});
          if (!moving) expect(a.groundX===0 && a.groundY===0, a.id+" in-place drift");
        }
        if (actors.every(a=>seen.get(a.id)?.length>=19)) break;
      }
      expect(actors.every(a=>seen.get(a.id)?.length>=19),"three cycles "+direction);
      const previous = new Map();
      document.querySelector('[data-motion="breathe"]').click();
      const limit = performance.now()+1500;
      while (performance.now()<limit && actors.some(a=>a.mode==="walk")) {
        for (const a of actors.filter(a=>a.mode==="walk")) {
          const f = a.step%6;
          const stop = a.clips.walk.stopping_poses.find(s=>s.after_frame===f);
          if (stop) previous.set(a.id,{side:stop.support, foot:point(a,poses[a.id].walk[f]["toe_"+stop.support])});
        }
        await next();
      }
      expect(actors.every(a=>a.mode==="breathe"),"stop "+direction);
      if (moving) for (const a of actors) {
        const p = previous.get(a.id);
        expect(p, a.id+" missing support at stop");
        maxHandoff=Math.max(maxHandoff,error(p.foot,point(a,poses[a.id].rest[0]["toe_"+p.side])));
      }
    }
    expect(maxSlide<1e-5 && maxHandoff<1e-5 && maxPaint<=1,
           JSON.stringify({moving,maxSlide,maxHandoff,maxPaint}));
    return {moving,views:views.length,maxSlide,maxHandoff,maxPaint};
  } finally {
    delete ctx.drawImage;
  }
}
