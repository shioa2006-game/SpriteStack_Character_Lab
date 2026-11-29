"""Check the staff's project cards, every native viewer cel and the unlabelled guild room."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

STAFF = ("mimoza", "dora", "tonbo")
DIRECTIONS = ("S", "SW", "W", "NW", "N", "NE", "E", "SE")

# Sample the viewer during real playback, including the transition back to F1.
# Reference pixels come from the public sheet, sampled by an independent canvas.
PLAYBACK = """async ({id, mode, directions, columns = 4}) => {
    const get = id => document.getElementById(id);
    const state = mode === 'idle';
    const sheet = await Lab.loadImage('assets/'+id+'/'+mode+'.png');
    const ref = document.createElement('canvas');
    ref.width = ref.height = 64;
    const expected = ref.getContext('2d', {willReadFrequently:true});
    const canvas = get('sprite');
    const actual = canvas.getContext('2d');
    const bounds = canvas.getBoundingClientRect();
    if (canvas.width !== 64 || canvas.height !== 64 || bounds.width !== 64 || bounds.height !== 64 ||
        get('speed').value !== '1') throw Error('native size/speed');
    for (const link of get('files').querySelectorAll('a'))
        if (!(await fetch(link.href)).ok) throw Error('file '+link.href);
    for (const [row,d] of directions.entries()) {
        document.querySelector('[data-direction="'+d+'"]').click();
        const seen = [];
        const end = performance.now()+5600;
        while (performance.now()<end) {
            const f = parseInt(get('frame').textContent)-1;
            if (seen.at(-1)!==f) {
                expected.clearRect(0,0,64,64);
                expected.drawImage(sheet,(state?row:f)*64,(state?0:row)*64,64,64,0,0,64,64);
                const a = actual.getImageData(0,0,64,64).data;
                const b = expected.getImageData(0,0,64,64).data;
                if (!a.every((c,i)=>c===b[i])) throw Error(id+' '+mode+' '+d+' F'+(f+1));
                seen.push(f);
            }
            if (state || seen.length===3*columns+1) break;
            await new Promise(requestAnimationFrame);
        }
        if (!state && (new Set(seen).size!==columns || seen.length!==3*columns+1 ||
            !seen.slice(1).every((f,i)=>f===(seen[i]+1)%columns))) throw Error('loop '+id+' '+d+' '+seen);
    }
}"""


def check(url, executable, out, room_only, residents=False, chapter2=False):
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable)
        page = browser.new_page(viewport={"width":1200, "height":920}, device_scale_factor=1)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.goto(url+"/guildhall.html")
        if chapter2:
            page.locator("#chapter2").click()
        elif residents:
            page.locator("#residents").click()
        page.wait_for_function("document.querySelector('#status').textContent.includes('32×16')")
        assert not page.is_checked("#labels") and page.is_checked("#breathing")
        scene = page.locator("#room")
        page.uncheck("#breathing")
        if chapter2:
            # Observe both actual draw calls during one redraw of the entrance.
            miners = scene.evaluate("""canvas => {
                const ctx = canvas.getContext('2d'), draw = ctx.drawImage, seen = {};
                ctx.drawImage = function(image, ...args) {
                    const match = image.src?.match(/assets\\/(miner|dan)\\/breathe\\.png$/);
                    if (match) seen[match[1]] = {row:args[1]/64, xy:args.slice(4,6)};
                    return draw.call(this, image, ...args);
                };
                try { document.querySelector('#yaw').dispatchEvent(new Event('change')); }
                finally { delete ctx.drawImage; }
                return seen;
            }""")
            assert miners["miner"]["row"] != miners["dan"]["row"] and miners["miner"]["xy"] != miners["dan"]["xy"]
        page.select_option("#zoom", "2")
        def capture_room(filename):
            scene.scroll_into_view_if_needed()
            # Chromium rounds a fractional CSS origin to device pixels. Avoid a
            # spare row of the surrounding viewport in element screenshots.
            bounds = {key: round(value) for key,value in scene.bounding_box().items()}
            page.screenshot(clip=bounds, path=out/filename)
        capture_room("guildhall-2x.png")
        page.select_option("#zoom", "1")
        assert scene.bounding_box()["width"] == 420
        capture_room("guildhall.png")
        images = set()
        for direction in DIRECTIONS:
            page.select_option("#yaw", direction)
            images.add(scene.evaluate("c=>c.toDataURL()"))
        assert len(images) == 8
        page.select_option("#yaw", "SW")
        page.check("#breathing")
        frames = scene.evaluate("""async canvas => {
            const frames = [];
            for (const start=performance.now(); performance.now()-start<5600;) {
                const next = canvas.toDataURL();
                if (frames.at(-1) !== next) frames.push(next);
                if (frames.length === 13) break;
                await new Promise(requestAnimationFrame);
            }
            if (frames.length !== 13 || !frames.every((f,i)=>f===frames[i%4])) throw Error('room loop');
            return frames.slice(0,4);
        }""")
        assert len(set(frames)) == 4
        pictures = [Image.open(BytesIO(base64.b64decode(frame.split(",")[1]))).convert("RGB")
                    for frame in frames]
        for zoom, filename in [(1, "guildhall.png"), (2, "guildhall-2x.png")]:
            expected = pictures[0].resize((420*zoom,258*zoom), Image.Resampling.NEAREST)
            with Image.open(out/filename) as shot:
                assert shot.size == expected.size and shot.convert("RGB").tobytes() == expected.tobytes()
        pictures[0].save(out/"guildhall-loop.png", save_all=True, append_images=pictures[1:],
                         duration=[333, 334, 333, 333], loop=0)
        if not room_only:
            from research.guildhall.residents.build import CHAPTER_TWO, RESIDENTS
            names = CHAPTER_TWO if chapter2 else (RESIDENTS if residents else STAFF)
            for name in names:
                page.goto(url+"/projects.html?id=guildward")
                section = page.locator(".project-section").filter(has=page.get_by_role("heading", name="NPC", exact=True))
                assert section.locator(f'a.asset-card[href="viewer.html?id={name}"]').count() == 1
                section.locator(f'a.asset-card[href="viewer.html?id={name}"]').click()
                page.wait_for_function("document.querySelector('#frame').textContent==='1 / 1'")
                page.select_option("#scale","1")
                for mode, count in (("idle",1),("breathe",4)):
                    page.locator(f'[data-motion="{mode}"]').click()
                    page.wait_for_function(f"document.querySelector('#frame').textContent.endsWith(' / {count}')")
                    page.evaluate(PLAYBACK,dict(id=name,mode=mode,directions=DIRECTIONS))
                page.locator('[data-direction="S"]').click()
                page.locator(".sprite-view").screenshot(path=out/f"{name}-viewer.png")
                print(name, "8 neutral + 32 live viewer cels matched for three full cycles in every direction")
        assert not errors, errors
        print("PASS", browser.version, "guild room, eight views, four live frames")
        browser.close()


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",required=True)
    parser.add_argument("--browser",required=True)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--room-only",action="store_true")
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--residents",action="store_true",help="check the five residents in the comparison scene")
    group.add_argument("--chapter2",action="store_true",help="check the lake family, Hiba, Hanzo and Dan")
    args=parser.parse_args()
    check(args.url.rstrip("/"),args.browser,args.out,args.room_only,args.residents,args.chapter2)
