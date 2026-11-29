"use strict";

const field = document.querySelector("#field");
const ctx = field.getContext("2d");
const zoom = document.querySelector("#zoom");
const travel = document.querySelector("#travel");
const pause = document.querySelector("#pause");
const repeat = document.querySelector("#repeat");
const scrub = document.querySelector("#scrub");
const state = document.querySelector("#view-state");
const project = Lab.queryId ? AssetCatalog.projects.find(p => p.id === Lab.queryId)
  : AssetCatalog.projects.find(p => p.party === "party.html");
const scene = new URLSearchParams(location.search).get("scene");
const rescueScenes = {
  quarry: ["石切り場のボロとダン", "異なる方向から荷馬車へ向かう2人の歩行", "SE"],
  lake: ["鏡の湖のゴヘイとミツ", "同じ道を渡る父子の歩幅を比較", "W"],
  wolves: ["灰色の狼のロウとキヌ", "毛皮の外套と頭巾をまとった2人の歩幅を石畳で比較", "SW"],
};
const rescue = Object.hasOwn(rescueScenes, scene);
const encounter = project?.encounters?.find(entry => entry.id === scene);
let relief;
let snowFloor;
let packHeadings;
const roster = encounter ? [...new Set(encounter.members)].map(id=>Lab.members(project).find(a=>a.id===id)) :
  project ? Lab.members(project).filter(a => a.partyPreview &&
  (rescue ? a.rescueScene === scene : a.subtype === "adventurer")) : [];
if (project) {
  const back = document.querySelector("#project-back");
  back.href = Lab.projectUrl(project);
  back.textContent = project.name;
  document.title = project.name + " 隊列プレビュー | SpriteStack Asset Lab";
}
document.querySelector('[data-member="all"]').textContent = roster.length + "人を並べる";
document.querySelector(".roster").innerHTML = roster.map(asset =>
  `<article><button data-member="${asset.id}" aria-pressed="false">${Lab.thumb(asset)}
    <span><small>${asset.name}</small><strong>${asset.displayName}</strong><em>${asset.role}</em></span></button>
    <div>${asset.views.filter(v => v.gif).map(v =>
      `<a href="${asset.directory + v.gif}">${v.label} GIF</a>`).join("")}</div></article>`).join("");
