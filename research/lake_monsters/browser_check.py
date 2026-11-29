"""Exercise the published gallery, world-space trot and native-scale field encounters in Chrome."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from monsters.biped import read
from research.guildward_monsters.browser_check import DIRECTIONS, capture, gallery
from research.lake_monsters.build import IDS

HERE=Path(__file__).parent


def native_sequence(page,pack):
    """Sample the running floor canvas in original pixels, including start and stop."""
    frames=page.evaluate("""async pack=>{
      const crop=document.createElement('canvas');
      crop.width=220; crop.height=84;
      const paint=crop.getContext('2d');
      const motion=name=>document.querySelector('[data-motion="'+name+'"]').click();
      const face=name=>document.querySelector('[data-direction="'+name+'"]').click();
      face(pack?'W':'SE'); motion('breathe');
      travel.checked=true; travel.dispatchEvent(new Event('change'));
      const frames=[], start=performance.now();
      for(let f=0;f<36;f++) {
        await new Promise(resolve=>setTimeout(resolve,Math.max(0,start+100*f-performance.now())));
        if(f===5) motion('walk');
        if(f===18) motion('breathe');
        if(f===23) {if(pack) face('NW'); motion('attack');}
        await new Promise(requestAnimationFrame);
        paint.drawImage(field,Math.floor(field.width/2)-110,Math.floor(field.height/2)-41,220,84,0,0,220,84);
        frames.push(crop.toDataURL().split(',')[1]);
      }
      return frames;
    }""",pack)
    return [Image.open(BytesIO(base64.b64decode(frame))).convert("RGB") for frame in frames]


def floor(page,url,work,out):
    scenes={"frozen-lake":["slime","wisp"],"wolf-pack":["wolf"]*3}
    shots=[]
    sequences=[]
    for scene,ids in scenes.items():
        page.goto(url+"/projects.html?id=guildward")
        page.locator(f'a[href="party.html?scene={scene}"]').click()
        page.wait_for_function("typeof actors!=='undefined' && actors.length>0 && actors.every(a=>a.mode==='breathe')")
        assert page.evaluate("actors.map(a=>a.id)")==ids
        assert page.locator("#zoom").input_value()=="1"
        for d in DIRECTIONS:
            page.click(f'[data-direction="{d}"]')
            page.click('[data-motion="idle"]')
            page.wait_for_function("actors.every(a=>a.mode==='idle')")
            if d=="SW":
                shots.append(capture(page))
            page.click('[data-motion="breathe"]')
            page.wait_for_timeout(420)
            page.click('[data-motion="walk"]')
            page.wait_for_function("actors.every(a=>a.mode==='walk' && a.step>=9)")
            if d=="W":
                shots.append(capture(page))
            if scene=="wolf-pack":
                joints=read(work/"wolf/all/joints.json")
                measurement=page.evaluate((HERE/"floor_check.js").read_text("utf8"),joints)
                print(d,measurement,flush=True)
            page.click('[data-motion="attack"]')
            page.wait_for_function("actors.every(a=>a.mode==='attack')")
            page.wait_for_function("actors.every(a=>a.mode==='breathe')")
            if d in ("NE","SE") or (d=="W" and scene=="frozen-lake"):
                page.locator("#scrub").evaluate("(slider)=>{slider.value=5;slider.dispatchEvent(new Event('input'));}")
                shots.append(capture(page))
                page.click("#pause")
                page.wait_for_function("actors.every(a=>a.mode==='breathe')")
        sequences.append(native_sequence(page,scene=="wolf-pack"))
        if scene=="wolf-pack":
            page.check('label:has-text("各個体の向き") input')
            page.click('[data-direction="NW"]')
            assert page.evaluate("actors.map(facing)")==["W","NW","N"]
            page.click('[data-motion="walk"]')
            page.wait_for_function("actors.every(a=>a.step>=9 && a.mode==='walk')")
            shots.append(capture(page))
            page.click('[data-motion="attack"]')
            page.wait_for_function("actors.every(a=>a.mode==='attack')")
            page.wait_for_function("actors.every(a=>a.mode==='breathe')")
    proof=Image.new("RGB",(280*2,112*5),(215,227,231))
    for i,shot in enumerate(shots):
        x,y=divmod(i,5)
        proof.paste(shot,(280*x,112*y))
    proof.save(out/"encounters.png")
    clip=[]
    for pair in zip(*sequences):
        frame=Image.new("RGB",(440,84))
        frame.paste(pair[0],(0,0))
        frame.paste(pair[1],(220,0))
        clip.append(frame)
    clip[0].save(out/"encounters.gif",save_all=True,append_images=clip[1:],duration=100,loop=0)
    for scene,count in (("frozen-lake",2),("wolf-pack",3),("quarry-enemies",3),("golem-pair&floor=snow",2),("granary",4),("snowfield",3),("quarry",2),("",5)):
        page.goto(Path("docs/party.html").resolve().as_uri()+"?scene="+scene)
        page.wait_for_function(f"typeof actors!=='undefined' && actors.length==={count}")
        page.click('[data-motion="walk"]')
        page.wait_for_function("actors.every(a=>a.mode==='walk' && a.step>=2)")
        if scene not in ("quarry",):
            page.click('[data-motion="attack"]')
            page.wait_for_function("actors.every(a=>a.mode==='breathe' && a.stopAt===null)")
    print("PASS native ice/snow, all headings, three-member pack, HTTP and local file formations",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("task",choices=[*IDS,"floor"])
    p.add_argument("--url",default="http://127.0.0.1:8134")
    p.add_argument("--browser",required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--out",type=Path,default=HERE)
    a=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.browser)
        page=browser.new_page(viewport={"width":1050,"height":840},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        if a.task=="floor":
            floor(page,a.url,a.work,a.out)
        else:
            gallery(page,a.url,a.task)
        assert not errors,errors
        print("PASS Chrome",browser.version,flush=True)
