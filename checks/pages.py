"""Walk the app the way a reader would, and post its forms back the way a
browser would.

Two questions, asked of whatever database the app is pointed at:

  walk()             does every page the app offers answer?
  untouched_forms()  does a form saved exactly as it opened leave the
                     database exactly as it was?

The second is the one that finds the quiet damage. A Settings page that
crashes on save, a slider that stores its resting position, a bulk page
that writes its placeholder colours into 319 season entries: each is a
form whose untouched save is not a no-op. The form reader follows
specs/review-2026-11-15/tools/formpost.py.

Nothing here knows which database it is looking at. The callers - the
test suite and check.py - point the app at a throwaway one first.
"""
import io
import re
import sqlite3
import traceback
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qsl, urlencode

from werkzeug.datastructures import MultiDict
from werkzeug.exceptions import HTTPException
from werkzeug.routing import RequestRedirect

# Files and downloads, not pages.
# /_alive is the window's word that it is open (desktop.py): no page, 204.
SKIP = re.compile(r"^/(uploads|fonts|static)/|^/export/(csv|database)\b|^/favicon\.ico$|^/_alive$")
# Where a link came from, not where it goes. A page links to itself with
# these set to its own address, so following them unnormalised never ends.
VOLATILE = ("back", "row", "shine")
# A list's own settings: its order, a flag, a tile, a view (the Paddock),
# the Timeline's zoom, the Newsroom's paper, year and name.
# Each is opened on its own; a mix of two is the same rows again, and every
# mix of them on the real data is more pages than the walk's whole limit.
VIEWS = ("sort", "nat", "only", "view", "zoom", "paper", "year", "name")
REDIRECTS = (301, 302, 303, 307, 308)

# A POST form is "a save of what is on screen" when it goes to one of
# these. Adding, deleting, ending and granting are meant to change things.
SAVE_PREFIXES = ("edit_", "bulk_")
SAVE_ENDPOINTS = ("settings", "save_season_results",
                  "save_season_calendar")


class _Reader(HTMLParser):
    """The links and the forms of one page."""

    def __init__(self):
        super().__init__()
        self.links, self.forms = [], []
        self.cur, self.sel = None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "form":
            self.cur = {"action": a.get("action") or "",
                        "method": (a.get("method") or "get").lower(),
                        "multipart": "multipart" in (a.get("enctype") or ""),
                        "fields": [], "files": []}
            self.forms.append(self.cur)
        elif self.cur is not None and tag == "input":
            kind = (a.get("type") or "text").lower()
            if not a.get("name") or "disabled" in a:
                return
            if kind in ("submit", "button", "image", "reset"):
                return
            if kind == "file":
                self.cur["files"].append(a["name"])
            elif kind in ("checkbox", "radio"):
                if "checked" in a:
                    self.cur["fields"].append((a["name"], a.get("value", "on")))
            else:
                self.cur["fields"].append((a["name"], a.get("value") or ""))
        elif self.cur is not None and tag == "textarea" and a.get("name") \
                and "disabled" not in a:
            self.sel = ("textarea", a["name"], [])
        elif self.cur is not None and tag == "select" and a.get("name") \
                and "disabled" not in a:
            self.sel = ("select", a["name"], [])
        elif tag == "option" and self.sel and self.sel[0] == "select":
            self.sel[2].append((a.get("value"), "selected" in a))

    def handle_data(self, data):
        if self.sel and self.sel[0] == "textarea":
            self.sel[2].append(data)

    def handle_endtag(self, tag):
        if tag == "form":
            self.cur = None
        elif tag == "textarea" and self.sel and self.sel[0] == "textarea":
            if self.cur is not None:
                text = "".join(self.sel[2])
                # A browser drops one newline straight after <textarea>.
                if text.startswith("\n"):
                    text = text[1:]
                self.cur["fields"].append((self.sel[1], text))
            self.sel = None
        elif tag == "select" and self.sel and self.sel[0] == "select":
            opts = self.sel[2]
            # No option marked: a browser submits the first one.
            chosen = [v for v, picked in opts if picked] or ([opts[0][0]] if opts else [])
            if self.cur is not None and chosen:
                self.cur["fields"].append(
                    (self.sel[1], chosen[0] if chosen[0] is not None else ""))
            self.sel = None


def read_page(html):
    """(links, forms) of a rendered page."""
    r = _Reader()
    r.feed(html)
    return r.links, r.forms


def page_key(url):
    """One page, however it was reached."""
    parts = urlsplit(url)
    q = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
               if k not in VOLATILE)
    return parts.path + ("?" + urlencode(q) if q else "")


def mixed(url):
    """An address that mixes two or more of a list's settings."""
    return sum(1 for k, _v in parse_qsl(urlsplit(url).query) if k in VIEWS) > 1


def _endpoint(app, path, method="GET"):
    adapter = app.url_map.bind("localhost")
    try:
        return adapter.match(urlsplit(path).path, method=method)[0]
    except RequestRedirect:
        return None
    except HTTPException:
        return None