Lab.paintThumbs(document.querySelector(".roster"));
const directions = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"];
const east = {S: 0, SW: -Math.SQRT1_2, W: -1, NW: -Math.SQRT1_2, N: 0, NE: Math.SQRT1_2, E: 1, SE: Math.SQRT1_2};
const south = {S: 1, SW: Math.SQRT1_2, W: 0, NW: -Math.SQRT1_2, N: -1, NE: -Math.SQRT1_2, E: 0, SE: Math.SQRT1_2};
let actors = [];
let member = "all", dir = encounter?.direction || (rescue ? rescueScenes[scene][2] : "S"), motion = "breathe", playing = true;
let time = 0, previous = null, lastDraw = "";
if (matchMedia("(max-width: 680px)").matches) {
  zoom.value = matchMedia("(max-width: 460px)").matches ? "1" : "2";
}
if (encounter) {
  document.title = encounter.title+" | SpriteStack Asset Lab";
  document.querySelector(".intro h1").textContent = encounter.title;
  document.querySelector(".intro p").replaceChildren();
  for (const entry of project.encounters.filter(e=>e!==encounter)) {
    const link = document.createElement("a");
    link.href = "party.html?scene="+entry.id;
    link.textContent = entry.title;
    document.querySelector(".intro p").append(link, "　");
  }
  document.querySelector("#party-label").textContent = "比較する素材";
  document.querySelector('[data-member="all"]').textContent = "全員を並べる";
  field.setAttribute("aria-label",encounter.title);
  zoom.value = "1";
  travel.checked = true;
  if (encounter.showStill) {
    const button = document.createElement("button");
    button.dataset.motion = "idle";
    button.textContent = "静止";
    button.setAttribute("aria-pressed","false");
    document.querySelector('[data-motion="breathe"]').before(button);
    document.querySelector('[data-motion="walk"]').textContent = "移動";
  }
  if (encounter.floors) {
    const label = document.createElement("label");
    snowFloor = document.createElement("input");
    snowFloor.type = "checkbox";
    snowFloor.checked = new URLSearchParams(location.search).get("floor") === "snow";
    snowFloor.onchange = () => { lastDraw = ""; draw(); };
    label.append(snowFloor, " 雪面を表示");
    travel.closest(".transport").prepend(label);
  }
  if (encounter.turns) {
    const label = document.createElement("label");
    packHeadings = document.createElement("input");
    packHeadings.type = "checkbox";
    packHeadings.onchange = () => { lastDraw = ""; draw(); };
    label.append(packHeadings, " 各個体の向きをずらす");
    travel.closest(".transport").prepend(label);
  }
  if (scene === "pass") {
    const label = document.createElement("label");
    relief = document.createElement("input");
    relief.type = "checkbox";
    relief.checked = true;
    relief.onchange = () => { lastDraw = ""; };
    label.append(relief," 高低差を表示");
    travel.closest(".transport").prepend(label);
  }
}
if (rescue) {
  const [title, description] = rescueScenes[scene];
  document.title = title + " | SpriteStack Asset Lab";
  document.querySelector(".intro h1").textContent = title;
  document.querySelector(".intro p").textContent = description;
  document.querySelector("#party-label").textContent = scene === "wolves" ? "護衛対象" : "救助する住民";
  field.setAttribute("aria-label", title + "の床面歩行");
  document.querySelector('[data-motion="attack"]').remove();
  document.querySelector(".attack-controls").remove();
  zoom.value = "1";
  travel.checked = true;
}

function buttons(attribute, value) {
  document.querySelectorAll("[data-" + attribute + "]").forEach(button =>
    button.setAttribute("aria-pressed", String(button.dataset[attribute] === value)));
}

async function readActor(asset, index) {
  const {id, directory: folder} = asset;
  await new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.onload = resolve;
    script.onerror = () => reject(new Error(asset.partyPreview));
    script.src = folder + asset.partyPreview;
    document.head.append(script);
  });
  const rest = window.spriteStackLayouts[new URL(folder, document.baseURI).href];
  const clips = await Promise.all(Object.keys(rest.clips).map(async mode => {
    const view = asset.views.find(v => v.id === mode);
    return [mode, {...rest.clips[mode], sheet: await Lab.loadImage(folder + view.sheet)}];
  }));
  const actor = {id, name: asset.displayName, camera: rest.camera, turn: scene === "quarry" ? 2*index : 0,
    clips: Object.fromEntries(clips), mode: "breathe", start: 0, startFrame: 0, stopAt: null,
    step: 0, groundX: 0, groundY: 0};
  if (encounter?.showStill) {
    const sheet = await Lab.loadImage(folder+asset.thumbnail);
    const pad = (sheet.height - actor.clips.breathe.cell[0])/2;
    actor.clips.idle = {sheet, rows:asset.directions, columns:1, fps:1, cell:[sheet.height,sheet.height],
      anchor:actor.clips.breathe.anchor.map(v=>v+pad)};
  }
  return actor;
}

function facing(actor) {
  const turn = (packHeadings && !packHeadings.checked) ? 0 : actor.turn;
  return directions[(directions.indexOf(dir) + (member === "all" ? turn : 0) + 8) % 8];
}

// Place a sole's local offset on the same projected floor as the sprite.
function shiftRoot(actor, delta, sign) {
  const d = facing(actor), [x,y] = delta;
  const density = sign * actor.camera.pixels_per_unit;
  actor.groundX += density*(x*south[d] + y*east[d]);
  actor.groundY += density*(-x*east[d] + y*south[d])*Math.sin(actor.camera.pitch_deg*Math.PI/180);
}

