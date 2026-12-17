"""Reading pages kept once drawn (3.1, docs/build.md).

A reading page takes a tenth to half a second to draw, most of it working
out standings, careers and records from the results. The answer only
changes when the record does, and the record only changes through a form or
a save sent to the app (a request that is not GET). So a drawn page is kept,
and the next request for it is answered from memory; any request that could
change the record forgets every kept page at once.

What is never kept: Race control (forms show the record as it is stored,
and they are quick), a page that showed or set a message (a flash), a
response that sets a cookie, a page asked for with the series switch in its
address (the switch is stored as it is served), anything that is not a
whole page of HTML, and anything that did not answer 200.

Only on when the app is started as itself (app.py's launch sets
app.config["FW_KEEP_PAGES"]); the tests, which write the record straight
into the database, run without it unless a test switches it on.

The key is the address with its query, and the two cookies that change
what a page shows: Day or Night, and the series switch.

warm() draws the pages Home links to in the background after a start, so
the first clicks are answered from memory too. It steps aside while a
window is waiting for a page.
"""
import re
import threading
import time
from collections import OrderedDict

from flask import g, request, session
from flask.globals import request_ctx

LIMIT_BYTES = 64 * 1024 * 1024
NEVER = ("/race-control", "/static/", "/_alive", "/search.json")
KEYED_COOKIES = ("fw_theme", "fw_series")
WARM_HEADER = "X-FW-Warm"
SAFE = ("GET", "HEAD", "OPTIONS")


class PageCache:
    """Kept pages, newest last, forgotten oldest first past `limit` bytes."""

    def __init__(self, limit=LIMIT_BYTES):
        self.limit = limit
        self.pages = OrderedDict()
        self.size = 0
        self.lock = threading.Lock()
        self.hits = 0

    def get(self, key):
        with self.lock:
            body = self.pages.get(key)
            if body is not None:
                self.pages.move_to_end(key)
                self.hits += 1
            return body

    def put(self, key, body):
        if len(body) > self.limit:
            return
        with self.lock:
            old = self.pages.pop(key, None)
            if old is not None:
                self.size -= len(old)
            self.pages[key] = body
            self.size += len(body)
            while self.size > self.limit:
                _k, dropped = self.pages.popitem(last=False)
                self.size -= len(dropped)

    def clear(self):
        with self.lock:
            self.pages.clear()
            self.size = 0

    def __len__(self):
        return len(self.pages)


cache = PageCache()
_busy = [0]            # window requests being answered right now
_busy_lock = threading.Lock()


def key_of(req):
    return (req.full_path,) + tuple(req.cookies.get(c, "") for c in KEYED_COOKIES)


def may_keep(req, sess):
    """True when the answer to `req` may come from, and go into, the cache."""
    if req.method != "GET":
        return False
    if req.path.startswith(NEVER):
        return False
    if "series" in req.args:
        return False
    return not sess.get("_flashes")


def install(app):
    """Hook the cache into `app`. Returns the cache."""

    app.config.setdefault("FW_KEEP_PAGES", False)

    @app.before_request
    def _from_cache():
        if not app.config["FW_KEEP_PAGES"]:
            return None
        if not request.headers.get(WARM_HEADER):
            with _busy_lock:
                _busy[0] += 1
            g._fw_counted = True
        if not may_keep(request, session):
            return None
        key = key_of(request)
        body = cache.get(key)
        if body is None:
            g._fw_cache_key = key
            return None
        resp = app.response_class(body, mimetype="text/html")
        resp.headers["X-FW-Cache"] = "hit"
        return resp

    @app.after_request
    def _keep(resp):
        if not app.config["FW_KEEP_PAGES"]:
            return resp
        if request.method not in SAFE and request.path != "/_alive":
            cache.clear()
            return resp
        key = g.pop("_fw_cache_key", None)
        if (key is not None and resp.status_code == 200 and resp.mimetype == "text/html"
                and not resp.direct_passthrough and "Set-Cookie" not in resp.headers
                and not request_ctx.flashes and not session.get("_flashes")
                and not session.modified):
            cache.put(key, resp.get_data())
        return resp

    @app.teardown_request
    def _done(_exc):
        if g.pop("_fw_counted", False):
            with _busy_lock:
                _busy[0] -= 1

    return cache


LINK = re.compile(r'href="(/[^"]*)"')


def links_of(html, limit):
    """The app's own reading-page addresses in `html`, in order, without repeats."""
    out = []
    for path in LINK.findall(html):
        path = path.replace("&amp;", "&").split("#")[0]
        # A page asked for with the series switch is never kept (may_keep).
        if not path or path.startswith(NEVER) or "series=" in path or path in out:
            continue
        out.append(path)
        if len(out) >= limit:
            break
    return out


def warm(app, start="/", limit=40, pause=0.02, wait=0.15):
    """Draw `start` and the pages it links to, into the cache. Steps aside
    while a window request is being answered. Runs in a thread of its own."""
    def run():
        client = app.test_client()
        headers = {WARM_HEADER: "1"}
        try:
            first = client.get(start, headers=headers)
            paths = links_of(first.get_data(as_text=True), limit)
        except Exception:                                 # noqa: BLE001 - warming is a nicety
            return
        for path in paths:
            while _busy[0] > 0:
                time.sleep(wait)
            try:
                client.get(path, headers=headers)
            except Exception:                             # noqa: BLE001
                pass
            time.sleep(pause)

    t = threading.Thread(target=run, name="warm-pages", daemon=True)
    t.start()
    return t
