"""Walk a list of pages in Chrome and keep a screenshot and measurements of each.

Usage: python3 shoot.py <base-url> <out-dir> <width> <height> name=path [name=path ...]
       add  --full   to also keep a full-page screenshot
       add  --touch  for a phone (touch, mobile viewport)
Writes <out>/<name>-<width>.jpg and appends one JSON line per page to <out>/metrics.jsonl
"""
import json
import sys
import time
from playwright.sync_api import sync_playwright

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = {a for a in sys.argv[1:] if a.startswith("--")}
base, out, W, H = args[0].rstrip("/"), args[1], int(args[2]), int(args[3])
pages = [a.split("=", 1) for a in args[4:]]

PROBE = r"""
() => {
  const all = [...document.querySelectorAll('*')];
  const cs = e => getComputedStyle(e);
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const blur = all.filter(e => cs(e).backdropFilter && cs(e).backdropFilter !== 'none');
  const sizes = {}, colors = {}, fams = {}, radii = {};
  let tiny = 0, texts = 0, upper = 0, grad = 0;
  for (const e of all) {
    if (!vis(e)) continue;
    const s = cs(e);
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (own) {
      texts++;
      const fs = Math.round(parseFloat(s.fontSize) * 10) / 10;
      sizes[fs] = (sizes[fs] || 0) + 1;
      colors[s.color] = (colors[s.color] || 0) + 1;
      const f = s.fontFamily.split(',')[0].trim();
      fams[f] = (fams[f] || 0) + 1;
      if (fs < 11) tiny++;
      if (s.textTransform === 'uppercase') upper++;
      if (s.backgroundClip === 'text' || s.webkitBackgroundClip === 'text') grad++;
    }
    const br = s.borderTopLeftRadius;
    if (br && br !== '0px') radii[br] = (radii[br] || 0) + 1;
  }
  const de = document.documentElement;
  const wide = all.filter(e => vis(e) && e.getBoundingClientRect().right > innerWidth + 2
                    && !e.closest('[style*="overflow"]')).length;
  const iconOnly = [...document.querySelectorAll('a,button')].filter(e => vis(e)
        && !e.textContent.trim() && !e.getAttribute('aria-label') && !e.getAttribute('title')).length;
  const anim = document.getAnimations ? document.getAnimations() : [];
  const infinite = anim.filter(a => a.effect && a.effect.getComputedTiming().iterations === Infinity
                                && a.playState === 'running').length;
  return {
    title: document.title, h1: (document.querySelector('h1') || {}).innerText || '',
    elements: all.length, docH: de.scrollHeight, docW: de.scrollWidth, vw: innerWidth,
    hscroll: de.scrollWidth > innerWidth + 1,
    blur: blur.length, blurVisible: blur.filter(vis).length,
    textNodes: texts, fontSizes: sizes, nSizes: Object.keys(sizes).length,
    nColors: Object.keys(colors).length, fams, tinyText: tiny, uppercase: upper, gradText: grad,
    nRadii: Object.keys(radii).length, overflowRight: wide, unnamedIconControls: iconOnly,
    runningAnimations: anim.filter(a => a.playState === 'running').length, infiniteAnimations: infinite,
    imgs: document.images.length, brokenImgs: [...document.images].filter(i => i.complete && !i.naturalWidth).length,
    forms: document.forms.length, inputs: document.querySelectorAll('input,select,textarea').length,
    tables: document.querySelectorAll('table').length, rows: document.querySelectorAll('tr').length,
  };
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--force-color-profile=srgb", "--hide-scrollbars"])
    ctx_kw = dict(viewport={"width": W, "height": H}, device_scale_factor=1)
    if "--touch" in flags:
        ctx_kw.update(has_touch=True, is_mobile=True, device_scale_factor=2)
    if "--light" in flags:
        ctx_kw.update(color_scheme="light")
    if "--reduce" in flags:
        ctx_kw.update(reduced_motion="reduce")
    ctx = b.new_context(**ctx_kw)
    for name, path in pages:
        page = ctx.new_page()
        errs, fails = [], []
        page.on("console", lambda m: errs.append(m.type + ": " + m.text[:300]) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
        page.on("requestfailed", lambda r: fails.append(r.url[-120:]))
        resp_bad = []
        page.on("response", lambda r: resp_bad.append("%s %s" % (r.status, r.url[-120:])) if r.status >= 400 else None)
        t = time.perf_counter()
        try:
            page.goto(base + path, wait_until="load", timeout=60000)
        except Exception as e:                      # noqa: BLE001
            errs.append("goto: " + str(e)[:200])
        load_ms = round((time.perf_counter() - t) * 1000)
        page.wait_for_timeout(1200)                 # let the reveal and entry animations settle
        try:
            m = page.evaluate(PROBE)
            nav = page.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0] || {};
                const fp = performance.getEntriesByType('paint').map(p => [p.name, Math.round(p.startTime)]);
                return {dcl: Math.round(n.domContentLoadedEventEnd||0), load: Math.round(n.loadEventEnd||0),
                        transfer: n.transferSize||0, decoded: n.decodedBodySize||0, paint: fp}; }""")
        except Exception as e:                      # noqa: BLE001
            m, nav = {"probe_error": str(e)[:200]}, {}
        shot_err = None
        try:
            page.screenshot(path=f"{out}/{name}-{W}.jpg", type="jpeg", quality=82, timeout=60000)
            if "--full" in flags and (m.get("docH") or 0) <= 16000:
                page.screenshot(path=f"{out}/{name}-{W}-full.jpg", type="jpeg", quality=72,
                                full_page=True, timeout=60000)
        except Exception as e:                      # noqa: BLE001
            shot_err = str(e)[:160]
        rec = {"name": name, "path": path, "w": W, "h": H, "load_ms": load_ms, "nav": nav,
               "console": errs[:12], "failed": fails[:8], "bad": resp_bad[:8], "shot_err": shot_err, **m}
        with open(out + "/metrics.jsonl", "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(name, path, load_ms, "ms", "els", m.get("elements"), "blur", m.get("blur"),
              "hscroll", m.get("hscroll"), "console", len(errs), "bad", len(resp_bad))
        page.close()
    b.close()
