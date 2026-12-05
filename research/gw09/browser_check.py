"""Exercise the actual file/HTTP viewers and their normal-speed animation clocks in Chromium."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def gallery(session):
    repo=Path(__file__).resolve().parents[2]
    order=json.loads((repo/"exporters/guildward/v1/order.json").read_text(encoding="utf8"))
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=repo/"docs")) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        page=session.new_page()
        for a in order["assets"]:
            if "D" not in a["work"]:continue
            name=a["asset_id"]
            page.goto(f"http://127.0.0.1:{server.server_port}/objects.html")
            page.locator(f'a.asset-card[href="viewer.html?id={name}"]').first.click()
            page.select_option("#scale","1")
            for mode in a["work"]["D"]:
                page.locator(f'[data-motion="{mode}"]').click()
                page.wait_for_function("""m=>[...document.querySelectorAll('#files a')].some(a=>a.href.endsWith('/'+m+'.png'))""",arg=mode)
                assert page.evaluate("""async()=> (await Promise.all([...document.querySelectorAll('#files a')].map(async a=>(await fetch(a.href)).ok))).every(Boolean)""")
            page.click('[data-direction="SE"]')
        page.close()
        server.shutdown()


def smoke(root,browser,out):
    out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        session=pw.chromium.launch(executable_path=browser,headless=True)
        page=session.new_page(viewport={"width":1160,"height":900},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        for url in ((root/"preview.html").resolve().as_uri(),f"http://127.0.0.1:{server.server_port}/preview.html"):
            page.goto(url)
            page.wait_for_selector("#strip canvas")
            assert page.locator("#strip canvas").count()==8 and page.locator("#batches button").count()==7
            count=page.evaluate("""async()=>{const values=Object.values(assets).flatMap(a=>Object.values(a.clips));
              await Promise.all(values.map(d=>bitmap(d.png).decode()));return values.length;}""")
            assert count==203
            page.locator("#batches button").nth(6).click()
            page.locator('[data-asset="display_shelf"]').click()
            page.select_option("#scale","2");page.select_option("#capacity","17")
            page.wait_for_function("document.querySelector('#details').textContent.includes('1 / 1')")
            assert page.locator("#error").inner_text()==""
        # Visit every state through the UI. Sample two display frames beyond the last column
        # so that single shots have time to enter their next state at the original clock.
        tested=0
        page.select_option("#scale","1")
        for b in range(7):
            page.locator("#batches button").nth(b).click()
            names=page.locator("#cards button").evaluate_all("els=>els.map(e=>e.dataset.asset)")
            for name in names:
                page.locator(f'[data-asset="{name}"]').click()
                for clip in page.locator("#motion option").all_text_contents():
                    page.select_option("#motion",clip)
                    page.evaluate("""async ([n,c])=>{
                      chooseMode(c);
                      const d=assets[n].clips[c], frames=new Set(), duration=d.times.reduce((a,b)=>a+b,0);
                      const start=performance.now();
                      await new Promise((resolve,reject)=>{
                        function tick(now){
                          if(mode===c)frames.add(sample(d,elapsed));
                          if(now-start>(d.moving?duration+40:32)){
                            if(d.moving && d.times.length>1 && frames.size<2)reject(Error(n+'/'+c+' clock stalled'));
                            else if(d.next && mode!==d.next)reject(Error(n+'/'+c+' terminal '+mode));
                            else resolve();
                          }else requestAnimationFrame(tick);
                        }
                        requestAnimationFrame(tick);
                      });
                    }""",[name,clip])
                    tested+=1
            page.screenshot(path=str(out/f"batch-{b+1}.png"))
        assert tested==203 and not errors,errors
        page.locator("#batches button").nth(4).click()
        page.locator('[data-asset="boar"]').click()
        page.select_option("#motion","collide");page.select_option("#group","大猪の霜鎧")
        page.select_option("#compareMode","collide")
        page.locator("#step").click()
        page.screenshot(path=str(out/"boar-coats.png"))
        gallery(session)
        print(f"PASS {tested} states/clips, eight camera rows, normal clock, next, file + HTTP in {session.version}")
        session.close()
        server.shutdown()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--browser",required=True)
    parser.add_argument("--out",required=True,type=Path)
    a=parser.parse_args()
    smoke(a.root,a.browser,a.out)
