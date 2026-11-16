"""Read a rendered form the way a browser would submit it untouched."""
from html.parser import HTMLParser


class _P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms, self.cur, self.sel, self.opt_seen = [], None, None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.cur = {"action": a.get("action", ""), "method": (a.get("method") or "get").lower(), "fields": []}
            self.forms.append(self.cur)
        elif self.cur is not None and tag == "input":
            t = (a.get("type") or "text").lower()
            if not a.get("name") or "disabled" in a or t in ("submit", "button", "file", "image", "reset"):
                return
            if t in ("checkbox", "radio"):
                if "checked" in a:
                    self.cur["fields"].append((a["name"], a.get("value", "on")))
            else:
                self.cur["fields"].append((a["name"], a.get("value", "")))
        elif self.cur is not None and tag == "textarea" and a.get("name"):
            self.sel = ("textarea", a["name"], [])
        elif self.cur is not None and tag == "select" and a.get("name"):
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
            self.cur and self.cur["fields"].append((self.sel[1], "".join(self.sel[2])))
            self.sel = None
        elif tag == "select" and self.sel and self.sel[0] == "select":
            opts = self.sel[2]
            chosen = [v for v, s in opts if s] or ([opts[0][0]] if opts else [])
            if self.cur is not None and chosen:
                self.cur["fields"].append((self.sel[1], chosen[0] if chosen[0] is not None else ""))
            self.sel = None


def forms(html):
    p = _P()
    p.feed(html)
    return p.forms


def form_for(html, action_contains):
    for f in forms(html):
        if action_contains in f["action"]:
            return f
    return None