def walk(app, client, per_endpoint=None, limit=20000, progress=None):
    """GET every page reachable from the dashboard, and every address
    that takes no argument. GET only: nothing is posted. A list's settings
    are opened one at a time, not mixed (`mixed`).

    `per_endpoint` caps how many pages of one kind are opened (the 99th
    driver profile is the first one again, with other numbers in it).

    Returns (pages, problems). `pages` is {url: (status, forms)} for
    every page that answered 200; `problems` is a list of (url, what,
    linked_from) for anything that crashed, was not found, or was
    refused.
    """
    seeds = ["/"] + sorted(
        r.rule for r in app.url_map.iter_rules()
        if "GET" in r.methods and not r.arguments and not SKIP.search(r.rule))
    queue = [(u, "the address list") for u in seeds]
    seen = {page_key(u) for u in seeds}
    counts, pages, problems = {}, {}, []

    keep = app.config.get("PROPAGATE_EXCEPTIONS")
    app.config["PROPAGATE_EXCEPTIONS"] = True     # a crash keeps its traceback
    try:
        while queue and len(pages) + len(problems) < limit:
            url, source = queue.pop(0)
            if per_endpoint:
                ep = _endpoint(app, url)
                counts[ep] = counts.get(ep, 0) + 1
                if ep and counts[ep] > per_endpoint:
                    continue
            try:
                resp = client.get(url)
            except Exception:                    # noqa: BLE001 - it is the finding
                last = traceback.format_exc().strip().splitlines()
                problems.append((url, "crashed: " + " | ".join(last[-3:]), source))
                continue
            if resp.status_code in REDIRECTS:
                target = resp.headers.get("Location", "")
                parts = urlsplit(target)
                if parts.netloc and parts.netloc != "localhost":
                    problems.append((url, "redirects off the app: " + target, source))
                    continue
                local = parts.path + ("?" + parts.query if parts.query else "")
                if local and not SKIP.search(local) and not mixed(local) \
                        and page_key(local) not in seen:
                    seen.add(page_key(local))
                    queue.append((local, url))
                continue
            if resp.status_code != 200:
                problems.append((url, "answered %d" % resp.status_code, source))
                continue
            if "html" not in (resp.content_type or ""):
                continue
            links, forms = read_page(resp.get_data(as_text=True))
            pages[url] = (200, forms)
            if progress:
                progress(len(pages))
            for href in links:
                if not href.startswith("/") or href.startswith("//"):
                    continue
                href = href.split("#")[0]
                if not href or SKIP.search(href) or mixed(href) or page_key(href) in seen:
                    continue
                seen.add(page_key(href))
                queue.append((href, url))
    finally:
        app.config["PROPAGATE_EXCEPTIONS"] = keep
    return pages, problems


def save_forms(app, pages):
    """Every form on the walked pages that saves what is on screen:
    [(page, action, form)], each distinct save once."""
    out, done = [], set()
    for page, (_status, forms) in pages.items():
        for form in forms:
            if form["method"] != "post":
                continue
            # No action means "this page", query string and all.
            action = form["action"] or page
            ep = _endpoint(app, action, "POST")
            if not ep or not (ep.startswith(SAVE_PREFIXES) or ep in SAVE_ENDPOINTS):
                continue
            mark = (page_key(action), tuple(form["fields"]))
            if mark in done:
                continue
            done.add(mark)
            out.append((page, action, form))
    return out


def post_back(client, action, form):
    """Submit a form exactly as it was rendered."""
    data = MultiDict(form["fields"])
    if form["multipart"]:
        for name in form["files"]:          # an empty file part, as a browser sends
            data.add(name, (io.BytesIO(b""), ""))
        return client.post(action, data=data, content_type="multipart/form-data")
    return client.post(action, data=data)


def dump(db_path):
    """Every row of every table, for comparing before with after."""
    con = sqlite3.connect(db_path)
    try:
        out = {}
        for (table,) in con.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"):
            cols = [r[1] for r in con.execute('PRAGMA table_info("%s")' % table)]
            rows = con.execute('SELECT * FROM "%s"' % table).fetchall()
            out[table] = (cols, sorted(rows, key=repr))
        return out
    finally:
        con.close()


def differences(before, after, most=6):
    """What changed between two dumps, in words. Empty when nothing did."""
    out = []
    for table in sorted(set(before) | set(after)):
        cols, old = before.get(table, ([], []))
        _c, new = after.get(table, (cols, []))
        if old == new:
            continue
        gone = [r for r in old if r not in new]
        came = [r for r in new if r not in old]
        key = cols.index("id") if "id" in cols else None
        if key is not None and len(gone) == len(came):
            was = {r[key]: r for r in gone}
            shown = 0
            for r in came:
                o = was.get(r[key])
                if o is None:
                    continue
                cells = ["%s: %r -> %r" % (cols[i], o[i], r[i])
                         for i in range(len(cols)) if o[i] != r[i]]
                if shown < most:
                    out.append("%s #%s  %s" % (table, r[key], ", ".join(cells)))
                shown += 1
            if shown > most:
                out.append("%s  ... and %d more rows changed" % (table, shown - most))
            if shown:
                continue
        out.append("%s  %d rows removed, %d added%s" % (
            table, len(gone), len(came),
            (": " + repr(came[0])[:160]) if came else ""))
    return out


def untouched_forms(app, client, pages, db_path):
    """Post every save form back as it came. Returns [(page, action,
    what went wrong)]; an empty list means every one was a no-op."""
    failures = []
    keep = app.config.get("PROPAGATE_EXCEPTIONS")
    app.config["PROPAGATE_EXCEPTIONS"] = True
    try:
        for page, action, form in save_forms(app, pages):
            before = dump(db_path)
            try:
                resp = post_back(client, action, form)
            except Exception:                    # noqa: BLE001 - it is the finding
                last = traceback.format_exc().strip().splitlines()
                failures.append((page, action, "crashed: " + " | ".join(last[-3:])))
                continue
            if resp.status_code not in REDIRECTS + (200,):
                failures.append((page, action, "answered %d" % resp.status_code))
                continue
            changed = differences(before, dump(db_path))
            if changed:
                failures.append((page, action, "changed the database: " + "; ".join(changed)))
    finally:
        app.config["PROPAGATE_EXCEPTIONS"] = keep
    return failures
