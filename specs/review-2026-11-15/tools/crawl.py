"""Follow every internal link of the running copy (GET only) and record
status, size and time per page. Results: <out>/crawl.json

Usage: python3 crawl.py http://127.0.0.1:8080 <out-dir>
"""
import collections
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

base = sys.argv[1].rstrip("/")
out = sys.argv[2]
DROP = {"back", "row", "shine"}
SKIP_PREFIX = ("/uploads/", "/fonts/", "/static/")
NOPARSE = ("/export/database", "/export/csv")
MAX_VARIANTS = 4          # query-string variants kept per path

seen, order = {}, collections.deque(["/"])
variants = collections.Counter()
results = []
href = re.compile(r'(?:href|action)="([^"#]+)(?:#[^"]*)?"')
form_get = re.compile(r'<form[^>]*method="post"', re.I)


def canon(u):
    p = urllib.parse.urlsplit(u)
    if p.netloc and p.netloc != urllib.parse.urlsplit(base).netloc:
        return None
    if p.scheme and p.scheme not in ("http", "https"):
        return None
    path = p.path or "/"
    if not path.startswith("/") or path.startswith(SKIP_PREFIX):
        return None
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
         if k not in DROP]
    q.sort()
    return path + ("?" + urllib.parse.urlencode(q) if q else "")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


opener = urllib.request.build_opener(NoRedirect)
while order:
    u = order.popleft()
    if u in seen:
        continue
    seen[u] = True
    t = time.perf_counter()
    try:
        r = opener.open(base + u, timeout=60)
        status, body, loc = r.status, r.read(), None
    except urllib.error.HTTPError as e:
        status, body, loc = e.code, e.read(), e.headers.get("Location")
    except Exception as e:                       # noqa: BLE001
        status, body, loc = -1, str(e).encode(), None
    ms = round((time.perf_counter() - t) * 1000, 1)
    results.append({"u": u, "s": status, "b": len(body), "ms": ms, "loc": loc})
    if loc:
        c = canon(urllib.parse.urljoin(base + u, loc))
        if c and c not in seen:
            order.append(c)
    if status != 200 or u.startswith(NOPARSE):
        continue
    html = body.decode("utf-8", "replace")
    # links only: a POST form's action must never be fetched
    for m in re.finditer(r'<a\b[^>]*\bhref="([^"#]*)(?:#[^"]*)?"', html):
        c = canon(urllib.parse.urljoin(base + u, m.group(1).replace("&amp;", "&")))
        if not c or c in seen:
            continue
        path = c.split("?")[0]
        if "?" in c:
            if variants[path] >= MAX_VARIANTS:
                continue
            variants[path] += 1
        order.append(c)

json.dump(results, open(out + "/crawl.json", "w"), indent=0)
by = collections.Counter(r["s"] for r in results)
print("pages:", len(results), dict(by))
for r in results:
    if r["s"] not in (200, 301, 302, 303, 308):
        print("  ", r["s"], r["u"], r["loc"] or "")
