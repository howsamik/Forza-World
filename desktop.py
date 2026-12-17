"""Forza World as a window of its own (3.1, docs/build.md).

The packaged app opens in a window of its own rather than a browser tab:
Microsoft Edge, which every Windows 10 and 11 computer has, started in its
app mode, with a profile of its own, so the window has no address bar, no
tabs and no other site's cookies. Where Edge is missing the default browser
opens the app instead. No new dependency: the window is started, not
embedded.

The app stops by itself once its windows are closed. Every page tells the
app it is still open (fw.js asks /_alive every 20 seconds), and says
goodbye when it is closed. The watchdog stops the app a minute after a
goodbye that no page followed, or three minutes after the last word from
any page: a minimised window is still heard at least once a minute.

The packaged exe has no console, so what it would print goes to ifma.log
beside it, and what a person must read comes in a message box.
"""
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser

EDGE_PLACES = ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA")
IDLE_LIMIT = 180.0
AFTER_BYE = 60.0
LOG_NAME = "ifma.log"
LOG_LIMIT = 1024 * 1024


def frozen():
    return bool(getattr(sys, "frozen", False))


def edge_path(env=None, isfile=os.path.isfile):
    """Where msedge.exe is, or None."""
    env = os.environ if env is None else env
    for var in EDGE_PLACES:
        base = env.get(var)
        if not base:
            continue
        path = os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")
        if isfile(path):
            return path
    return None


def profile_dir(env=None):
    """The window's own Edge profile: %LOCALAPPDATA%\\ForzaWorld\\Window."""
    env = os.environ if env is None else env
    base = env.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "ForzaWorld", "Window")


def window_command(edge, url, profile):
    return [edge, "--app=" + url, "--user-data-dir=" + profile,
            "--no-first-run", "--no-default-browser-check",
            "--window-size=1440,960"]


def open_window(url, env=None):
    """Open the app at `url`. Returns "edge" or "browser"."""
    edge = edge_path(env) if os.name == "nt" else None
    if edge:
        try:
            subprocess.Popen(window_command(edge, url, profile_dir(env)),
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, close_fds=True)
            return "edge"
        except OSError:
            pass
    webbrowser.open_new(url)
    return "browser"


def answering(port, host="127.0.0.1"):
    try:
        socket.create_connection((host, port), timeout=0.5).close()
        return True
    except OSError:
        return False


def open_when_ready(url, port, wait=30.0, step=0.05, opener=open_window):
    """Open the window as soon as the server answers, in a thread."""
    def run():
        end = time.monotonic() + wait
        while time.monotonic() < end:
            if answering(port):
                opener(url)
                return
            time.sleep(step)
        opener(url)
    t = threading.Thread(target=run, name="open-window", daemon=True)
    t.start()
    return t


class Watchdog:
    """Stops the app when no window has been heard from for long enough."""

    def __init__(self, stop, clock=time.monotonic, idle=IDLE_LIMIT, after_bye=AFTER_BYE):
        self.stop, self.clock = stop, clock
        self.idle, self.after_bye = idle, after_bye
        self.heard = False
        self.last = clock()
        self.bye_at = None
        self.lock = threading.Lock()

    def touch(self):
        with self.lock:
            self.heard = True
            self.last = self.clock()
            self.bye_at = None

    def bye(self):
        with self.lock:
            self.heard = True
            self.bye_at = self.clock()

    def due(self):
        with self.lock:
            if not self.heard:
                return False
            now = self.clock()
            if self.bye_at is not None and now - self.bye_at >= self.after_bye:
                return True
            return now - self.last >= self.idle

    def watch(self, every=5.0):
        def run():
            while True:
                time.sleep(every)
                if self.due():
                    self.stop()
                    return
        t = threading.Thread(target=run, name="watchdog", daemon=True)
        t.start()
        return t


watchdog = None


def install(app):
    """/_alive: the pages' word that a window is open. Answers 204."""

    @app.route("/_alive", methods=["GET", "POST"])
    def desktop_alive():
        from flask import request
        if watchdog is not None:
            if request.args.get("bye"):
                watchdog.bye()
            else:
                watchdog.touch()
        return ("", 204)

    @app.before_request
    def _heard():
        from flask import request
        if watchdog is not None and request.path != "/_alive" \
                and not request.headers.get("X-FW-Warm"):
            watchdog.touch()


def start_watchdog(stop=None):
    global watchdog
    watchdog = Watchdog(stop or (lambda: os._exit(0)))
    watchdog.watch()
    return watchdog


def quiet_output(folder):
    """A windowed exe has no console: send what it prints to ifma.log."""
    if sys.stdout is not None and sys.stderr is not None:
        return None
    path = os.path.join(folder, LOG_NAME)
    try:
        if os.path.exists(path) and os.path.getsize(path) > LOG_LIMIT:
            os.replace(path, path + ".old")
        log = open(path, "a", encoding="utf-8", buffering=1)
    except OSError:
        log = open(os.devnull, "w")
    sys.stdout = sys.stdout or log
    sys.stderr = sys.stderr or log
    return path


def tell(text, title="Forza World"):
    """Say something a person must read: a message box when there is no
    console to read it in, else the console."""
    print(text)
    if os.name == "nt" and frozen():
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, text, title, 0x40)
        except Exception:                                  # noqa: BLE001
            pass
