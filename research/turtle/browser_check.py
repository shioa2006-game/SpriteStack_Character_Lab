"""Run the label-free board and individual clips in Chrome at native size and authored speed."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from monsters.biped import ROOT,read
from objects.bake import DIRECTIONS

HERE=Path(__file__).parent
PUBLIC=ROOT/"docs/assets/turtle"


def gallery(page,url):
    page.goto(url+"/projects.html?id=guildward")
    page.locator('a.asset-card[href="viewer.html?id=turtle"]').click()
    page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
    page.select_option("#scale","1")
    checker=(ROOT/"research/guildward_monsters/gallery_check.js").read_text("utf8")
    for mode in ("idle","overturned","breathe","walk","attack","flip","struggle","right"):
        page.click(f'[data-motion="{mode}"]')
        static=mode in ("idle","overturned")
        l=read(PUBLIC/(("metadata" if mode=="idle" else mode)+".json"))
        l=l["neutral"] if static else l["animations"][mode]
        page.wait_for_function("n=>document.querySelector('#frame').textContent.endsWith(' / '+n)",arg=l.get("columns",1))
        if mode=="overturned":
            # The shared static probe reads a horizontal compass sheet.
            page.evaluate(checker.replace('mode === "idle"','mode === "overturned"'),
                          dict(id="turtle",mode=mode,layout=l,anchor=l["anchor"]))
        else:
            page.evaluate(checker,dict(id="turtle",mode=mode,layout=l,anchor=l["anchor"]))
        print("PASS native gallery",mode,"x 8",flush=True)
    for mode,after in (("flip","struggle"),("right","breathe"),("attack","breathe")):
        page.click(f'[data-motion="{mode}"]')
        page.click("#replay")
        page.wait_for_selector(f'[data-motion="{after}"][aria-pressed=true]')


def image_of(raw):
    return Image.open(BytesIO(base64.b64decode(raw))).convert("RGB")


def board(page,url,out):
    page.goto(url+"/projects.html?id=guildward")
    page.locator('a[href="turtle.html"]').click()
    page.wait_for_selector('#board[data-clip]')
    probe=(HERE/"board_check.js").read_text("utf8")
    proof=Image.new("RGB",(4*156,4*128))
    for row,d in enumerate(DIRECTIONS):
        page.select_option("#direction",d)
        frames=page.evaluate(probe,dict(scene="cycle",record=d=="SW"))
        phases=[(f["name"],f["f"]) for f in frames]
        expected=[(n,f) for n in ("breathe","flip","struggle","struggle","struggle","right","breathe")
                  for f in range(read(PUBLIC/(n+".json"))["animations"][n]["columns"])]
        assert phases==expected,(d,phases)
        if d=="SW":
            pictures=[image_of(frame["image"]) for frame in frames]
            durations=[frame["duration"] for frame in frames]
            pictures[0].save(out/"cycle.gif",save_all=True,append_images=pictures[1:],
                             duration=durations,loop=0,disposal=1)
        if d in ("W","E","NW","NE"):
            # Step through the same sequence to inspect the rim, back and recovery.
            subset=("W","E","NW","NE").index(d)
            page.click('[data-scene="cycle"]')
            page.click("#pause")
            for f in range(39):
                key=page.locator("#board").get_attribute("data-clip")
                col=int(page.locator("#board").get_attribute("data-frame"))
                if (key,col) in (("flip",0),("flip",5),("flip",10),("right",3)):
                    i=(("flip",0),("flip",5),("flip",10),("right",3)).index((key,col))
                    raw=page.locator("#board").evaluate("c=>c.toDataURL().split(',')[1]")
                    proof.paste(image_of(raw),(i*156,subset*128))
                page.locator("#next").evaluate("b=>b.click()")
        print("PASS board flip / three struggles / right",d,flush=True)
    proof.save(out/"roll-frames.png")
    for d in ("W","E","SW","NE"):
        page.select_option("#direction",d)
        hits=page.evaluate(probe,dict(scene="slam",record=d=="SW"))
        assert page.locator("#neighbor").is_checked()
        if d=="SW":
            hit=next(p for p in hits if p["name"]=="attack" and p["f"]==6)
            image_of(hit["image"]).save(out/"impact.png")
        walk=page.evaluate(probe,dict(scene="travel",record=False))
        assert [p["f"] for p in walk]==list(range(6))
    page.goto((ROOT/"docs/turtle.html").as_uri()+"?scene=slam")
    page.wait_for_selector('#board[data-clip="attack"]')
    assert not page.locator("#error").inner_text()
    # The additional board link is optional for every other gallery entry.
    for name in ("turtle","gard","golem","wolf","wooden_crate"):
        page.goto(url+"/viewer.html?id="+name+"&scale=1")
        page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
        assert page.locator('#records a[href="turtle.html"]').count()==int(name=="turtle")
        if name in ("gard","golem","wolf"):
            page.click('[data-motion="attack"]')
            page.wait_for_function("parseInt(document.querySelector('#frame').textContent)>1")
    print("PASS linked turtle board and existing character, monster and object galleries")
    print("PASS walks and slams on adjacent tiles; file preview",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("task",choices=["gallery","board"])
    p.add_argument("--url",default="http://127.0.0.1:8135")
    p.add_argument("--browser",required=True)
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args()
    with sync_playwright() as pw:
        chrome=pw.chromium.launch(executable_path=a.browser)
        page=chrome.new_page(viewport={"width":1100,"height":820},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        if a.task=="board":
            board(page,a.url,a.out)
        else:
            gallery(page,a.url)
        assert not errors,errors
        print("PASS Chrome",chrome.version,flush=True)