for (const facing of directions) {
  const button = document.createElement("button");
  button.dataset.direction = facing;
  button.textContent = facing;
  button.setAttribute("aria-pressed", String(facing === dir));
  document.querySelector("#directions").append(button);
}

function begin(actor, mode, frame = 0, start = time) {
  actor.mode = mode;
  actor.start = start;
  actor.startFrame = frame;
  actor.step = frame;
  actor.stopAt = null;
  actor.brakeDelta = null;
}

function changeMotion(value, restart = false) {
  if (value === motion && !restart) return;
  motion = value;
  for (const actor of actors) {
    if (value === "walk") {
      // Rescue walkers enter on the right support foot; adventurers start at heel contact.
      if (actor.mode !== value) {
        const start = (rescue || encounter) && actor.clips.walk.stopping_poses?.find(p => p.support === "R");
        if (start && travel.checked) shiftRoot(actor, start.root_delta_xyz, -1);
        begin(actor, value, start ? start.after_frame : (actor.clips.walk.stance?.R[0] ?? 0));
      }
      actor.stopAt = null;
      actor.brakeDelta = null;
    } else if (playing && actor.mode === "walk") {
      const walk = actor.clips.walk;
      const stops = rescue || encounter || value === "attack" ? walk.stopping_poses : null;
      // A flyer can finish its wingbeat at the open-wing boundary without a foot correction.
      const bothFeet = walk.stance ? walk.stance.R.filter(i => walk.stance.L.includes(i)) : [0];
      const phase = (time-actor.start)*walk.fps + actor.startFrame;
      let next = Math.floor(phase);
      actor.brakeDelta = null;
      if (stops?.length) {
        while (!stops.some(s => s.after_frame === next % walk.columns)) next++;
        actor.brakeDelta = stops.find(s => s.after_frame === next % walk.columns).root_delta_xyz;
        next++;
      } else {
        while (!bothFeet.includes(next % walk.columns)) next++;
      }
      actor.stopAt = Math.max(time, actor.start + (next-actor.startFrame)/walk.fps);
    } else if (value === "attack" || actor.mode !== value) begin(actor, value);
  }
  buttons("motion", value);
  travel.disabled = value !== "walk";
  updateState();
}

function updateState() {
  lastDraw = "";
  const who = member === "all" ? actors.length+"人の隊列" : actors.find(a => a.id === member)?.name;
  state.textContent = [who, dir, {idle:"静止", walk: encounter?.showStill ? "移動" : "歩行", breathe: "待機", attack: "攻撃"}[motion]].filter(Boolean).join("  /  ");
}

document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button || !actors.length) return;
  if (button.dataset.motion) changeMotion(button.dataset.motion, button.dataset.motion === "attack");
  if (button.id === "replay") {
    setPlaying(true);
    repeat.checked = false;
    changeMotion("attack", true);
  }
  if (button.dataset.direction) {
    dir = button.dataset.direction;
    buttons("direction", dir);
    updateState();
  }
  if (button.dataset.member) {
    member = button.dataset.member;
    buttons("member", member);
    updateState();
    draw();
  }
  if (button === pause) {
    setPlaying(!playing);
  }
});

function setPlaying(value) {
  playing = value;
  previous = null;
  pause.textContent = playing ? "一時停止" : "再生";
  pause.setAttribute("aria-pressed", String(!playing));
  lastDraw = "";
}

repeat.addEventListener("change", () => {
  if (repeat.checked && actors.length) {
    setPlaying(true);
    changeMotion("attack", true);
  }
});

scrub.addEventListener("input", () => {
  if (!actors.length) return;
  setPlaying(false);
  changeMotion("attack", true);
  for (const actor of actors) {
    const durations = actor.clips.attack.durations_ms;
    const index = Math.min(Number(scrub.value)-1, durations.length-1);
    const elapsed = durations.slice(0, index).reduce((a, b) => a+b, 0);
    begin(actor, "attack", 0, time-elapsed/1000);
  }
  draw();
});

