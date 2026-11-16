"""Helpers for checking a claim against a throwaway copy of IFMA.

    from vlib import fresh
    app, client, db = fresh()      # a new copy of ifma.db, never the original

The copy lives in a temp folder; database.DATABASE_PATH, app.DATABASE_PATH and
app.UPLOAD_DIR are all pointed at it, the way the project's own tests do.
"""
import os
import shutil
import sqlite3
import sys
import tempfile

SRC = os.environ.get("IFMA_SRC", "/home/claude/ifma/src")
sys.path.insert(0, SRC)
_devnull = open(os.devnull, "w")
_out = sys.stdout
sys.stdout = _devnull            # init_db() prints a banner on import paths
import database                  # noqa: E402
import app as ifma               # noqa: E402
sys.stdout = _out


def fresh():
    tmp = tempfile.mkdtemp(prefix="ifma-verify-")
    path = os.path.join(tmp, "scratch.db")
    shutil.copy(os.path.join(SRC, "ifma.db"), path)
    assert os.path.basename(path) != "ifma.db"
    database.DATABASE_PATH = path
    ifma.DATABASE_PATH = path
    up = os.path.join(tmp, "uploads")
    os.makedirs(up, exist_ok=True)
    ifma.UPLOAD_DIR = up
    ifma.app.config["TESTING"] = False
    ifma.app.config["PROPAGATE_EXCEPTIONS"] = False
    client = ifma.app.test_client()

    def db():
        c = sqlite3.connect(path)
        c.row_factory = sqlite3.Row
        return c
    return ifma, client, db


def q(conn, sql, *a):
    return [dict(r) for r in conn.execute(sql, a)]
