"""Local smoke test. Install Playwright with Chromium and Pillow to run it."""
from io import BytesIO
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def exercise(browser, url, fmt, path):
    image = Image.new("RGB", (980, 410), "white")
    canvas = ImageDraw.Draw(image)
    font = ImageFont.truetype(os.environ.get("RDACTOR_TEST_FONT", "DejaVuSans.ttf"), 54)
    canvas.text((52, 68), "SAMPLE PATIENT", font=font, fill="black")
    canvas.text((52, 240), "TOTAL 125.00", font=font, fill="black")
    filename = path / ("synthetic." + fmt)
    image.save(filename)
    original = filename.read_bytes()
    page = browser.new_page(accept_downloads=True, viewport={"width":1200,"height":920})
    observed, errors = [], []
    page.on("request", lambda req: observed.append((req.method, req.url)))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda msg: print(msg.text[:240]) if msg.type == "error" else None)
    page.goto(url)
    page.locator("#choose").set_input_files(filename)
    page.locator("#imageReview").wait_for()
    page.locator("#findImageText").click()
    expect(page.locator("#findImageText")).to_be_enabled(timeout=45000)
    print(fmt, page.locator("#imageReviewStatus").inner_text())
    line = page.locator("#imageTextSuggestions button").filter(has_text="PATIENT")
    assert line.count() == 1, page.locator('#imageTextSuggestions').inner_text()
    line.click()
    save = page.locator("#downloadMaskedImage")
    check = page.locator("#confirmImageMasks")
    assert save.is_disabled()
    check.check()
    assert save.is_enabled()
    page.locator("#undoImageMask").click()
    assert not check.is_checked() and save.is_disabled()
    line.click()
    check.check()
    page.locator("summary").click()
    for name, value in zip(["Left", "Top", "Width", "Height"], ["0", "0", "15", "8"]):
        page.locator("#mask" + name).fill(value)
    page.locator("#addCoordinateMask").click()
    assert not check.is_checked() and save.is_disabled()
    check.check()
    with page.expect_download() as receipt:
        save.click()
    exported = Image.open(receipt.value.path())
    assert exported.format == "PNG" and exported.size == image.size
    output = exported.convert("RGB")
    assert output.getpixel((10, 10)) == (0, 0, 0)
    assert output.crop((60, 91, 310, 105)).getbbox() is None
    assert output.getpixel((900, 350)) == (255, 255, 255)
    assert output.crop((40,240,430,310)).getextrema()[0][0] < 30
    assert original == filename.read_bytes()
    page.locator("#closeImageReview").click()
    assert page.locator("#imageReview").is_hidden() and not check.is_checked()
    assert all(method == "GET" and address.startswith(url + "/") for method, address in observed), observed
    assert not errors, errors
    print("Verified re-confirmation, black pixels, intact original and visible total. Local GETs", len(observed))
    if os.getenv("RDACTOR_SNAPSHOT"):
        page.set_viewport_size({"width":390,"height":840})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.screenshot(path=os.environ["RDACTOR_SNAPSHOT"])
    page.close()