travel.addEventListener("change", () => {
  for (const actor of actors) {
    actor.groundX = 0;
    actor.groundY = 0;
  }
  lastDraw = "";
});
zoom.addEventListener("change", () => { lastDraw = ""; });
new ResizeObserver(() => {
  field.width = Math.max(1, field.clientWidth);
  field.height = Math.max(1, field.clientHeight);
  lastDraw = "";
}).observe(field);

// A repeating patch of weathered paving. Draw and scroll it in the same pixel space as the feet.
const paving = document.createElement("canvas");
paving.width = 192;
paving.height = 96;
const stones = paving.getContext("2d");
stones.fillStyle = "#94a08a";
stones.fillRect(0, 0, 192, 96);
let seed = 407;
function random() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
const shades = ["#a8b099","#acb49d","#a6ae98","#a3ad94","#b1b6a0"];
for (let y=0; y<96; y+=12) {
  const offset = y % 24 ? 16 : 0;
  for (let x=-offset; x<192; x+=32) {
    stones.fillStyle = shades[Math.floor(random()*shades.length)];
    stones.fillRect(x+1, y+1, 31, 11);
    stones.fillStyle = "#b7bca5";
    stones.fillRect(x+2, y+1, 19+Math.floor(random()*9), 1);
    stones.fillStyle = "#99a58e";
    stones.fillRect(x+2, y+11, 10+Math.floor(random()*18), 1);
    if (random()>.48) {
      const u=x+3+Math.floor(random()*22), v=y+3+Math.floor(random()*6);
      stones.fillRect(u, v, 2, 1);
    }
    if (random()>.72) {
      stones.fillStyle = "#859878";
      stones.fillRect(x, y+9, 2, 3);
      stones.fillRect(x+2, y+10, 1, 2);
    }
  }
}
const pattern = ctx.createPattern(paving, "repeat");
let snowPattern;
if (scene === "snowfield" || snowFloor || encounter?.terrain) {
  const snow = paving.cloneNode();
  const surface = snow.getContext("2d");
  const ice = encounter?.terrain === "ice";
  surface.fillStyle=ice ? "#a3cbd6" : "#d4dfe0";
  surface.fillRect(0,0,192,96);
  for (let i=0;i<65;i++) {
    const x=Math.floor(random()*192), y=Math.floor(random()*96);
    surface.fillStyle=ice ? (i%2 ? "#97bece" : "#c1dfe2") : (i%2 ? "#c6d8dc" : "#e7eded");
    surface.fillRect(x,y,2+Math.floor(random()*8),1);
  }
  if (ice) {
    surface.strokeStyle="#bcdce2";
    surface.beginPath();
    surface.moveTo(0,64); surface.lineTo(31,52); surface.lineTo(48,54); surface.lineTo(63,46);
    surface.moveTo(31,52); surface.lineTo(38,45); surface.stroke();
  }
  snowPattern = ctx.createPattern(snow, "repeat");
}
let granary;
if (scene === "granary") {
  Lab.loadImage("assets/rice_granary/idle.png").then(image=>{granary=image;lastDraw="";});
}
function ground(w, h, dx, dy) {
  ctx.save();
  ctx.translate(-dx, -dy);
  ctx.fillStyle = scene === "snowfield" || snowFloor?.checked || encounter?.terrain ? snowPattern : pattern;
  ctx.fillRect(dx, dy, w+1, h+1);
  ctx.restore();
  if (relief?.checked) {
    // Each strip is one projected pixel higher on the stone ramp. The same
    // world-space profile sets the feet below, including as walkers cross it.
    for (let rise=1; rise<=14; rise++) {
      const edge = x => h/2+25+(x-w/2+dx-20-3*rise)/1.5-rise-dy;
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(0,0); ctx.lineTo(w,0); ctx.lineTo(w,edge(w)); ctx.lineTo(0,edge(0));
      ctx.closePath(); ctx.clip();
      ctx.translate(-dx,-dy-rise);
      ctx.fillStyle=pattern;
      ctx.fillRect(dx,dy+rise,w+1,h+1);
      ctx.fillStyle = rise===14 ? "#d8d6bd38" : "#46504b3d";
      ctx.fillRect(dx,dy+rise,w+1,h+1);
      ctx.restore();
    }
  }
  if (granary) {
    const cell = granary.height;
    const x = wrap(w/2-85-dx,w,cell), y = wrap(h/2+5-dy,h,cell);
    ctx.drawImage(granary,cell,0,cell,cell,Math.round(x)-56,Math.round(y)-88,cell,cell);
  }
}

