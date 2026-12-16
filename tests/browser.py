"""Run from the repository root after installing Playwright and Pillow."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright, expect


def upload(page, payload, mime="image/png"):
    page.locator("#file").set_input_files({
        "name": "screen.png", "mimeType": mime, "buffer": payload
    })


def select(page, start, end, height=400):
    box = page.locator("#original").bounding_box()
    x = box["x"] + box["width"] / 2
    page.mouse.move(x, round(box["y"] + box["height"] * start / height))
    page.mouse.down()
    page.mouse.move(x, round(box["y"] + box["height"] * end / height), steps=4)
    page.mouse.up()


def verify(browser, folder):
    page = browser.new_page(viewport={"width": 1200, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(Path("index.html").resolve().as_uri())
    page.locator("#demo").click()
    expect(page.locator("#size")).to_have_text("900 × 499 px")
    page.locator("#undo").click()
    expect(page.locator("#size")).to_have_text("900 × 1030 px")
    page.locator("#redo").click()
    page.locator("#cuts button").click()
    expect(page.locator("#cuts button")).to_have_count(0)

    upload(page, b"invalid")
    expect(page.locator("#notice")).to_contain_text("损坏")
    expect(page.locator("#size")).to_have_text("900 × 1030 px")
    original = Image.new("RGB", (600, 400))
    for y in range(400):
        original.paste((y % 256, y // 256, 170), (0, y, 600, y+1))
    buffer = BytesIO()
    original.save(buffer, "PNG")
    upload(page, buffer.getvalue())
    expect(page.locator("#size")).to_have_text("600 × 400 px")
    # Map one CSS pixel to one image row across engines with different rounding.
    scale = page.add_style_tag(content="#original {width:600px}")
    select(page, 50, 150)
    select(page, 200, 120)
    select(page, 260, 350)
    expect(page.locator("#cuts button")).to_have_count(2)
    expect(page.locator("#size")).to_have_text("600 × 220 px")
    with page.expect_download() as download:
        page.locator("#save").click()
    path = Path(folder) / "result.png"
    download.value.save_as(path)
    out = Image.open(path).convert("RGB")
    assert out.size == (600, 220)
    for start, end, dest in [(0, 50, 0), (200, 260, 80), (350, 400, 170)]:
        kept = original.crop((0, start, 600, end))
        actual = out.crop((0, dest, 600, dest+end-start))
        assert not ImageChops.difference(kept, actual).getbbox()
    page.locator("#reset").click()
    page.keyboard.press("Control+z")
    expect(page.locator("#cuts button")).to_have_count(2)
    page.keyboard.press("Control+Shift+z")
    expect(page.locator("#cuts button")).to_have_count(0)
    select(page, 30, 40)
    expect(page.locator("#notice")).to_contain_text("30 px")
    scale.evaluate("style => style.remove()")
    tall = BytesIO()
    Image.new("RGB", (600, 4000), "white").save(tall, "PNG")
    upload(page, tall.getvalue())
    expect(page.locator("#size")).to_have_text("600 × 4000 px")
    pane = page.locator("#sourcePane").bounding_box()
    page.mouse.move(pane["x"]+50, pane["y"]+60)
    page.mouse.down()
    page.mouse.move(pane["x"]+50, pane["y"]+pane["height"]-3)
    for _ in range(100):
        if page.locator("#sourcePane").evaluate("pane => pane.scrollTop") > 600:
            break
        page.wait_for_timeout(50)
    else:
        raise AssertionError("Edge scroll did not cross one viewport")
    page.keyboard.press("Escape")
    page.mouse.up()
    expect(page.locator("#size")).to_have_text("600 × 4000 px")
    expect(page.locator("#save")).to_be_enabled()
    page.set_viewport_size({"width": 360, "height": 740})
    page.emulate_media(color_scheme="dark")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print(browser.browser_type.name, "passed")


if __name__ == "__main__":
    with sync_playwright() as playwright, TemporaryDirectory() as folder:
        for engine in (playwright.chromium, playwright.firefox, playwright.webkit):
            browser = engine.launch()
            verify(browser, folder)
            browser.close()
