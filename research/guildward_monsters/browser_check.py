"""Exercise the project gallery, sloped pass, mixed granary group and snowy floor in Chrome."""
import argparse
import base64
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from research.guildward_monsters.build import IDS
from spritestack.character import load_character
from spritestack.rig import Biped

HERE = Path(__file__).parent
DIRECTIONS = "S SW W NW N NE E SE".split()

def gallery(page, url, name, motion=None):
    root = Path("docs/assets")/name
    page.goto(url+"/projects.html?id=guildward")
    section = page.locator(".project-section").filter(has=page.get_by_role("heading",name="モンスター",exact=True))
    section.locator(f'a.asset-card[href="viewer.html?id={name}"]').click()
    page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
    page.select_option("#scale","1")
    layouts = {"idle":json.loads((root/"metadata.json").read_bytes())["neutral"]}
    for mode in ("breathe","walk","attack"):
        layouts[mode] = json.loads((root/(mode+".json")).read_bytes())["animations"][mode]
    anchor = [max(l["anchor"][axis] for l in layouts.values()) for axis in (0,1)]
    for mode,layout in layouts.items():
        if motion and mode != motion:
            continue
        count = layout.get("columns",1)
        page.locator(f'[data-motion="{mode}"]').click()
        page.wait_for_function(f"document.querySelector('#frame').textContent.endsWith(' / {count}')")
        page.evaluate((HERE/"gallery_check.js").read_text(encoding="utf-8"),
                      dict(id=name,mode=mode,layout=layout,anchor=anchor))
    if motion in (None,"attack"):
        page.click("#replay")
        page.wait_for_selector('[data-motion="breathe"][aria-pressed="true"]')
    print(name,motion or "all motions","all directions at 1x, native sheet matches",flush=True)

def poses(name,work):
    if name != "gard":
        return json.loads((work/name/"all/joints.json").read_bytes())
    rig = Biped(load_character(Path("characters/gard/character.json")))
    return {mode:[{j:p.tolist() for j,p in rig.pose(mode,i)[0].items()} for i in range(count)]
            for mode,count in (("rest",1),("walk",6))}

def capture(page):
    raw=page.evaluate("""() => {
        const cut=document.createElement('canvas');
        cut.width=280; cut.height=112;
        cut.getContext('2d').drawImage(field, Math.floor(field.width/2)-140,
          Math.floor(field.height/2)-70,280,112,0,0,280,112);
        return cut.toDataURL().split(',')[1];
    }""")
    return Image.open(BytesIO(base64.b64decode(raw))).convert("RGB")

def floor(page,url,work,out):
    probe=(HERE.parents[0]/"guildhall/rescue_walk/floor_check.js").read_text(encoding="utf8")
    strips=[]
    for scene in ("pass","granary","snowfield"):
        page.goto(url+"/projects.html?id=guildward")
        page.locator(f'a[href="party.html?scene={scene}"]').click()
        page.wait_for_function("typeof actors!=='undefined' && actors.length>0")
        ids = page.evaluate("actors.map(a=>a.id)")
        assert ids == {"pass":["gard","goblin","archer"],"granary":["goblin","raider"]*2,
                       "snowfield":["goblin","raider","snowgob"]}[scene]
        assert page.locator("#zoom").input_value()=="1"
        if scene=="pass":
            for d in ("SW","NW","NE","SE"):
                page.click(f'[data-direction="{d}"]')
                page.evaluate("draw()")
                if d=="SW": strips.append(capture(page))
            page.click("#replay")
            page.wait_for_function("actors.every(a=>a.mode==='breathe')")
            page.uncheck('label:has-text("高低差を表示") input')
        if scene=="granary":
            page.wait_for_function("Boolean(granary)")
            page.click('[data-motion="walk"]')
            page.wait_for_function("actors.every(a=>a.step>=9)")
            strips.append(capture(page))
            assert page.evaluate("actors.every(a=>a.groundX<0 && facing(a)==='W')")
            page.click('[data-motion="breathe"]')
            page.wait_for_function("actors.every(a=>a.mode==='breathe')")
        else:
            if scene=="snowfield":
                page.click('[data-motion="walk"]')
                page.wait_for_function("actors.every(a=>a.step>=8)")
                strips.append(capture(page))
                page.click('[data-motion="breathe"]')
                page.wait_for_function("actors.every(a=>a.mode==='breathe')")
            data={n:poses(n,work) for n in ids}
            for moving, views in ((False,["S"]),(True,DIRECTIONS)):
                print(scene,page.evaluate(probe,dict(poses=data,moving=moving,views=views)),flush=True)
    result=Image.new("RGB",(280,112*len(strips)))
    for i,im in enumerate(strips):
        result.paste(im,(0,i*112))
    result.save(out/"encounters.png")
    party=Path("docs/party.html").resolve().as_uri()
    for suffix,length in (("?scene=pass",3),("?scene=granary",4),("?scene=snowfield",3),("?scene=wolves",2),("",5)):
        page.goto(party+suffix)
        page.wait_for_function(f"typeof actors!=='undefined' && actors.length==={length}")
        for mode in (("walk","breathe") if "wolves" in suffix else ("walk","attack","breathe")):
            page.click(f'[data-motion="{mode}"]')
            page.wait_for_function("m=>actors.every(a=>a.mode===m)",arg=mode)
    print("file:// encounters, escort and adventurer rosters PASS",flush=True)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url",required=True)
    p.add_argument("--browser",required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--only",choices=("floor",*IDS))
    p.add_argument("--motion",choices=("idle","breathe","walk","attack"),help="check a single gallery motion")
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser)
        page=browser.new_page(viewport={"width":1050,"height":840},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        if args.only in (None,"floor"):
            floor(page,args.url,args.work,args.out)
        for name in IDS:
            if args.only in (None,name): gallery(page,args.url,name,args.motion)
        if errors:raise AssertionError(errors)
        print("PASS Chrome", browser.version,flush=True)
        browser.close()