function paintActor(actor, column, x, y) {
  const clip = actor.clips[actor.mode];
  const row = clip.rows.indexOf(facing(actor));
  const [w, h] = clip.cell;
  const [ax, ay] = clip.anchor;
  ctx.fillStyle = "#52634f55";
  ctx.fillRect(x-9, y-1, 18, 3);
  ctx.fillRect(x-6, y+2, 12, 1);
  const still = actor.mode === "idle";
  ctx.drawImage(clip.sheet, (still ? row : column)*w, (still ? 0 : row)*h, w, h, x-ax, y-ay, w, h);
}

function paintTarget(actor, x, y, units) {
  const d = facing(actor), k = actor.camera.pixels_per_unit;
  const vertical = k * Math.sin(actor.camera.pitch_deg * Math.PI / 180);
  const corners = [[-.5,.5],[.5,.5],[.5,1.5],[-.5,1.5]];
  ctx.beginPath();
  for (const [i,[a,b]] of corners.entries()) {
    const px = Math.round(x + units*k*(a*south[d] + b*east[d]));
    const py = Math.round(y + units*vertical*(-a*east[d] + b*south[d]));
    if (i === 0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
  }
  ctx.closePath();
  ctx.fillStyle = "#d3ad724c";
  ctx.fill();
  ctx.strokeStyle = "#77694f";
  ctx.stroke();
}

function advance(actor, until) {
  if (actor.mode !== "walk") return;
  const clip = actor.clips.walk;
  const step = Math.floor((until-actor.start)*clip.fps + 1e-8) + actor.startFrame;
  if (travel.checked) {
    shiftRoot(actor, [0,(step-actor.step)*clip.suggested_forward_per_frame_model_units], 1);
  }
  actor.step = step;
}

function wrap(position, viewport, padding) {
  const span = viewport + 2*padding;
  return ((position+padding)%span+span)%span-padding;
}

function draw() {
  const scale = Number(zoom.value);
  const w = field.width / scale, h = field.height / scale;
  const shown = member === "all" ? actors : actors.filter(a=>a.id===member).slice(0,1);
  if (!shown.length) return;
  for (const actor of actors) {
    // A shortened last step replaces the normal advance on the handoff boundary.
    const lastWalk = actor.stopAt === null ? time : actor.stopAt-(actor.brakeDelta ? 1e-6 : 0);
    advance(actor, Math.min(time, lastWalk));
    if (actor.stopAt !== null && time >= actor.stopAt) {
      if (actor.brakeDelta && travel.checked) {
        shiftRoot(actor, actor.brakeDelta, 1);
      }
      begin(actor, motion, 0, actor.stopAt);
    }
    if (actor.mode === "attack") {
      const total = actor.clips.attack.durations_ms.reduce((a,b) => a+b, 0)/1000;
      if (time >= actor.start + total) begin(actor, "breathe", 0, actor.start + total);
    }
  }
  if (motion === "attack" && shown.every(a => a.mode === "breathe" && a.stopAt === null)) {
    changeMotion(repeat.checked ? "attack" : "breathe", true);
  }
  const frames = shown.map(actor => {
    const clip = actor.clips[actor.mode];
    if (actor.mode === "walk") return actor.step % clip.columns;
    if (actor.mode === "attack") {
      let elapsed = (time - actor.start)*1000 + 1e-6;
      for (let i=0; i<clip.columns-1; i++) {
        if (elapsed < clip.durations_ms[i]) return i;
        elapsed -= clip.durations_ms[i];
      }
      return clip.columns-1;
    }
    return (Math.floor((time-actor.start)*clip.fps)+actor.startFrame) % clip.columns;
  });
  // Follow the first visible walker. Other walkers advance by their own stride at each PNG change.
  const camX = Math.round(shown[0].groundX), camY = Math.round(shown[0].groundY);
  const positions = shown.map(a => [Math.round(a.groundX), Math.round(a.groundY)]);
  const stamp = [field.width,field.height,scale,member,dir,motion,shown.map(a=>a.mode),frames,positions].join("/");
  if (stamp === lastDraw) return;
  lastDraw = stamp;
  if (!rescue) scrub.max = Math.max(...shown.map(a => a.clips.attack.columns));
  const attacking = shown.filter(a => a.mode === "attack").sort((a,b) => b.clips.attack.columns-a.clips.attack.columns)[0];
  if (attacking) scrub.value = frames[shown.indexOf(attacking)]+1;
  ctx.setTransform(scale,0,0,scale,0,0);
  ctx.imageSmoothingEnabled = false;
  ground(w,h,camX,camY);
  const edge = Math.min(44, w/4);
  const spacing = Math.min(encounter?.spacing ?? (scene==="granary" ? 29 : 87), (w-2*edge)/Math.max(1, shown.length-1));
  const placed = shown.map((actor,i) => {
    const x = w/2 + (i-(shown.length-1)/2)*spacing + positions[i][0]-camX;
    const lane = member==="all" ? (encounter?.lanes?.[i] ?? (scene==="granary" ? (i%2)*6 : 0)) : 0;
    const elevation = relief?.checked ? Math.min(14,Math.max(0,
      (x-w/2+camX-1.5*(lane+positions[i][1])-20)/3)) : 0;
    const y = Math.min(h-3, h/2+25) + lane + positions[i][1]-camY-elevation;
    return {actor, frame:frames[i], x:Math.round(wrap(x,w,32)), y:Math.round(wrap(y,h,64))};
  }).sort((a,b)=>a.y-b.y);
  if (encounter?.targetCellUnits) {
    for (const p of placed.filter(p=>p.actor.mode==="attack")) {
      paintTarget(p.actor,p.x,p.y,encounter.targetCellUnits);
    }
  }
  placed.forEach(p=>paintActor(p.actor,p.frame,p.x,p.y));
  document.querySelector("#frame").textContent = shown.map((a,i) => {
    const clip = a.clips[a.mode];
    return (encounter ? "" : a.name)+(rescue ? " "+facing(a) : "")+" "+(frames[i]+1)+"/"+clip.columns+(clip.phase_names ? " "+clip.phase_names[frames[i]] : "");
  }).join("  ·  ");
}

function tick(now) {
  if (previous !== null && playing) time += (now-previous)/1000;
  previous = now;
  draw();
  requestAnimationFrame(tick);
}
document.addEventListener("visibilitychange", () => { previous = null; });
Promise.all(roster.map(readActor)).then(result => {
  actors = encounter ? encounter.members.map((id,i)=>({...result.find(a=>a.id===id),turn:encounter.turns?.[i] ?? 0})) : result;
  if (!actors.length) {
    state.textContent = "隊列に対応した冒険者は未登録です。";
    return;
  }
  updateState();
  requestAnimationFrame(tick);
}).catch(error => {
  state.textContent = "素材を読み込めません。assets 内の画像と再生データを確認してください。";
  console.error(error);
});
