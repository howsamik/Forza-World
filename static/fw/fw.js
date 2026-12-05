/* Forza World - the little the pages need a script for: the search box,
   the day/night switch, two keys for stepping through seasons and rounds,
   the car pictures repainted in their series' colour, a season's overview
   opened from the timeline, the timeline's two zooms, the handle of a
   season's title fight, a constructor's names opened in place, and the
   leagues dragged into order. Every page reads without it. */
(function () {
  "use strict";
  var root = document.documentElement;

  /* ---- day / night: remembered in a cookie so the server paints it ---- */
  var themeBtn = document.getElementById("theme");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = root.dataset.theme === "night" ? "day" : "night";
      root.dataset.theme = next;
      document.cookie = "fw_theme=" + next + "; path=/; max-age=31536000; samesite=lax";
    });
  }

  /* ---- search: the whole index is a few hundred lines, fetched once ---- */
  var box = document.getElementById("find");
  var list = document.getElementById("find-list");
  var index = null, loading = null, shown = [], at = -1;

  function plain(s) {
    return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  function load() {
    if (index) return Promise.resolve(index);
    if (!loading) {
      loading = fetch(box.dataset.src).then(function (r) { return r.json(); }).then(function (rows) {
        rows.forEach(function (r) { r.p = plain(r.n); });
        index = rows;
        return rows;
      });
    }
    return loading;
  }
  function match(q) {
    var words = plain(q).split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    var out = [];
    for (var i = 0; i < index.length; i++) {
      var r = index[i], score = 0, ok = true;
      for (var w = 0; w < words.length; w++) {
        var where = r.p.indexOf(words[w]);
        if (where < 0) { ok = false; break; }
        score += where === 0 ? 0 : (r.p.charAt(where - 1) === " " ? 1 : 3);
      }
      if (ok) out.push([score, r]);
    }
    out.sort(function (a, b) { return a[0] - b[0] || a[1].n.localeCompare(b[1].n); });
    return out.slice(0, 10).map(function (x) { return x[1]; });
  }
  function close() {
    list.hidden = true; box.setAttribute("aria-expanded", "false"); at = -1;
  }
  function mark() {
    Array.prototype.forEach.call(list.children, function (li, i) {
      li.setAttribute("aria-selected", i === at ? "true" : "false");
      if (i === at) li.scrollIntoView({ block: "nearest" });
    });
  }
  function draw() {
    var q = box.value.trim();
    if (!q) { close(); return; }
    shown = match(q);
    list.textContent = "";
    if (!shown.length) {
      var none = document.createElement("li");
      none.className = "none";
      none.textContent = "Nothing in the record is called that.";
      list.appendChild(none);
    }
    shown.forEach(function (r, i) {
      var li = document.createElement("li");
      li.setAttribute("role", "option");
      ["k", "n", "s"].forEach(function (key) {
        var span = document.createElement("span");
        span.className = key; span.textContent = r[key] || "";
        li.appendChild(span);
      });
      li.addEventListener("mousedown", function (e) { e.preventDefault(); location.href = r.u; });
      li.addEventListener("mousemove", function () { if (at !== i) { at = i; mark(); } });
      list.appendChild(li);
    });
    at = shown.length ? 0 : -1;
    mark();
    list.hidden = false; box.setAttribute("aria-expanded", "true");
  }
  if (box && list) {
    list.setAttribute("role", "listbox");
    box.addEventListener("focus", function () { load().then(function () { if (box.value) draw(); }); });
    box.addEventListener("input", function () { load().then(draw); });
    box.addEventListener("blur", close);
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (!shown.length) return;
        e.preventDefault();
        at = (at + (e.key === "ArrowDown" ? 1 : shown.length - 1)) % shown.length;
        mark();
      } else if (e.key === "Enter") {
        if (at >= 0 && shown[at]) { e.preventDefault(); location.href = shown[at].u; }
      } else if (e.key === "Escape") {
        if (!list.hidden) { close(); } else { box.value = ""; box.blur(); }
      }
    });
  }

  /* ---- a form that deletes or cannot be undone asks first, in the app's own sheet ---- */
  var ask = null;
  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form.matches || !form.matches("form[data-confirm]") || form.dataset.confirmed) return;
    if (typeof HTMLDialogElement === "undefined") {
      if (!window.confirm(form.dataset.confirm)) e.preventDefault();
      return;
    }
    e.preventDefault();
    if (!ask) {
      ask = document.createElement("dialog");
      ask.className = "ask";
      ask.innerHTML = '<p></p><div class="acts"><button class="btn btn-quiet" value="no" type="button">Keep it</button><button class="btn btn-danger" value="yes" type="button">Yes</button></div>';
      document.body.appendChild(ask);
      ask.addEventListener("click", function (ev) {
        var b = ev.target.closest("button");
        if (!b) return;
        var f = ask.form;
        ask.close();
        if (b.value === "yes" && f) { f.dataset.confirmed = "1"; f.requestSubmit ? f.requestSubmit(ask.submitter || undefined) : f.submit(); }
      });
    }
    ask.form = form;
    ask.submitter = e.submitter && e.submitter.name ? e.submitter : null;
    ask.querySelector("p").textContent = form.dataset.confirm;
    ask.querySelector('button[value="yes"]').textContent = form.dataset.confirmYes || "Yes, go ahead";
    ask.showModal();
  });

  /* ---- a colour: the picker and the typed value are one field ---- */
  Array.prototype.forEach.call(document.querySelectorAll("[data-colour]"), function (box) {
    var pick = box.querySelector('input[type="color"]'), text = box.querySelector('input[type="text"]');
    if (!pick || !text) return;
    pick.addEventListener("input", function () { text.value = pick.value; });
    text.addEventListener("input", function () {
      if (/^#[0-9a-fA-F]{6}$/.test(text.value.trim())) pick.value = text.value.trim();
    });
  });

  /* ---- a list's own filter box: hides the rows that do not hold the words ---- */
  // A long form that has been typed into asks before the page is left.
  Array.prototype.forEach.call(document.querySelectorAll("form[data-guard]"), function (form) {
    var dirty = false;
    form.addEventListener("input", function () { dirty = true; });
    form.addEventListener("submit", function () { dirty = false; });
    window.addEventListener("beforeunload", function (e) { if (dirty) { e.preventDefault(); e.returnValue = ""; } });
  });
  // A livery already worn fills the three colour fields of its form.
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("button[data-fill]");
    if (!b || !b.form) return;
    var set = JSON.parse(b.dataset.fill);
    Object.keys(set).forEach(function (name) {
      var field = b.form.elements[name];
      if (!field) return;
      field.value = set[name];
      field.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll("input[data-filter]"), function (input) {
    var rows = document.querySelectorAll(input.dataset.filter);
    var count = document.querySelector(input.dataset.count || "#none");
    input.addEventListener("input", function () {
      var words = plain(input.value).split(/\s+/).filter(Boolean), shown = 0;
      Array.prototype.forEach.call(rows, function (row) {
        var hay = row._plain || (row._plain = plain(row.textContent));
        var ok = words.every(function (w) { return hay.indexOf(w) >= 0; });
        row.hidden = !ok;
        if (ok) shown++;
      });
      if (count) count.textContent = shown;
    });
  });

  /* ---- car pictures: repainted in their series' colour (PLAN.md section 7) ----
     A picture is made once, in one strong colour. Here its paint, and the
     light the paint throws on the backdrop and the floor, take the colour of
     the series: the hue turns to the series' hue, and the lightness and
     strength move to the series' own, each pixel as far as it is coloured.
     White, grey and black stay as they are. The work is done in OKLab, where
     lightness is what the eye sees, so a blue car turned red is the red of
     the series' badge. The paint is found, not told: the commonest hue among
     the strongly coloured pixels. */
  var toLin = [];
  for (var i = 0; i < 256; i++) {
    var c = i / 255;
    toLin[i] = c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  }
  function toByte(c) {
    c = c <= 0 ? 0 : c >= 1 ? 1 : c;
    return Math.round(255 * (c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055));
  }
  function lab(r, g, b, out) {           // r, g, b: linear light
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    out[0] = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s;
    out[1] = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s;
    out[2] = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
  }
  function hueOf(r, g, b) {              // r, g, b: 0-255; -1 when not strongly coloured
    var mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    if (mx < 51 || d < 0.4 * mx) return -1;
    var h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    h *= 60;
    return h < 0 ? h + 360 : h;
  }
  function repaint(img, target) {
    var w = img.naturalWidth, h = img.naturalHeight;
    var cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    var cx = cv.getContext("2d");
    cx.drawImage(img, 0, 0);
    var data = cx.getImageData(0, 0, w, h), d = data.data, n = d.length, k, hue;
    // 1. the paint's hue: the commonest among the strongly coloured pixels
    var hist = new Float64Array(360), seen = 0;
    for (k = 0; k < n; k += 4) {
      hue = hueOf(d[k], d[k + 1], d[k + 2]);
      if (hue >= 0) { hist[Math.floor(hue) % 360]++; seen++; }
    }
    if (!seen) return null;
    var best = -1, ph = 0;
    for (var a = 0; a < 360; a++) {
      var sum = 0;
      for (var j = -5; j <= 5; j++) sum += hist[(a + j + 360) % 360];
      if (sum > best) { best = sum; ph = a; }
    }
    // 2. the paint itself: its mean lightness, strength and direction in OKLab
    var px = [0, 0, 0], sL = 0, sA = 0, sB = 0, sC = 0, m = 0;
    for (k = 0; k < n; k += 4) {
      var hi = Math.max(d[k], d[k + 1], d[k + 2]), lo = Math.min(d[k], d[k + 1], d[k + 2]);
      if (hi < 89 || hi - lo < 0.5 * hi) continue;        // lit, and plainly coloured
      hue = hueOf(d[k], d[k + 1], d[k + 2]);
      if (Math.abs(((hue - ph + 540) % 360) - 180) > 15) continue;
      lab(toLin[d[k]], toLin[d[k + 1]], toLin[d[k + 2]], px);
      sL += px[0]; sA += px[1]; sB += px[2]; sC += Math.sqrt(px[1] * px[1] + px[2] * px[2]); m++;
    }
    if (!m) return null;
    var PL = sL / m, PC = sC / m, Pang = Math.atan2(sB, sA);
    // 3. the series' colour, in the same terms
    var t = [1, 3, 5].map(function (i) { return toLin[parseInt(target.substr(i, 2), 16)]; });
    var T = [0, 0, 0];
    lab(t[0], t[1], t[2], T);
    var TL = T[0], TC = Math.sqrt(T[1] * T[1] + T[2] * T[2]), ang = Math.atan2(T[2], T[1]) - Pang;
    var ca = Math.cos(ang), sa = Math.sin(ang);
    // 4. every pixel: turn its hue; move it toward the series' lightness and
    //    strength as far as it is coloured (white, grey and black: not at all)
    for (k = 0; k < n; k += 4) {
      lab(toLin[d[k]], toLin[d[k + 1]], toLin[d[k + 2]], px);
      var ch = Math.sqrt(px[1] * px[1] + px[2] * px[2]), wt = ch >= PC ? 1 : ch / PC;
      var grow = 1 + wt * (TC / PC - 1), L = px[0] + wt * (TL - PL);
      var A = (px[1] * ca - px[2] * sa) * grow, B = (px[1] * sa + px[2] * ca) * grow;
      var l = L + 0.3963377774 * A + 0.2158037573 * B;
      var mm = L - 0.1055613458 * A - 0.0638541728 * B;
      var s2 = L - 0.0894841775 * A - 1.2914855480 * B;
      l = l * l * l; mm = mm * mm * mm; s2 = s2 * s2 * s2;
      d[k] = toByte(4.0767416621 * l - 3.3077115913 * mm + 0.2309699292 * s2);
      d[k + 1] = toByte(-1.2684380046 * l + 2.6097574011 * mm - 0.3413193965 * s2);
      d[k + 2] = toByte(-0.0041960863 * l - 0.7034186147 * mm + 1.7076147010 * s2);
    }
    cx.putImageData(data, 0, 0);
    return cv;
  }
  var painted = {};                        // one repaint per picture and colour
  function paintCar(img) {
    var show = function () { img.classList.add("painted"); };
    var target = img.dataset.paint, key = img.src + "|" + target;
    if (!/^#[0-9a-f]{6}$/i.test(target || "")) { show(); return; }
    if (!painted[key]) {
      painted[key] = new Promise(function (done) {
        var cv = null;
        try { cv = repaint(img, target); } catch (e) { cv = null; }   // e.g. a picture from elsewhere
        if (!cv) { done(null); return; }
        if (cv.toBlob) cv.toBlob(function (b) { done(b ? URL.createObjectURL(b) : null); }, "image/webp", 0.92);
        else done(cv.toDataURL());
      });
    }
    painted[key].then(function (url) {
      if (!url) { show(); return; }
      img.addEventListener("load", show, { once: true });
      img.addEventListener("error", show, { once: true });
      img.src = url;
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll("img.car[data-paint]"), function (img) {
    if (img.complete) { if (img.naturalWidth) paintCar(img); else img.classList.add("painted"); return; }
    img.addEventListener("load", function () { paintCar(img); }, { once: true });
    img.addEventListener("error", function () { img.classList.add("painted"); }, { once: true });
  });

  /* ---- a championship's timeline: a season's block opens its overview ----
     Without the script the block is a link to the season. */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("a[data-ov]");
    if (!b || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var panel = document.getElementById(b.dataset.ov);
    if (!panel) return;
    e.preventDefault();
    var opening = panel.hidden;
    Array.prototype.forEach.call(document.querySelectorAll('a[data-ov][aria-expanded="true"]'), function (x) {
      x.setAttribute("aria-expanded", "false");
    });
    Array.prototype.forEach.call(document.querySelectorAll(".ov:not([hidden])"), function (p) { p.hidden = true; });
    if (opening) {
      panel.hidden = false;
      b.setAttribute("aria-expanded", "true");
      if (panel.scrollIntoView) panel.scrollIntoView({ block: "nearest" });
    }
  });

  /* ---- the Timeline's two zooms (PLAN.md 4.8): switched at once, the
     address kept in step so a reload opens the same one. Without the
     script each zoom is a link. Seasons opens on the current year. ---- */
  Array.prototype.forEach.call(document.querySelectorAll("[data-tl]"), function (tl) {
    var scroller = tl.querySelector(".tlw-scroll");
    function toNow() {
      var now = tl.querySelector(".tlw-now");
      if (!scroller || !now || !tl.classList.contains("z-seasons")) return;
      scroller.scrollLeft = now.offsetLeft + now.offsetWidth - scroller.clientWidth + 24;
    }
    Array.prototype.forEach.call(tl.querySelectorAll("a[data-zoom]"), function (a) {
      a.addEventListener("click", function (e) {
        if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        var zoom = a.dataset.zoom;
        tl.classList.remove("z-overview", "z-seasons");
        tl.classList.add("z-" + zoom);
        Array.prototype.forEach.call(tl.querySelectorAll("a[data-zoom]"), function (x) {
          var on = x === a;
          x.classList.toggle("on", on);
          if (on) x.setAttribute("aria-current", "page"); else x.removeAttribute("aria-current");
        });
        if (window.history && history.replaceState) history.replaceState(null, "", a.href);
        toNow();
      });
    });
    toNow();
  });

  /* ---- a season's title fight: the handle picks a round, and the tables
     beside the chart become the ones of that round (PLAN.md 4.4, item 3).
     Without the script the final table shows and the handle is hidden. ---- */
  Array.prototype.forEach.call(document.querySelectorAll("[data-fight]"), function (fight) {
    var input = fight.querySelector(".fight-handle");
    if (!input) return;
    var xs = JSON.parse(fight.dataset.xs || "[]"), caps = JSON.parse(fight.dataset.caps || "[]");
    var line = fight.querySelector(".fight-line");
    var dots = Array.prototype.map.call(fight.querySelectorAll(".fight-dot"), function (d) {
      return { el: d, ys: JSON.parse(d.dataset.ys || "[]") };
    });
    var bodies = fight.querySelectorAll("tbody[data-step]");
    var cap = document.querySelector("[data-fight-cap]");
    var shown = -1;
    function show(k) {
      if (k === shown || k < 0 || k >= xs.length) return;
      shown = k;
      if (line) line.style.left = xs[k] + "%";
      dots.forEach(function (d) { d.el.style.left = xs[k] + "%"; d.el.style.top = d.ys[k] + "%"; });
      Array.prototype.forEach.call(bodies, function (b) { b.hidden = +b.dataset.step !== k; });
      var c = caps[k] || ["", ""];
      if (cap) {
        cap.textContent = c[0];
        if (c[1]) {
          var dim = document.createElement("span");
          dim.className = "dim"; dim.textContent = ", " + c[1];
          cap.appendChild(dim);
        }
      }
      input.setAttribute("aria-valuetext", c[0] + (c[1] ? ", " + c[1] : ""));
    }
    input.addEventListener("input", function () { show(+input.value); });
    show(+input.value);
  });

  /* ---- a constructor's other names: grouped beneath it, opened in place ---- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button[data-names]");
    if (!b) return;
    var open = b.getAttribute("aria-expanded") !== "true";
    b.setAttribute("aria-expanded", open ? "true" : "false");
    Array.prototype.forEach.call(document.querySelectorAll('tr[data-of="' + b.dataset.names + '"]'), function (tr) {
      tr.classList.toggle("open", open);
    });
  });

  /* ---- the five leagues: drag a championship to another league, or
     within one to order the cards (1.6's, restored for 3.0). Every column
     is sent, so the league and the order are written together. ---- */
  var ladder = document.getElementById("ladder");
  if (ladder) {
    var said = document.getElementById("ladder-said"), held = null;
    var say = function (text) { if (said) said.textContent = text; };
    var columns = function () {
      var out = {};
      Array.prototype.forEach.call(ladder.querySelectorAll(".rung"), function (rung) {
        out[rung.dataset.tier] = Array.prototype.map.call(rung.querySelectorAll(".lp"), function (p) { return p.dataset.id; });
      });
      return out;
    };
    var save = function () {
      var body = columns();
      fetch(ladder.dataset.endpoint, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ columns: body })
      }).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function () {
          // The card of a championship that moved says its new league.
          Array.prototype.forEach.call(ladder.querySelectorAll(".rung"), function (rung) {
            var name = rung.querySelector("h3").textContent;
            body[rung.dataset.tier].forEach(function (id) {
              var lg = document.querySelector('.cc[data-id="' + id + '"] [data-league]');
              if (lg) lg.textContent = name;
            });
          });
          say("Saved. The leagues and their order are as you see them.");
        })
        .catch(function () {
          say("The change could not be saved. The page will reload to show the leagues as they are stored.");
          setTimeout(function () { location.reload(); }, 1800);
        });
    };
    Array.prototype.forEach.call(ladder.querySelectorAll(".lp"), function (p) {
      p.addEventListener("click", function (e) {      // a drag must not also open the page
        if (p.classList.contains("moved")) { e.preventDefault(); p.classList.remove("moved"); }
      });
      p.addEventListener("dragstart", function (e) {
        held = p; p.classList.add("dragging");
        e.dataTransfer.effectAllowed = "move";
        try { e.dataTransfer.setData("text/plain", p.dataset.id); } catch (err) { /* old browsers */ }
      });
      p.addEventListener("dragend", function () {
        if (held) { held.classList.remove("dragging"); held.classList.add("moved"); }
        Array.prototype.forEach.call(ladder.querySelectorAll(".rung"), function (r) { r.classList.remove("over"); });
        held = null;
      });
    });
    Array.prototype.forEach.call(ladder.querySelectorAll(".rung"), function (rung) {
      var list = rung.querySelector(".rung-body"), empty = rung.querySelector(".rung-empty");
      rung.addEventListener("dragenter", function (e) { if (held) { e.preventDefault(); rung.classList.add("over"); } });
      rung.addEventListener("dragleave", function (e) { if (!rung.contains(e.relatedTarget)) rung.classList.remove("over"); });
      rung.addEventListener("dragover", function (e) {
        if (!held) return;
        e.preventDefault(); e.dataTransfer.dropEffect = "move";
        var after = null, pills = list.querySelectorAll(".lp");
        for (var i = 0; i < pills.length; i++) {
          if (pills[i] === held) continue;
          var r = pills[i].getBoundingClientRect();
          if (e.clientY < r.top + r.height / 2) { after = pills[i]; break; }
        }
        list.insertBefore(held, after || empty);
      });
      rung.addEventListener("drop", function (e) { e.preventDefault(); rung.classList.remove("over"); save(); });
    });
  }

  /* ---- the Newsroom: "Most mentioned" follows the year on screen ---- */
  // PLAN.md 4.10, item 4: the names that appear most in the year shown. The
  // page carries a list for every year of the feed, the newest showing;
  // as the feed scrolls, the list of the topmost year in view takes over.
  var mms = document.querySelectorAll(".nr-names .mm[data-year]");
  var feedYears = document.querySelectorAll(".nr-feed .nr-year[data-year]");
  if (mms.length > 1 && "IntersectionObserver" in window) {
    var inView = {};
    var showYear = function (y) {
      Array.prototype.forEach.call(mms, function (l) { l.hidden = l.dataset.year !== y; });
    };
    var watch = new IntersectionObserver(function (seen) {
      seen.forEach(function (e) { inView[e.target.dataset.year] = e.isIntersecting; });
      for (var i = 0; i < feedYears.length; i++) {
        if (inView[feedYears[i].dataset.year]) { showYear(feedYears[i].dataset.year); return; }
      }
    }, { rootMargin: "-90px 0px -55% 0px" });
    Array.prototype.forEach.call(feedYears, function (s) { watch.observe(s); });
  }

  /* ---- keys: "/" finds, the arrows step to the season or round beside ---- */
  document.addEventListener("keydown", function (e) {
    var t = e.target, typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.tagName === "SELECT" || t.isContentEditable);
    if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "/" && box) { e.preventDefault(); box.focus(); box.select(); return; }
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      var link = document.querySelector(e.key === "ArrowLeft" ? 'a[rel="prev"]' : 'a[rel="next"]');
      if (link) { e.preventDefault(); location.href = link.href; }
    }
  });
})();
