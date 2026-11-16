"""Scroll a page the way a person does and keep one screenshot per screenful.

A full-page capture lays the whole document out at once and never fires the
scroll-driven reveals, so it shows panels a user would see as empty or the
other way round. This walks the page a viewport at a time instead.

Usage: python3 scrollshots.py <base-url> <out-dir> <width> <height> <max-tiles> name=path ...
Writes <out>/<name>-s<N>.jpg (downscaled to 1280 wide).
"""
import io
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

base, out, W, H, N = sys.argv[1].rstrip("/"), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
pages = [a.split("=", 1) for a in sys.argv[6:]]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--force-color-profile=srgb", "--hide-scrollbars"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
    for name, path in pages:
        page = ctx.new_page()
        page.goto(base + path, wait_until="load", timeout=60000)
        page.wait_for_timeout(1300)
        doc_h = page.evaluate("document.documentElement.scrollHeight")
        y, i = 0, 0
        while i < N:
            page.evaluate("y => window.scrollTo(0, y)", y)
            page.wait_for_timeout(750)
            real_y = page.evaluate("window.scrollY")
            png = page.screenshot(type="jpeg", quality=85, timeout=60000)
            im = Image.open(io.BytesIO(png))
            im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
            i += 1
            im.save(f"{out}/{name}-s{i}.jpg", quality=80)
            if real_y + H >= doc_h - 4:
                break
            y = real_y + H - 90          # keep a strip of overlap, as a wheel scroll does
        print(name, path, "docH", doc_h, "tiles", i)
        page.close()
    b.close()
