#!/usr/bin/env python3
"""Exercise the painted cellar through the actual bookshelf hotspot."""
import base64
from io import BytesIO
import os
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899"
OUT = Path("artifacts")
OUT.mkdir(exist_ok=True)
KEYS = {(0, 1): "ArrowRight", (0, -1): "ArrowLeft", (-1, 0): "ArrowUp", (1, 0): "ArrowDown"}


def test(page):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def stage_bookshelf(route):
        # Skip the preceding point-and-click errands, not the actual passage
        # input, character arrival, iframe creation or cellar initialization.
        response = route.fetch()
        src = response.text()
        hook = "\nrenderInventory();\nrequestAnimationFrame(frame);"
        assert src.count(hook) == 1
        route.fulfill(response=response, body=src.replace(
            hook, "\ngameState='lit';litMix=1;shelfOpened=true;\n" + hook
        ))

    page.route(URL + "/", stage_bookshelf)
    page.goto(URL + "/", wait_until="domcontentloaded")
    room = page.locator("#room")
    rect = room.bounding_box()
    room.click(position={"x": rect["width"] * 110 / 1085, "y": rect["height"] * 265 / 566})
    iframe = page.locator("#cellarFrame")
    iframe.wait_for()
    assert iframe.get_attribute("src") == "cellar-artfirst.html"
    frame = page.frame(url=URL + "/cellar-artfirst.html")
    if frame is None:
        page.wait_for_event("framenavigated", predicate=lambda f: f.url.endswith("cellar-artfirst.html"))
        frame = page.frame(url=URL + "/cellar-artfirst.html")
    frame.wait_for_function("window.__artfirst?.ready")
    state = lambda: frame.evaluate("__artfirst.state")
    assert state()["moves"] == 0
    replay = frame.evaluate("__artfirst.level.moves")
    frame.locator("#game").focus()

    def advance(stop):
        frame.evaluate("""stop => {
          const a=__artfirst;
          for(let i=a.state.moves;i<stop;i++) {
            if(!a.step(a.level.moves[i])) throw Error('Replay blocked at '+(i+1));
          }
        }""", stop)

    def capture(name, hidden=False):
        data = frame.evaluate("""async hidden => {
          __artfirst.hideActors(hidden);
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
          return document.querySelector('#game').toDataURL().split(',')[1];
        }""", hidden)
        shot = Image.open(BytesIO(base64.b64decode(data))).convert("RGB")
        frame.evaluate("__artfirst.hideActors(false)")
        if not hidden:
            shot.resize((1408, 1056), Image.Resampling.LANCZOS).save(
                OUT / (name + ".jpg"), quality=90
            )
        return shot

    advance(2)
    old = state()
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(225)
    assert state() == old, "walked into masonry"
    for start, old_box, new_box in ((57, [4, 11], [6, 11]), (102, [10, 10], [10, 12])):
        advance(start)
        x, y = frame.evaluate("p=>__artfirst.project(p)", old_box)
        region = tuple(round(v * 2) for v in (x - 90, y - 100, x + 90, y + 40))
        assert old_box in state()["boxes"]
        capture(f"artfirst-{start}-before")
        clean_before = capture(f"artfirst-{start}-floor-before", True).crop(region)
        for i in range(start, start + 2):
            page.keyboard.press(KEYS[tuple(replay[i])])
            frame.wait_for_function("n=>__artfirst.state.moves===n", arg=i+1)
            page.wait_for_timeout(225)
        assert old_box not in state()["boxes"] and new_box in state()["boxes"]
        capture(f"artfirst-{start}-after")
        clean_after = capture(f"artfirst-{start}-floor-after", True).crop(region)
        assert not ImageChops.difference(clean_before, clean_after).getbbox(), "stale actor pixels"
        clean_after.save(OUT / f"artfirst-{start}-vacated-floor.png")
    # The retraced edge at D0 covers masonry, not the neighboring floor.
    assert frame.evaluate("Number.isFinite(__artfirst.wallDepthAt(555,536))")
    assert frame.evaluate("!Number.isFinite(__artfirst.wallDepthAt(546,536))")
    advance(len(replay))
    assert state()["won"] and state()["solved"]
    assert state()["moves"] == 117 and state()["pushes"] == 23
    assert not errors, errors
    print("PASS bookshelf click, two wall-adjacent crate pushes, wall edge and full solution")


with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=os.environ.get("CHROMIUM_PATH"),
        args=["--no-sandbox", "--disable-gpu"],
    )
    test(browser.new_page(viewport={"width": 1408, "height": 1056}))
    browser.close()
