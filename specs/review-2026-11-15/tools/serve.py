"""Start a COPY of IFMA for the review, the way `python app.py` does, with
per-request timing, SQL-statement counts and tracebacks written to a log.

Usage: python3 serve.py <path-to-copy-of-IFMA-folder> [port]
Never point it at the real project folder: it snapshots and migrates the
database it finds, exactly as a normal launch would.
"""
import json
import os
import sys
import time
import traceback

root = os.path.abspath(sys.argv[1])
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
log_path = os.path.join(os.path.dirname(root), "logs", "requests.jsonl")
os.makedirs(os.path.dirname(log_path), exist_ok=True)

sys.path.insert(0, root)
os.chdir(root)
import sqlite3 as _real_sqlite3          # noqa: E402
import app as ifma                        # noqa: E402
from flask import g, request, got_request_exception   # noqa: E402


class _Sqlite3Shim:
    """sqlite3, except every connection counts the statements it runs."""

    def __getattr__(self, name):
        return getattr(_real_sqlite3, name)

    def connect(self, *a, **kw):
        conn = _real_sqlite3.connect(*a, **kw)

        def _count(_stmt):
            try:
                g._q = getattr(g, "_q", 0) + 1
            except RuntimeError:
                pass
        conn.set_trace_callback(_count)
        return conn


ifma.sqlite3 = _Sqlite3Shim()


@ifma.app.before_request
def _t0():
    g._t0 = time.perf_counter()
    g._q = 0


@ifma.app.after_request
def _log(resp):
    try:
        rec = {
            "m": request.method, "p": request.full_path.rstrip("?"),
            "s": resp.status_code,
            "ms": round((time.perf_counter() - g._t0) * 1000, 1),
            "q": getattr(g, "_q", 0),
            "b": resp.calculate_content_length() or 0,
            "ep": request.endpoint,
        }
        with open(log_path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
    except Exception:
        pass
    return resp


def _exc(sender, exception, **extra):
    with open(log_path, "a") as fh:
        fh.write(json.dumps({
            "m": request.method, "p": request.full_path.rstrip("?"),
            "s": 500, "ep": request.endpoint,
            "exc": "".join(traceback.format_exception(
                type(exception), exception, exception.__traceback__))[-3000:],
        }) + "\n")


got_request_exception.connect(_exc, ifma.app)

if __name__ == "__main__":
    if not ifma.refuse_empty_database():
        sys.exit(1)
    ifma.snapshot_database()
    ifma.init_db()
    ifma.app.run(debug=False, port=port, use_reloader=False, threaded=True)
