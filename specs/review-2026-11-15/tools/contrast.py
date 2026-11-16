"""Contrast of every visible text run against what is actually painted behind it.

axe-core cannot judge text on glass, gradients or pictures (it reports those
as 'incomplete'), and that is most of this app. This reads the text colour
from the page and the background from a screenshot: the median colour of the
ring of pixels just outside the text's box.

Usage: python3 contrast.py <base-url> <out.json> <width> <height> name=path ...
"""
import io
import json
import statistics
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

base, out, W, H = sys.argv[1].rstrip("/"), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
pages = [a.split("=", 1) for a in sys.argv[5:]]

JS = r"""
() => {
  const res = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.textContent.trim();
    if (t.length < 2) continue;
    const e = n.parentElement;
    if (!e) continue;
    const s = getComputedStyle(e);
    if (s.visibility === 'hidden' || s.display === 'none' || parseFloat(s.opacity) === 0) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const r = range.getBoundingClientRect();
    if (r.width < 4 || r.height < 4 || r.top < 0 || r.bottom > innerHeight || r.left < 0 || r.right > innerWidth) continue;
    // effective opacity up the tree
    let op = 1, p = e;
    while (p && p !== document.documentElement) { op *= parseFloat(getComputedStyle(p).opacity); p = p.parentElement; }
    res.push({ t: t.slice(0, 40), x: r.left, y: r.top, w: r.width, h: r.height, color: s.color, op,
               fs: parseFloat(s.fontSize), fw: parseInt(s.fontWeight) || 400,
               cls: (typeof e.className === 'string' ? e.className : (e.getAttribute('class') || '')).split(' ').slice(0, 2).join('.'), tag: e.tagName,
               upper: s.textTransform === 'uppercase', ls: s.letterSpacing });
  }
  return res;
}
"""


def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def parse(c):
    inner = c[c.index("(") + 1:c.rindex(")")]
    if c.startswith("color("):                 # color(srgb r g b / a), channels 0..1
        parts = inner.replace("/", " ").split()[1:]
        v = [float(x) for x in parts]
        return [x * 255 for x in v[:3]], (v[3] if len(v) > 3 else 1.0)
    v = [float(x) for x in inner.replace("/", ",").split(",")]
    return v[:3], (v[3] if len(v) > 3 else 1.0)


res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--force-color-profile=srgb", "--hide-scrollbars"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
    for name, path in pages:
        page = ctx.new_page()
        page.goto(base + path, wait_until="load", timeout=60000)
        page.wait_for_timeout(1500)
        runs = page.evaluate(JS)
        im = Image.open(io.BytesIO(page.screenshot(type="png"))).convert("RGB")
        px = im.load()
        fails, total = [], 0
        for r in runs:
            x0, y0 = int(r["x"]) - 3, int(r["y"]) - 3
            x1, y1 = int(r["x"] + r["w"]) + 3, int(r["y"] + r["h"]) + 3
            ring = []
            for x in range(max(0, x0), min(W, x1), 2):
                for y in (y0, y1):
                    if 0 <= y < H:
                        ring.append(px[x, y])
            for y in range(max(0, y0), min(H, y1), 2):
                for x in (x0, x1):
                    if 0 <= x < W:
                        ring.append(px[x, y])
            if len(ring) < 6:
                continue
            bg = tuple(statistics.median(c[i] for c in ring) for i in range(3))
            try:
                fg, a = parse(r["color"])
            except Exception:                       # noqa: BLE001
                continue
            a *= r["op"]
            eff = tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3))
            cr = ratio(eff, bg)
            large = r["fs"] >= 24 or (r["fs"] >= 18.66 and r["fw"] >= 700)
            total += 1
            if cr < (3.0 if large else 4.5):
                fails.append({"t": r["t"], "cr": round(cr, 2), "fs": r["fs"], "fw": r["fw"], "cls": r["tag"] + "." + r["cls"],
                              "fg": [round(v) for v in eff], "bg": [round(v) for v in bg], "upper": r["upper"]})
        res[name] = {"runs": total, "fail": len(fails), "below3": sum(1 for f in fails if f["cr"] < 3),
                     "items": sorted(fails, key=lambda f: f["cr"])}
        by = {}
        for f in fails:
            by.setdefault(f["cls"], []).append(f["cr"])
        top = sorted(by.items(), key=lambda kv: -len(kv[1]))[:6]
        print(f"{name:12} runs {total:4}  below AA {len(fails):4} ({100*len(fails)//max(total,1)}%)  below 3:1 {res[name]['below3']:3}  ",
              [(k, len(v), min(v)) for k, v in top])
        page.close()
    b.close()
json.dump(res, open(out, "w"), indent=0)
