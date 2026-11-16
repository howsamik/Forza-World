"""Open the states a still page does not show (add panels, pickers, popovers,
the timeline's season card, a toast, a focus ring) and measure a few moves.

Usage: python3 interact.py <base-url> <out-dir>
"""
import json
import sys
from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip("/"), sys.argv[2]
notes = {}


def shot(page, name, clip=None):
    page.screenshot(path=f"{out}/{name}.jpg", type="jpeg", quality=85, clip=clip, timeout=60000)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                          args=["--force-color-profile=srgb", "--hide-scrollbars"])
    ctx = b.new_context(viewport={"width": 1680, "height": 940})
    page = ctx.new_page()
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))

    # (j,k) how long the page takes to show itself: reveal and count-up
    page.goto(base + "/drivers", wait_until="commit")
    samples = []
    for i in range(16):
        samples.append(page.evaluate("""() => { const n = document.querySelector('.stat-num');
            const r = document.querySelectorAll('.reveal'); const inn = document.querySelectorAll('.reveal.in');
            const h1 = document.querySelector('h1');
            return [Math.round(performance.now()), n ? n.textContent : null, r.length, inn.length,
                    h1 ? getComputedStyle(h1.closest('.reveal') || h1).opacity : null]; }"""))
        page.wait_for_timeout(110)
    notes["reveal_and_countup"] = samples

    # (a) add panel and the nationality picker
    page.wait_for_timeout(600)
    page.click("button:has-text('New Driver')")
    page.wait_for_timeout(700)
    shot(page, "i01-drivers-add-panel")
    try:
        page.click("#add-panel .flag-current")
        page.wait_for_timeout(500)
        shot(page, "i02-flag-picker")
        notes["flag_picker"] = page.evaluate("""() => { const g = document.querySelector('#add-panel .flag-pop, #add-panel .flag-grid, .flag-pop');
            const cells = document.querySelectorAll('#add-panel .flag-cell, #add-panel [data-code]');
            return { cells: cells.length, cellTag: cells[0] ? cells[0].tagName : null,
                     focusable: cells[0] ? cells[0].tabIndex : null }; }""")
        page.keyboard.press("Escape")
    except Exception as e:                           # noqa: BLE001
        notes["flag_picker_error"] = str(e)[:200]

    # (b) customize popover, then edit mode
    page.goto(base + "/drivers", wait_until="load"); page.wait_for_timeout(1200)
    page.click(".lay-toggle")
    page.wait_for_timeout(400)
    shot(page, "i03-customize-popover")
    page.click(".lay-panel [data-act=edit]")
    page.wait_for_timeout(600)
    shot(page, "i04-edit-layout-mode")
    page.keyboard.press("Escape"); page.wait_for_timeout(300)
    notes["escape_leaves_edit_mode"] = page.evaluate(
        "() => !document.querySelector('.wgrid.editing, .wgrid.edit, body.editing, [data-editing=\"1\"]')")

    # (c) hovering a hub in the bar
    page.goto(base + "/", wait_until="load"); page.wait_for_timeout(1200)
    page.hover("nav a:has-text('World'), .fw-bar a:has-text('World')")
    page.wait_for_timeout(700)
    shot(page, "i05-nav-hover-world", clip={"x": 0, "y": 0, "width": 1680, "height": 420})

    # (d) timeline: the Seasons lens and a season's card
    page.goto(base + "/timeline", wait_until="load"); page.wait_for_timeout(1300)
    try:
        page.click("button:has-text('Seasons'), a:has-text('Seasons')")
        page.wait_for_timeout(1200)
        shot(page, "i06-timeline-seasons")
        blk = page.query_selector_all(".tlx-season")
        notes["timeline_blocks"] = len(blk)
        vis = [x for x in blk if x.is_visible()]
        if vis:
            vis[len(vis) // 2].hover()
            page.wait_for_timeout(900)
            shot(page, "i07-timeline-season-card")
    except Exception as e:                           # noqa: BLE001
        notes["timeline_error"] = str(e)[:200]

    # (e) the circuit form's sliders
    page.goto(base + "/circuits", wait_until="load"); page.wait_for_timeout(1000)
    page.click("button:has-text('New Circuit')"); page.wait_for_timeout(700)
    shot(page, "i08-circuit-add-panel")
    notes["circuit_slider_defaults"] = page.evaluate("""() => [...document.querySelectorAll('#add-panel input[type=hidden]')]
        .map(i => [i.name, i.value])""")

    # (f) a refusal's toast
    page.goto(base + "/settings", wait_until="load"); page.wait_for_timeout(900)
    page.evaluate("""() => { const f = document.createElement('form'); f.method = 'post'; f.action = '/settings/remove-test-data';
        const i = document.createElement('input'); i.name = 'confirm'; i.value = 'nope'; f.appendChild(i); document.body.appendChild(f); f.submit(); }""")
    page.wait_for_load_state("load"); page.wait_for_timeout(900)
    shot(page, "i09-toast-refusal", clip={"x": 880, "y": 0, "width": 800, "height": 300})
    notes["toast"] = page.evaluate("""() => [...document.querySelectorAll('.toast, .flash, [class*=toast]')].map(t =>
        ({ cls: t.className, txt: t.innerText.trim().slice(0, 90), border: getComputedStyle(t).borderColor,
           bg: getComputedStyle(t).backgroundColor, role: t.getAttribute('role'), live: t.getAttribute('aria-live') }))""")
    page.wait_for_timeout(5200)
    notes["toast_after_6s"] = page.evaluate("() => document.querySelectorAll('.toast, [class*=toast]').length")

    # (g,h) the results grid: boxes of the first row, the focus ring, what Enter does
    page.goto(base + "/formula-x/season19/results", wait_until="load"); page.wait_for_timeout(1200)
    notes["grid_row_boxes"] = page.evaluate("""() => { const tr = document.querySelector('table.rrg tbody tr');
        return [...tr.querySelectorAll('input,select')].map(e => { const r = e.getBoundingClientRect();
            return { name: e.name.replace(/_\\d+$/, ''), type: e.type, x: Math.round(r.left), right: Math.round(r.right),
                     y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }; }); }""")
    notes["grid_cols"] = page.evaluate("""() => [...document.querySelectorAll('table.rrg thead th')].map(th => {
        const r = th.getBoundingClientRect(); return [th.innerText.trim(), Math.round(r.left), Math.round(r.right)]; })""")
    notes["grid_autofocus"] = page.evaluate("() => document.activeElement ? document.activeElement.tagName : null")
    for _ in range(11):
        page.keyboard.press("Tab")
    page.wait_for_timeout(250)
    shot(page, "i10-focus-round-chip", clip={"x": 0, "y": 360, "width": 900, "height": 100})
    page.focus("table.rrg tbody tr input[type=number]")
    page.wait_for_timeout(200)
    shot(page, "i11-focus-finish-input", clip={"x": 980, "y": 650, "width": 700, "height": 120})
    # leave-with-changes guard
    page.fill("table.rrg tbody tr input[type=number]", "7")
    before = page.url
    page.click(".rr-chip:nth-child(2)")
    page.wait_for_load_state("load"); page.wait_for_timeout(500)
    notes["left_grid_with_unsaved_change"] = {"from": before, "to": page.url, "dialogs": list(dialogs)}

    # (l) a season page: how many controls sit in the Staff check
    page.goto(base + "/formula-x/season19", wait_until="load"); page.wait_for_timeout(1200)
    notes["season_forms"] = page.evaluate("""() => ({ forms: document.forms.length,
        posts: [...document.forms].map(f => f.getAttribute('action')).reduce((m, a) => { const k = (a || '').replace(/\\d+/g, 'N'); m[k] = (m[k] || 0) + 1; return m; }, {}) })""")

    # (m) driver profile: what it says about titles
    page.goto(base + "/drivers/100", wait_until="load"); page.wait_for_timeout(1000)
    notes["driver100_text_has_title_words"] = page.evaluate(
        "() => ({ champion: /champion|title|WDC/i.test(document.querySelector('main, body').innerText), text: document.body.innerText.slice(0, 600) })")

    json.dump(notes, open(out + "/interact.json", "w"), indent=1)
    b.close()
print(json.dumps(notes, indent=1)[:6000])
