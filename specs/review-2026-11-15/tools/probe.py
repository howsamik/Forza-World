"""Measure, per page: where the content starts, nested scrollers, unstyled
controls, keyboard reach, and the accessibility rules axe-core can check.

Usage: python3 probe.py <base-url> <out.json> <width> <height> name=path ...
"""
import json
import os
import sys
from playwright.sync_api import sync_playwright

base, out, W, H = sys.argv[1].rstrip("/"), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
pages = [a.split("=", 1) for a in sys.argv[5:]]
AXE = open(os.environ.get("IFMA_AXE", "/home/claude/ifma/axe/package/axe.min.js")).read()

JS = r"""
() => {
  const cs = e => getComputedStyle(e);
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && cs(e).visibility !== 'hidden'; };
  const all = [...document.querySelectorAll('body *')].filter(vis);
  // first row of real content
  const firstRow = document.querySelector('main table tbody tr, .wgrid table tbody tr, table tbody tr');
  const firstTable = document.querySelector('table');
  const h1 = document.querySelector('h1');
  // nested scrollers: boxes that scroll on their own inside the page
  const scrollers = all.filter(e => {
    const s = cs(e);
    return (/(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 4 && e.clientHeight > 60)
        || (/(auto|scroll)/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 4 && e.clientWidth > 200);
  }).map(e => ({ tag: e.tagName, cls: (e.className || '').toString().slice(0, 60),
                 ch: e.clientHeight, sh: e.scrollHeight, cw: e.clientWidth, sw: e.scrollWidth,
                 y: cs(e).overflowY, x: cs(e).overflowX }));
  // controls left in the browser's default paint
  const whiteSelects = [...document.querySelectorAll('select')].filter(vis).filter(e => {
    const bg = cs(e).backgroundColor; return bg === 'rgb(255, 255, 255)' || bg === 'rgb(239, 239, 239)';
  }).length;
  const defaultLinks = all.filter(e => cs(e).color === 'rgb(0, 0, 238)').length;
  const nativeChecks = [...document.querySelectorAll('input[type=checkbox],input[type=radio]')].filter(vis)
        .filter(e => cs(e).appearance !== 'none').length;
  // things that act like buttons but cannot be tabbed to
  const mouseOnly = all.filter(e => {
    const t = e.tagName;
    if (['A','BUTTON','INPUT','SELECT','TEXTAREA','LABEL','SUMMARY','OPTION'].includes(t)) return false;
    if (e.closest('a,button,label,summary')) return false;
    if (cs(e).cursor !== 'pointer') return false;
    if (e.parentElement && cs(e.parentElement).cursor === 'pointer') return false;
    return e.tabIndex < 0;
  }).map(e => (e.tagName + '.' + (e.className || '').toString().split(' ')[0])).reduce((m, k) => (m[k] = (m[k] || 0) + 1, m), {});
  const hidden = [...document.querySelectorAll('input[type=file]')].filter(e => cs(e).display === 'none').length;
  const small = all.filter(e => {
    if (!['A','BUTTON','INPUT','SELECT'].includes(e.tagName)) return false;
    if (e.tagName === 'INPUT' && ['hidden'].includes(e.type)) return false;
    const r = e.getBoundingClientRect(); return r.width < 24 || r.height < 24;
  }).length;
  const targets = all.filter(e => ['A','BUTTON','INPUT','SELECT'].includes(e.tagName)).length;
  return {
    h1: h1 ? h1.innerText.slice(0, 60) : null, h1Top: h1 ? Math.round(h1.getBoundingClientRect().top) : null,
    h1Size: h1 ? cs(h1).fontSize : null,
    firstRowTop: firstRow ? Math.round(firstRow.getBoundingClientRect().top + scrollY) : null,
    firstTableTop: firstTable ? Math.round(firstTable.getBoundingClientRect().top + scrollY) : null,
    vh: innerHeight, scrollers, whiteSelects, defaultLinks, nativeChecks, mouseOnly, hiddenFileInputs: hidden,
    smallTargets: small, targets,
    titleAttrOnly: [...document.querySelectorAll('[title]')].filter(vis).length,
    lang: document.documentElement.lang, hasMain: !!document.querySelector('main'),
    headings: [...document.querySelectorAll('h1,h2,h3,h4')].filter(vis).map(h => h.tagName).join(''),
    skipLink: !!document.querySelector('a[href^="#"][class*=skip]'),
  };
}
"""

res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--force-color-profile=srgb"])
    ctx = b.new_context(viewport={"width": W, "height": H})
    for name, path in pages:
        page = ctx.new_page()
        page.goto(base + path, wait_until="load", timeout=60000)
        page.wait_for_timeout(1300)
        m = page.evaluate(JS)
        # keyboard: how many Tab presses until focus is inside the page's own content
        stops = []
        for _ in range(14):
            page.keyboard.press("Tab")
            stops.append(page.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
                const s = getComputedStyle(e); const r = e.getBoundingClientRect();
                return { t: e.tagName, txt: (e.innerText || e.getAttribute('aria-label') || e.name || '').trim().slice(0, 24),
                         ring: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0 ? s.outlineColor : (s.boxShadow !== 'none' ? 'shadow' : ''),
                         onscreen: r.top >= 0 && r.bottom <= innerHeight && r.width > 0 }; }"""))
        m["tabStops"] = stops
        try:
            page.evaluate(AXE)
            ax = page.evaluate("""async () => { const r = await axe.run(document, { resultTypes: ['violations'],
                 runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] } });
                 return r.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length,
                    ex: v.nodes.slice(0, 3).map(n => (n.html || '').slice(0, 140) + ' || ' + ((n.any[0] || n.all[0] || n.none[0] || {}).message || '').slice(0, 150)) })); }""")
        except Exception as e:                      # noqa: BLE001
            ax = [{"id": "axe-error", "impact": str(e)[:200], "n": 0, "ex": []}]
        m["axe"] = ax
        res[name] = m
        print(name, "firstRowTop", m["firstRowTop"], "scrollers", len(m["scrollers"]), "whiteSel", m["whiteSelects"],
              "blueLinks", m["defaultLinks"], "mouseOnly", sum(m["mouseOnly"].values()),
              "axe", [(a["id"], a["n"]) for a in ax][:8])
        page.close()
    b.close()
json.dump(res, open(out, "w"), indent=1)
