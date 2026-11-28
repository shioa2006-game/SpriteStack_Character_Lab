"""Inspect the two field installations and compare the gallery canvas to the delivered art."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def check(url, executable, out, scenes_only):
    out.mkdir(parents=True,exist_ok=False)
    probe=(Path(__file__).resolve().parents[1]/"objects01/gallery_checks.js").read_text(encoding="utf8")
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=executable)
        page=browser.new_page(viewport={"width":1200,"height":930},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("response",lambda r:errors.append(r.url) if r.status>=400 else None)
        ids=set()
        for key in ("road","snow"):
            href="outdoor-study.html?scene="+key
            for listing in ("objects.html","projects.html?id=guildward"):
                page.goto(url+"/"+listing)
                page.locator('a[href="'+href+'"]').click()
                page.wait_for_function("document.querySelector('#status').textContent.includes('32×16')")
            canvas=page.locator("#scene")
            pixels=lambda:canvas.evaluate("c=>c.toDataURL()")
            assert page.input_value("#yaw")=="SW" and page.input_value("#zoom")=="2" and not page.is_checked("#labels")
            canvas.screenshot(path=out/(key+".png"))
            page.select_option("#zoom","1")
            canvas.screenshot(path=out/(key+"-1x.png"))
            views=set()
            for d in ("S","SW","W","NW","N","NE","E","SE"):
                page.select_option("#yaw",d)
                views.add(pixels())
            assert len(views)==8
            page.select_option("#yaw","SW")
            before=pixels()
            page.check("#labels")
            assert pixels()!=before
            page.uncheck("#labels")
            ids.update(a.split("=")[-1] for a in page.locator("#assets a").evaluate_all("a=>a.map(e=>e.href)"))
            if key=="road":
                views=set()
                for n in "3210":
                    page.select_option("#sacks",n)
                    views.add(pixels())
                assert len(views)==4
                page.select_option("#sacks","3")
                page.select_option("#side","back")
                assert pixels()!=before
                canvas.screenshot(path=out/"road-back.png")
            else:
                page.select_option("#lever","pulled")
                assert pixels()!=before
                page.select_option("#lever","idle")
                for control,choices in (("size",["1","2","3","mound"]),("pillar",["idle","broken"]),("drop",["idle","water","land","gone"])):
                    outputs=set()
                    for choice in choices:
                        page.select_option("#"+control,choice)
                        if control=="drop":page.wait_for_timeout(350)
                        outputs.add(pixels())
                    assert len(outputs)==len(choices),control
                    page.select_option("#"+control,choices[0])
                page.check("#roll")
                start=pixels(); page.wait_for_timeout(550); assert start!=pixels()
                page.uncheck("#roll")
                for n in "123":
                    page.select_option("#runes",n)
                    start=pixels();page.wait_for_timeout(270);assert start!=pixels()
                page.select_option("#lever","pulled")
                canvas.screenshot(path=out/"snow-active.png")
        ids-= {"wooden_crate","drawbridge","frost_crystal"}
        assert len(ids)==10
        cells=0
        if not scenes_only:
            for id in sorted(ids):
                page.goto(url+"/objects.html")
                page.locator('a.asset-card[href="viewer.html?id='+id+'"]').click()
                page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
                cells+=page.evaluate(probe,{"id":id})
        assert not errors,errors
        print(f"PASS Chrome {browser.version}; both gallery routes, two scenes, eight yaws; {cells} gallery cells")
        browser.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",required=True)
    parser.add_argument("--browser",required=True)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--scenes-only",action="store_true")
    args=parser.parse_args()
    check(args.url,args.browser,args.out,args.scenes_only)
