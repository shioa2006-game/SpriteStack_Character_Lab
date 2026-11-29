"""Review both published escorts in the gallery, the guild and the moving floor."""
import argparse
import base64
import json
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from research.guildhall.staff.browser_check import DIRECTIONS, PLAYBACK

IDS = ("rou", "kinu")

def image_from_canvas(data):
    return Image.open(BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGB")

def record_floor(page, target):
    # Sample a 1x crop at 1/40 s, a common boundary for the 8 and 10 fps clips.
    frames = page.evaluate("""() => {
        document.querySelector('[data-direction="W"]').click();
        const crop=document.createElement('canvas'), g=crop.getContext('2d');
        crop.width=244; crop.height=68;
        const frames=[];
        const start=time;
        for (let i=0;i<=120;i++) {
            time=start+i/40;
            draw();
            if (i===12) changeMotion('walk');
            if (i===106) changeMotion('breathe');
            draw();
            const x=Math.round(field.width/2-142-actors[0].groundX);
            const y=Math.round(field.height/2-30-actors[0].groundY);
            g.drawImage(field,x,y,244,68,0,0,244,68);
            frames.push(crop.toDataURL());
        }
        if (!actors.every(a=>a.mode==='breathe')) throw Error('stop');
        return frames;
    }""")
    images = [image_from_canvas(f) for f in frames]
    ticks = [round(i*100/40) for i in range(len(images)+1)]
    images[0].save(target, save_all=True, append_images=images[1:], disposal=1, loop=0,
                   duration=[10*(b-a) for a,b in zip(ticks,ticks[1:])])

def check(url, executable, work, out):
    out.mkdir(exist_ok=True, parents=True)
    probe = (Path(__file__).parents[1]/"rescue_walk/floor_check.js").read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable)
        page = browser.new_page(viewport={"width":1100,"height":840}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status>=400 else None)
        page.goto(url+"/guildhall.html")
        page.locator("#wolves").click()
        page.wait_for_function("document.querySelector('#status').textContent.includes('32×16')")
        assert not page.is_checked("#labels") and page.is_checked("#breathing")
        assert page.locator("#room").bounding_box()["width"] == 420
        guild = page.locator("#room").evaluate("""async canvas => {
            const frames = [];
            const deadline = performance.now()+5700;
            while (frames.length<13 && performance.now()<deadline) {
                const f=canvas.toDataURL();
                if (frames.at(-1)!==f) frames.push(f);
                await new Promise(requestAnimationFrame);
            }
            if (frames.length!==13 || !frames.every((f,i)=>f===frames[i%4]))
                throw Error('guild idle playback');
            return frames[0];
        }""")
        image_from_canvas(guild).save(out/"guildhall.png")
        print("guild: 420 x 258, three cycles, names off",flush=True)
        page.goto(url+"/projects.html?id=guildward")
        page.locator('a[href="party.html?scene=wolves"]').click()
        page.wait_for_function("typeof actors!=='undefined' && actors.length===2")
        assert page.evaluate("actors.map(a=>a.id)") == list(IDS)
        assert page.locator("#zoom").input_value() == "1"
        poses = {key: json.loads((work/key/"motion/joints.json").read_bytes()) for key in IDS}
        for moving, views in [(False, ["S"]), (True, DIRECTIONS)]:
            print("floor",page.evaluate(probe,dict(poses=poses, moving=moving, views=views)),flush=True)
        record_floor(page, out/"paving-walk.gif")
        for key in IDS:
            page.goto(url+"/projects.html?id=guildward")
            section = page.locator(".project-section").filter(has=page.get_by_role("heading", name="NPC", exact=True))
            section.locator(f'a.asset-card[href="viewer.html?id={key}"]').click()
            page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
            page.select_option("#scale","1")
            for mode,count in (("idle",1), ("breathe",4), ("walk",6)):
                page.locator(f'[data-motion="{mode}"]').click()
                page.wait_for_function(f"document.querySelector('#frame').textContent.endsWith(' / {count}')")
                page.evaluate(PLAYBACK,dict(id=key, mode=mode, columns=count, directions=DIRECTIONS))
            print(key, "gallery: 8 directions, 1x, three real-time cycles",flush=True)
        party = Path("docs/party.html").resolve().as_uri()
        for query, expected in [("?scene=wolves",list(IDS)), ("?scene=quarry",["miner","dan"]),
                                ("?scene=lake",["fisher","mitsu"]), ("",None)]:
            page.goto(party+query)
            page.wait_for_function("typeof actors!=='undefined' && actors.length>0")
            ids = page.evaluate("actors.map(a=>a.id)")
            assert ids == expected if expected else len(ids)==5
            for mode in (("walk","breathe") if expected else ("walk","attack","breathe")):
                page.locator(f'[data-motion="{mode}"]').click()
                page.wait_for_function("m=>actors.every(a=>a.mode===m)",arg=mode)
        if errors:
            raise RuntimeError(errors)
        print("PASS", browser.version, "HTTP gallery and floor, file:// rosters",flush=True)
        browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--browser", required=True)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    check(args.url.rstrip("/"), args.browser, args.work, args.out)
