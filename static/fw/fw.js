/* Forza World 2.0 - the little the pages need a script for:
   the search box, the day/night switch, and two keys for stepping
   through seasons and rounds. Every page reads without it. */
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
