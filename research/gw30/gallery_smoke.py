"""Serve the unmodified docs/ and exercise its catalogue and native viewer in headless Chrome."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright

from exporters.guildward.profile import ORDER, ROOT


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main(browser):
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT/"docs")) as http:
        Thread(target=http.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{http.server_port}/"
        with sync_playwright() as pw:
            chrome = pw.chromium.launch(executable_path=browser, headless=True)
            page = chrome.new_page(device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
            for asset, (kind, _, modes) in ORDER.items():
                listing = {"biped":"characters", "quadruped":"monsters", "atlas":"objects"}[kind]
                page.goto(url+listing+".html")
                page.locator(f'a.asset-card[href="viewer.html?id={asset}"]').first.click()
                page.wait_for_function("document.querySelector('#frame').textContent === '1 / 1'")
                page.select_option("#scale", "1")
                if page.input_value("#speed") != "1":
                    raise ValueError(asset+" default playback speed")
                for mode in modes:
                    page.locator(f'[data-motion="{mode}"]').click()
                    page.wait_for_function("""() => document.querySelector('#files a') &&
                        document.querySelector('#status').textContent.includes(' · ')""")
                    page.wait_for_function("""mode => [...document.querySelectorAll('#files a')]
                        .some(a=>a.href.endsWith('/'+mode+'.png'))""", arg=mode)
                    if not page.evaluate("""async () => (await Promise.all([...document.querySelectorAll('#files a')]
                        .map(async a=>(await fetch(a.href)).ok))).every(Boolean)"""):
                        raise ValueError(asset+" link")
                page.click('[data-direction="SE"]')
                if "walk" in modes:
                    page.click('[data-motion="walk"]')
                    page.wait_for_function("parseInt(document.querySelector('#frame').textContent)>1")
                print(asset, "PASS", flush=True)
            if errors:
                raise ValueError(errors)
            print("PASS HTTP gallery", chrome.version)
            chrome.close()
        http.shutdown()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--browser", required=True)
    main(p.parse_args().browser)
