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

    page.goto(URL + "/", wait_until="domcontentloaded")
    room = page.locator("#room")
    inventory = page.locator("#inventory")

    def click_at(x, y):
        rect = room.bounding_box()
        room.click(position={"x": rect["width"] * x / 1085, "y": rect["height"] * y / 566})

    def select_item(name):
        inventory.get_by_alt_text(name, exact=True).click()

    def wait_text(message):
        page.wait_for_function(
            "message => document.querySelector('#popup').textContent.includes(message)",
            arg=message,
        )

    def wait_hotspot(x, y, title):
        rect = room.bounding_box()
        page.mouse.move(rect["x"], rect["y"])
        room.hover(position={"x": rect["width"] * x / 1085, "y": rect["height"] * y / 566})
        page.wait_for_function("title => document.querySelector('#hover').textContent === title", arg=title)

    assert inventory.locator(".slot").count() == 0
    assert page.locator("#cellarFrame").count() == 0
    click_at(230, 460)
    select_item("Krabička sirek")
    click_at(770, 310)
    wait_text("zapálíš svíci")
    # The click handler speaks before the light transition changes hotspots.
    page.wait_for_timeout(1450)
    wait_hotspot(200, 250, "Zaprášené knihy")
    click_at(200, 250)
    wait_text("Bez vodítka")
    click_at(200, 250)
    select_item("Stříbrný klíček")
    click_at(235, 470)
    select_item("Popsaný pergamen")
    click_at(785, 150)
    wait_text("Přiložíš pergamen")
    click_at(200, 250)
    wait_text("Za knihovnou se objevily")
    click_at(110, 265)
    iframe = page.locator("#cellarFrame")
    iframe.wait_for()
    assert iframe.get_attribute("src") == "core.html"
    frame = iframe.element_handle().content_frame()
    frame.wait_for_function("() => !!window.__core")
    assert frame.evaluate("__core.state.moves") == 0
    canvas = frame.locator("#game")
    canvas.screenshot(path=str(OUT / "vault-start.png"))
    rect = canvas.bounding_box()
    page.mouse.click(rect["x"] + 882 * rect["width"] / 1085,
                     rect["y"] + 310 * rect["height"] / 566)
    frame.wait_for_function("() => __core.state.moves === 1")
    frame.locator("#undo").click()
    assert frame.evaluate("__core.state.moves") == 0
    page.keyboard.press("ArrowUp")
    assert frame.evaluate("__core.state.moves") == 0, "walked through rear wall"
    frame.evaluate("""() => {
      for (const step of __core.SOLUTION) {
        const key = {U:'ArrowUp',D:'ArrowDown',L:'ArrowLeft',R:'ArrowRight'}[step];
        document.dispatchEvent(new KeyboardEvent('keydown', {key}));
      }
    }""")
    solved = frame.evaluate("__core.state")
    assert solved["sealed"] and solved["moves"] == 171 and solved["pushes"] == 38
    page.keyboard.press("z")
    assert not frame.evaluate("__core.state.sealed")
    page.keyboard.press("ArrowUp")
    frame.wait_for_function("() => __core.state.sealed")
    assert not frame.evaluate("__core.state.hasKey")
    canvas.screenshot(path=str(OUT / "vault-key.png"))
    rect = canvas.bounding_box()
    def tap(x, y):
        page.touchscreen.tap(rect["x"] + x * rect["width"] / 1085,
                             rect["y"] + y * rect["height"] / 566)
    tap(185, 235)
    frame.wait_for_function("() => document.querySelector('#hint').textContent.includes('klíč')")
    assert frame.evaluate("__core.state.moves") == 171
    tap(304, 299)
    frame.wait_for_function("() => __core.state.hasKey", timeout=10000)
    assert frame.evaluate("__core.state.moves") == 178
    page.keyboard.press("z")
    assert not frame.evaluate("__core.state.hasKey")
    tap(304, 299)
    frame.wait_for_function("() => __core.state.hasKey")
    canvas.screenshot(path=str(OUT / "vault-open.png"))
    rect = canvas.bounding_box()
    page.touchscreen.tap(rect["x"] + 185 * rect["width"] / 1085,
                         rect["y"] + 235 * rect["height"] / 566)
    frame.wait_for_function("() => __core.state.done", timeout=10000)
    assert frame.evaluate("__core.state.moves") == 181
    frame.locator("#restart").click()
    assert frame.evaluate("__core.state.moves") == 0
    assert not errors, errors
    print("PASS bookshelf, vault movement, seals, undo, touch exit and reset")

    # Exercise the archived painted scene separately in the same viewport.
    frame.goto(URL + "/cellar-artfirst.html")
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

    def click_world(x, y, touch):
        canvas = frame.locator("#game")
        rect = canvas.bounding_box()
        width, height = frame.evaluate("[__artfirst.level.width, __artfirst.level.height]")
        px = rect["x"] + x * rect["width"] / width
        py = rect["y"] + y * rect["height"] / height
        if touch:
            page.touchscreen.tap(px, py)
        else:
            page.mouse.click(px, py)

    def check_exit_clicks(touch):
        frame.evaluate("__artfirst.reset()")
        advance(109)
        assert not state()["solved"]
        old = state()
        click_world(1231, 690, touch)
        frame.wait_for_function(
            "() => document.querySelector('#message.show')?.textContent === 'The door is locked.'"
        )
        page.wait_for_timeout(225)
        assert state() == old
        # The floor tile remains independently reachable before and after the
        # last seal. It must not be interpreted as a click through the exit.
        x, y = frame.evaluate("__artfirst.project([9,22])")
        for move in (109, 110):
            frame.evaluate("__artfirst.reset()")
            advance(move)
            assert state()["solved"] == (move == 110)
            click_world(x, y, touch)
            frame.wait_for_function(
                "() => __artfirst.state.player.join() === '9,22'", timeout=6000
            )
            # Allow the in-flight last step to settle: an old extra queued
            # exit step would otherwise pass through this observed tile.
            page.wait_for_timeout(450)
            assert state()["player"] == [9, 22] and not state()["won"]
        frame.evaluate("__artfirst.reset()")
        advance(110)
        click_world(1231, 690, touch)
        frame.wait_for_function("() => __artfirst.state.won", timeout=6000)
        assert state()["moves"] == 117 and state()["pushes"] == 23

    check_exit_clicks(touch=False)
    page.set_viewport_size({"width": 390, "height": 844})
    check_exit_clicks(touch=True)
    page.set_viewport_size({"width": 1408, "height": 1056})
    frame.evaluate("__artfirst.reset()")
    print("PASS floor/gate hit testing via desktop mouse and narrow-screen touch")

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
    for start, old_box in ((36, [3, 5]), (57, [4, 11]), (77, [8, 5]), (102, [10, 10])):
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
        assert old_box not in state()["boxes"] and old_box != state()["player"]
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
    print("PASS dark-room inventory, bookshelf passage, four vacated crate tiles, wall edge and full solution")


with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=os.environ.get("CHROMIUM_PATH"),
        args=["--no-sandbox", "--disable-gpu"],
    )
    test(browser.new_page(viewport={"width": 1408, "height": 1056}, has_touch=True))
    browser.close()