def identifier_review(browser, url, path):
    image = Image.new("RGB", (1400, 1000), "white")
    canvas = ImageDraw.Draw(image)
    font = ImageFont.truetype(os.environ.get("RDACTOR_TEST_FONT", "DejaVuSans.ttf"), 54)
    for y, text in [(54, "PATIENT TEST ALPHA"), (252, "CLAIM ID: 819307521"),
                    (470, "Total charges: $325.70"), (658, "Amount due: $197.45")]:
        canvas.text((70, y), text, font=font, fill="black")
    filename = path / "identifier-check.png"
    image.save(filename)
    page = browser.new_page(accept_downloads=True, viewport={"width":390, "height":844})
    observed, errors = [], []
    page.on("request", lambda req: observed.append((req.method, req.url)))
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(url)
    el = page.locator
    el("#choose").set_input_files(filename)
    el("#imageReview").wait_for()
    find = el("#findImageText")
    confirm = el("#confirmImageMasks")
    save = el("#downloadMaskedImage")
    undo = el("#undoImageMask")
    warnings = el("#uncoveredIdentifiers")
    keep = warnings.locator("input")
    detect = el("#imageTextSuggestions button")
    find.click()
    expect(find).to_be_enabled(timeout=45000)
    assert keep.count() == 2
    assert "819307521" not in el("body").inner_text()
    assert "TEST ALPHA" not in el("body").inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    detect.filter(has_text="PATIENT").click()
    assert keep.count() == 1 and "CLAIM ID" in warnings.inner_text()
    assert confirm.is_disabled() and save.is_disabled()
    keep.check()
    assert confirm.is_enabled() and save.is_disabled()
    confirm.check()
    assert save.is_enabled()
    keep.uncheck()
    assert confirm.is_disabled() and not confirm.is_checked() and save.is_disabled()
    keep.check()
    confirm.check()
    find.click()
    assert confirm.is_disabled() and not confirm.is_checked() and save.is_disabled()
    expect(find).to_be_enabled(timeout=45000)
    assert not keep.is_checked() and confirm.is_disabled()
    keep.check()
    confirm.check()
    el("summary").click()

    def cover(left, width):
        for name, value in zip(["Left", "Top", "Width", "Height"], [left, 20, width, 17]):
            el("#mask" + name).fill(str(value))
        el("#addCoordinateMask").click()

    cover(0, 23)
    assert keep.count() == 1 and not keep.is_checked() and confirm.is_disabled()
    assert not confirm.is_checked() and save.is_disabled()
    cover(23, 77)
    assert warnings.is_hidden() and confirm.is_enabled() and save.is_disabled()
    confirm.check()
    undo.click()
    assert keep.count() == 1 and not keep.is_checked() and confirm.is_disabled()
    assert save.is_disabled() and not confirm.is_checked()
    warnings.locator("button").click()
    assert warnings.is_hidden() and confirm.is_enabled()
    confirm.check()
    with page.expect_download() as receipt:
        save.click()
    with Image.open(receipt.value.path()) as result:
        rgb = result.convert("RGB")
        assert rgb.crop((80, 78, 520, 99)).getbbox() is None
        assert rgb.crop((80, 270, 625, 295)).getbbox() is None
        assert rgb.crop((50, 470, 850, 565)).getextrema()[0][0] < 30
    undo.click()
    keep.check()
    confirm.check()
    el("#closeImageReview").click()
    assert warnings.is_hidden() and keep.count() == 0 and not confirm.is_checked()
    # Manual masking remains available on a new image without a recognition pass.
    el("#choose").set_input_files(filename)
    el("#imageReview").wait_for()
    if not el("#maskLeft").is_visible():
        el("summary").click()
    cover(0, 100)
    assert warnings.is_hidden() and save.is_disabled()
    confirm.check()
    assert save.is_enabled()
    assert all(method == "GET" and address.startswith(url + "/") for method, address in observed)
    assert not errors, errors
    page.close()
    print("Verified identifier reminders, selective acknowledgement, adjacent masks, reset and manual mode.")


def main():
    with subprocess.Popen([sys.executable, str(ROOT/'rdactor/serve.py'), '--port','0'],
                          stdout=subprocess.PIPE, text=True) as server:
        try:
            url = server.stdout.readline().split()[3]
            with sync_playwright() as runner, tempfile.TemporaryDirectory() as tmp:
                browser = runner.chromium.launch(executable_path=os.getenv("CHROMIUM"))
                api = browser.new_context().request
                assert api.get(url+"/not-included").status == 404
                assert api.post(url+"/").status == 501
                archive = ZipFile(BytesIO(api.get(url + '/source.zip').body()))
                assert "rdactor/serve.py" in archive.namelist() and "LICENSE" in archive.namelist()
                for fmt in ("png", "jpeg"):
                    exercise(browser, url, fmt, Path(tmp))
                identifier_review(browser, url, Path(tmp))
                browser.close()
        finally:
            server.terminate()


if __name__ == "__main__":
    main()
