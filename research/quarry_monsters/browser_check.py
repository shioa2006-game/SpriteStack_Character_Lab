"""Real-time gallery playback and world-space transitions on the quarry and snow boards."""
import argparse
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from monsters.biped import read
from research.guildward_monsters.browser_check import capture,gallery,DIRECTIONS

def floor(page,url,work,out):
    shots=[]
    def open_scene(scene):
        page.goto(url+"/projects.html?id=guildward")
        page.locator(f'a[href="party.html?scene={scene}"]').click()
        page.wait_for_function("typeof actors!=='undefined' && actors.length && actors.every(a=>a.mode==='breathe')")
        assert page.locator("#zoom").input_value()=="1"
    open_scene("quarry-enemies")
    assert page.evaluate("actors.map(a=>a.id)")==["gard","golem","bat"]
    shots.append(capture(page))
    for direction in DIRECTIONS:
        page.click(f'[data-direction="{direction}"]')
        page.click('[data-motion="walk"]')
        page.wait_for_function("actors.every(a=>a.mode==='walk' && a.step>=7)")
        page.click('[data-motion="attack"]')
        page.wait_for_function("actors.every(a=>a.mode==='attack')")
        page.wait_for_function("actors.every(a=>a.mode==='breathe')")
    page.click('[data-direction="NW"]')
    page.locator("#scrub").evaluate("(slider)=>{slider.value=5;slider.dispatchEvent(new Event('input'));}")
    page.wait_for_function("actors.every(a=>a.mode==='attack')")
    shots.append(capture(page))
    open_scene("golem-pair")
    assert page.evaluate("actors.map(a=>a.id)")==["golem","icegolem"]
    page.click("#pause")
    shots.append(capture(page))
    page.check('label:has-text("雪面を表示") input')
    shots.append(capture(page))
    assert shots[-2].getpixel((0,0))!=shots[-1].getpixel((0,0))
    page.click("#pause")
    pose={n:read(work/n/"all/joints.json") for n in ("golem","icegolem")}
    probe=Path("research/guildhall/rescue_walk/floor_check.js").read_text("utf8")
    for moving,views in ((False,["S"]),(True,DIRECTIONS)):
        print(page.evaluate(probe,dict(poses=pose,moving=moving,views=views)),flush=True)
    proof=Image.new("RGB",(280,112*len(shots)))
    for i,im in enumerate(shots):proof.paste(im,(0,112*i))
    proof.save(out/"encounters.png")
    for scene,count in (("quarry-enemies",3),("golem-pair&floor=snow",2),("quarry",2),("snowfield",3),("pass",3),("",5)):
        page.goto(Path("docs/party.html").resolve().as_uri()+"?scene="+scene)
        page.wait_for_function(f"typeof actors!=='undefined' && actors.length==={count}")
        page.click('[data-motion="walk"]')
        page.wait_for_function("actors.every(a=>a.mode==='walk')")
    print("PASS native-size transition chain x 8, terrain switch and file:// formations",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--only",choices=("floor","golem","icegolem","bat"))
    p.add_argument("--url",default="http://127.0.0.1:8133")
    p.add_argument("--browser",required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser)
        page=browser.new_page(viewport={"width":1050,"height":840},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        if args.only in (None,"floor"):floor(page,args.url,args.work,args.out)
        for name in ("golem","icegolem","bat"):
            if args.only in (None,name):gallery(page,args.url,name)
        if errors:raise AssertionError(errors)
        print("PASS Chrome",browser.version,flush=True)
