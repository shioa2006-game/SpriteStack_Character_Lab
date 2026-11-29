"""Walk from both gallery lists into the room and compare every viewer cell to its PNG."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def check(url, browser_path, out):
    out.mkdir(parents=True, exist_ok=False)
    gallery = (Path(__file__).resolve().parents[1]/"objects01/gallery_checks.js").read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=browser_path)
        page = browser.new_page(viewport={"width":1200,"height":920},device_scale_factor=1)
        errors = []
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("response",lambda r: errors.append(r.url) if r.status >= 400 else None)
        for listing in ("objects.html","projects.html?id=guildward"):
            page.goto(url+"/"+listing)
            page.locator('a[href="guildhall.html"]').click()
            page.wait_for_function("document.querySelector('#status').textContent.includes('32×16')")
        scene = page.locator("#room")
        page.uncheck("#breathing")
        assert page.input_value("#yaw") == "SW" and page.input_value("#zoom") == "2"
        assert not page.is_checked("#labels") and scene.bounding_box()["width"] == 2*420
        scene.screenshot(path=out/"entrance.png")
        page.select_option("#zoom","1")
        scene.screenshot(path=out/"native.png")
        ids = page.locator("#inspect option").evaluate_all("opts=>opts.map(o=>o.value)")
        assert len(ids) == 7
        unique = set()
        for d in ("S","SW","W","NW","N","NE","E","SE"):
            page.select_option("#yaw",d)
            unique.add(scene.evaluate("c=>c.toDataURL()"))
        assert len(unique) == 8
        page.select_option("#yaw","SW")
        ordinary=scene.evaluate("c=>c.toDataURL()")
        page.check("#fresh")
        assert scene.evaluate("c=>c.toDataURL()") != ordinary
        page.uncheck("#fresh")
        for id in ids:
            page.select_option("#inspect",id)
            views = page.locator("#state option").evaluate_all("opts=>opts.map(o=>o.value)")
            samples = []
            for state in views:
                page.select_option("#state",state)
                samples.append(scene.evaluate("c=>c.toDataURL()"))
            assert len(set(samples)) == len(views),id+" indistinguishable states at the entrance"
            assert page.locator("#viewer").get_attribute("href") == "viewer.html?id="+id
        page.check("#labels")
        assert scene.evaluate("c=>c.toDataURL()") != samples[-1]
        cells = 0
        for id in ids:
            page.goto(url+"/objects.html")
            page.locator('a.asset-card[href="viewer.html?id='+id+'"]').click()
            page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
            cells += page.evaluate(gallery, {"id":id})
        assert not errors,errors
        print(f"PASS Chrome {browser.version}, 7 catalogue links, 8 room directions, {cells} viewer cells")
        browser.close()


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",required=True)
    parser.add_argument("--browser",required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    check(args.url,args.browser,args.out)
