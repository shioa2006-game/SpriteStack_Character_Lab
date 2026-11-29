"""Check the rescue walkers in the gallery and on the paving, then record the lake pair."""
import argparse
import base64
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from research.guildhall.staff.browser_check import DIRECTIONS, PLAYBACK

SCENES = {"lake": ("fisher", "mitsu"), "quarry": ("miner", "dan")}


def record_pair(page, out):
    # Drive the actual preview at its authored frame boundaries. Both legs start
    # at rest and use the player's normal start and stop controls.
    data = page.evaluate("""() => {
        const cut=document.createElement('canvas');
        cut.width=264; cut.height=68;
        const g=cut.getContext('2d'), frames=[];
        const fps=actors[0].clips.walk.fps;
        if (!actors.every(a=>a.clips.walk.fps===fps)) throw Error('pair cadence');
        const capture=()=>{
            draw();
            // Keep the crop fixed to the paving while the preview camera follows Gohei.
            const x=Math.round(field.width/2-cut.width/2)-Math.round(actors[0].groundX);
            const y=Math.round(field.height/2-30)-Math.round(actors[0].groundY);
            g.drawImage(field,x,y,cut.width,cut.height,0,0,cut.width,cut.height);
            frames.push(cut.toDataURL().split(',')[1]);
        };
        travel.checked=true;
        travel.dispatchEvent(new Event('change'));
        for (const d of ['W','E']) {
            document.querySelector('[data-direction="'+d+'"]').click();
            changeMotion('breathe');
            capture();
            time+=1/fps;
            changeMotion('walk');
            for (let i=0;i<18;i++) { capture(); time+=1/fps; }
            draw();
            changeMotion('breathe');
            do {capture(); time+=1/fps;} while(actors.some(a=>a.mode==='walk'));
        }
        return {frames,fps};
    }""")
    frames = [Image.open(BytesIO(base64.b64decode(s))).convert("RGB") for s in data["frames"]]
    ticks = [round(i*100/data["fps"]) for i in range(len(frames)+1)]
    frames[0].save(out, save_all=True, append_images=frames[1:], disposal=1, loop=0,
                   duration=[10*(b-a) for a,b in zip(ticks,ticks[1:])])


def check(url, executable, work, out):
    out.mkdir(parents=True, exist_ok=True)
    probe = Path(__file__).with_name("floor_check.js").read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable)
        page = browser.new_page(viewport={"width":1000,"height":860}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        for scene, ids in SCENES.items():
            page.goto(url+"/projects.html?id=guildward")
            page.locator(f'a[href="party.html?scene={scene}"]').click()
            page.wait_for_url("**/party.html?scene="+scene)
            page.wait_for_function("typeof actors !== 'undefined' && actors.length===2")
            assert page.evaluate("actors.map(a=>a.id)") == list(ids)
            assert page.evaluate("actors.map(a=>facing(a))") == (["W","W"] if scene=="lake" else ["SE","SW"])
            assert page.locator("#zoom").input_value() == "1"
            poses = {i: json.loads((work/i/"motion/joints.json").read_bytes()) for i in ids}
            for moving, views in [(False, ["S"]), (True, DIRECTIONS)]:
                print(scene, page.evaluate(probe, dict(poses=poses,moving=moving,views=views)), flush=True)
            if scene == "lake":
                record_pair(page, out/"lake-walk.gif")
            for name in ids:
                page.goto(url+"/projects.html?id=guildward")
                npc = page.locator(".project-section").filter(has=page.get_by_role("heading", name="NPC", exact=True))
                npc.locator(f'a.asset-card[href="viewer.html?id={name}"]').click()
                page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
                page.select_option("#scale","1")
                for mode,count in (("idle",1),("breathe",4),("walk",6)):
                    page.locator(f'[data-motion="{mode}"]').click()
                    page.wait_for_function(f"document.querySelector('#frame').textContent.endsWith(' / {count}')")
                    page.evaluate(PLAYBACK,dict(id=name,mode=mode,columns=count,directions=DIRECTIONS))
                page.locator('[data-motion="breathe"]').click()
                print(name,"gallery: all 8 views at 1x, three real-time cycles",flush=True)
        # Verify disk loading and that the adventurer roster can still walk and attack.
        party = (Path("docs/party.html").resolve()).as_uri()
        for suffix in ("?scene=quarry","?scene=lake",""):
            page.goto(party+suffix)
            page.wait_for_function("typeof actors !== 'undefined' && actors.length>0")
            assert len(page.evaluate("actors.map(a=>a.id)")) == (2 if suffix else 5)
            for mode in (("walk","breathe") if suffix else ("walk","attack","breathe")):
                page.locator(f'[data-motion="{mode}"]').click()
                page.wait_for_function("m=>actors.every(a=>a.mode===m)",arg=mode)
        if errors:
            raise RuntimeError(errors)
        print("PASS",browser.version,"HTTP gallery, moving floor and file:// party",flush=True)
        browser.close()


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",required=True)
    parser.add_argument("--browser",required=True)
    parser.add_argument("--work",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    check(args.url.rstrip("/"),args.browser,args.work,args.out)
