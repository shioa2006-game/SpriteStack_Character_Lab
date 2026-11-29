// Track the world positions of all four soles through real display ticks.
async joints => {
  const a = actors[0], walk = a.clips.walk, side = facing(a);
  const yaw = -directions.indexOf(side)*Math.PI/4, pitch = a.camera.pitch_deg*Math.PI/180;
  const k = a.camera.pixels_per_unit;
  const feet = ["fore_L","hind_R","fore_R","hind_L"];
  const samples = [];
  const deadline = performance.now()+3500;
  while (samples.length<13 && performance.now()<deadline) {
    await new Promise(requestAnimationFrame);
    if (samples.at(-1)?.step===a.step) continue;
    const f=a.step%walk.columns;
    const points=feet.map(foot => {
      const [x,y,z]=joints.walk[f][foot];
      return [a.groundX+k*(x*Math.cos(yaw)+y*Math.sin(yaw)),
        a.groundY+k*((-x*Math.sin(yaw)+y*Math.cos(yaw))*Math.sin(pitch)-z*Math.cos(pitch))];
    });
    samples.push({step:a.step,f,points});
  }
  let drift=0;
  if (samples.length!==13) throw Error("incomplete real-time trot");
  for (let i=1;i<samples.length;i++) {
    const curr=samples[i], prev=samples[i-1];
    if (curr.step!==prev.step+1) throw Error("skipped trot frame");
    feet.forEach((foot,j)=>{
      const group=walk.stance[j<2?"L":"R"];
      if (group.includes(prev.f) && group.includes(curr.f)) {
        drift=Math.max(drift,...curr.points[j].map((v,n)=>Math.abs(v-prev.points[j][n])));
      }
    });
  }
  if (drift>1e-5) throw Error("sliding contact "+drift);
  return {side,frames:samples.length,drift};
}
