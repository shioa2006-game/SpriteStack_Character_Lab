"""Native canvas pixel comparisons and real-time snow-board playback in Chrome."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from monsters.biped import ROOT,read

HERE=Path(__file__).parent
PUBLIC=ROOT/"docs/assets/boar"
APPROACH=["breathe","aim","hold","launch","sprint","sprint","sprint"]
SCENES={"brake":[*APPROACH,"brake","breathe"],
        "collision":[*APPROACH,"collide","dizzy","dizzy","dizzy","recover","breathe"],
        "swipe":["breathe","attack",*APPROACH,"brake","breathe"],"walk":["walk","walk","walk"]}


def schedule(scene):
    result=[]
    clock=floor=0.
    for n in SCENES[scene]:
        name="aim" if n=="hold" else n
        l=read(PUBLIC/(name+".json"))["animations"][name]
        frames=[l["columns"]-1] if n=="hold" else range(l["columns"])
        for f in frames:
            tag=f"{name}/{f}"
            ms=850 if n=="hold" else (l["durations_ms"][f] if "durations_ms" in l else 1000/l["fps"])
            if result and result[-1]["tag"]==tag:
                result[-1]["ms"]+=ms
            else:
                result.append(dict(tag=tag,start=clock,ms=ms,floor=floor))
            clock+=ms
            floor+=l["floor_advance_after_frame"][f] if "floor_advance_after_frame" in l else l.get("suggested_forward_per_frame_model_units",0)
    return result


def gallery(page,url):
    page.goto(url+"/projects.html?id=guildward")
    link=page.locator('a.asset-card[href="viewer.html?id=boar"]')
    assert link.count()==1
    link.click()
    page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
    page.select_option("#scale","1")
    modes=page.evaluate((HERE/"gallery_check.js").read_text("utf8"))
    assert len(modes)==11
    page.click('[data-motion="aim"]')
    page.wait_for_function("document.querySelector('#frame').textContent==='4 / 4'")
    page.wait_for_timeout(800)
    assert page.locator("#frame").inner_text()=="4 / 4"
    for start,end in (("launch","sprint"),("collide","dizzy"),("recover","breathe"),("brake","breathe")):
        page.click(f'[data-motion="{start}"]')
        page.wait_for_selector(f'[data-motion="{end}"][aria-pressed=true]')
        assert page.locator("#variant").input_value()=="1"
    # Existing resolution alternatives still reset to the standard sheet on motion changes.
    page.goto(url+"/viewer.html?id=crystal_mage&scale=1")
    page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
    assert "解像度" in page.locator("#variant-row").inner_text()
    page.select_option("#variant","1")
    page.wait_for_function("document.querySelector('#status').textContent.includes('64×64')")
    page.click('[data-motion="walk"]')
    page.wait_for_function("parseInt(document.querySelector('#frame').textContent)>1")
    assert page.locator("#variant").input_value()=="0"
    print("PASS all 8 gallery directions, both synchronized coats, holds, transitions and resolution control.",flush=True)


def board(page,url,out):
    page.goto(url+"/boar.html")
    page.wait_for_function("document.querySelector('#board').dataset.clip || document.querySelector('#error').textContent")
    assert not page.locator("#error").inner_text()
    test=(HERE/"board_check.js").read_text("utf8")
    for scene,dirs in (("collision",["SW","NW","NE","SE"]),("brake",["SW","NW","NE","SE"]),
                        ("walk",["E","W"]),("swipe",["SW"])):
        keys=schedule(scene)
        for d in dirs:
            record=(scene,d)==("collision","SW")
            page.select_option("#coat","boar")
            pics=page.evaluate(test,dict(scene=scene,direction=d,keys=keys,record=record))
            if record:
                frames=[Image.open(BytesIO(base64.b64decode(raw))).convert("RGB") for raw in pics]
                durations=[10*(round((k["start"]+k["ms"])/10)-round(k["start"]/10)) for k in keys]
                frames[0].save(out/"collision.gif",save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=1)
                plate=Image.new("RGB",(frames[0].width,frames[0].height*5))
                for row,tag in enumerate(("breathe/0","aim/3","sprint/1","collide/2","dizzy/2")):
                    plate.paste(frames[next(i for i,k in enumerate(keys) if k["tag"]==tag)],(0,row*frames[0].height))
                plate.save(out/"charge-frames.png")
            print("PASS native timeline / world distance",scene,d,flush=True)
    page.goto((ROOT/"docs/boar.html").as_uri()+"?scene=compare&direction=NE")
    page.wait_for_selector('#board[data-clip]')
    page.check("#mask")
    page.select_option("#coat","boarbare")
    assert page.locator("#board").get_attribute("data-coat")=="boarbare"


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["gallery","board"])
    p.add_argument("--url",default="http://127.0.0.1:8136")
    p.add_argument("--browser",required=True)
    p.add_argument("--out",type=Path,default=HERE)
    args=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser)
        page=browser.new_page(viewport={"width":1100,"height":820},device_scale_factor=1)
        errors=[]
        page.on("console",lambda m:print(m.text,flush=True) if m.type=="error" else None)
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        if args.mode=="gallery":
            gallery(page,args.url)
        else:
            board(page,args.url,args.out)
        assert not errors,errors
        print("PASS Chrome",browser.version,flush=True)
