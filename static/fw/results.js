/* Forza World 2.0: entering the results of one round.
   The typed order fills the grid; the grid is what the form posts. */
(function () {
  "use strict";
  var form = document.getElementById("results");
  var body = document.getElementById("rr-body");
  if (!form || !body) return;
  var rows = Array.prototype.slice.call(body.querySelectorAll("tr"));
  function q(row, sel) { return row.querySelector(sel); }
  function byId(id) { return document.getElementById(id); }
  function changed() { form.dispatchEvent(new Event("input", { bubbles: true })); }

  // "14 24 97" or "macak, higgins": spaces part numbers, commas part names.
  function tokens(text) {
    text = (text || "").trim();
    if (!text) return [];
    var parts = /[a-z]/i.test(text) ? text.split(/[,;]+/) : text.split(/[\s,;]+/);
    return parts.map(function (t) { return t.trim(); }).filter(Boolean);
  }
  function find(tok, problems) {
    var hits;
    if (/^\d+$/.test(tok)) {
      hits = rows.filter(function (r) { return r.dataset.number === String(parseInt(tok, 10)); });
    } else {
      var t = tok.toLowerCase();
      hits = rows.filter(function (r) {
        var n = r.dataset.name;
        return n.indexOf(t) === 0 || n.split(/\s+/).some(function (w) { return w.indexOf(t) === 0; });
      });
    }
    if (hits.length === 1) return hits[0];
    problems.push(hits.length ? '"' + tok + '" fits more than one driver' : 'nobody on the grid is "' + tok + '"');
    return null;
  }
  function say(text, bad) {
    var el = byId("qe-msg");
    if (!el) return;
    el.textContent = text;
    el.classList.toggle("bad", !!bad);
  }
  function fill() {
    var problems = [];
    function list(id) {
      var el = byId(id);
      return tokens(el ? el.value : "").map(function (t) { return find(t, problems); });
    }
    var order = list("qe-order"), dnf = list("qe-dnf"), fl = list("qe-fl");
    var gridline = list("qe-grid"), pole = list("qe-pole");
    var seen = [];
    order.concat(dnf).forEach(function (r) {
      if (r && seen.indexOf(r) >= 0) problems.push(r.dataset.name + " is listed twice");
      if (r) seen.push(r);
    });
    if (problems.length) { say("Nothing was filled: " + problems.join("; ") + ".", true); return; }
    if (order.length || dnf.length) {
      rows.forEach(function (r) { q(r, ".rr-pos").value = ""; q(r, ".rr-status").value = "-"; });
      order.forEach(function (r, i) { q(r, ".rr-pos").value = i + 1; q(r, ".rr-status").value = "classified"; });
      dnf.forEach(function (r) { q(r, ".rr-status").value = "DNF"; });
    }
    if (fl.length) q(fl[0], ".rr-fl").checked = true;
    if (gridline.length) {
      rows.forEach(function (r) { var s = q(r, ".rr-start"); if (s) s.value = ""; });
      gridline.forEach(function (r, i) { var s = q(r, ".rr-start"); if (s) s.value = i + 1; });
    }
    if (pole.length) { var p = q(pole[0], ".rr-pole"); if (p) p.checked = true; }
    var left = rows.length - seen.length;
    say("Filled: " + order.length + " finished, " + dnf.length + " did not" +
        (left && seen.length ? "; " + left + " left as not entered" : "") + ". Check the grid, then save.", false);
    changed();
    order.length && setOrder("finish");
  }
  var fillBtn = byId("qe-fill");
  if (fillBtn) fillBtn.addEventListener("click", fill);
  ["qe-order", "qe-dnf", "qe-fl", "qe-grid", "qe-pole"].forEach(function (id) {
    var el = byId(id);
    if (el) el.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); fill(); }
    });
  });

  // A chosen penalty brings its points and opens its note.
  body.addEventListener("change", function (e) {
    var pick = e.target.closest && e.target.closest(".pen-pick");
    if (!pick) return;
    var row = pick.closest("tr"), opt = pick.options[pick.selectedIndex];
    var pts = q(row, ".rr-penpts"), note = q(row, ".pen-note");
    pts.value = pick.value ? (opt.dataset.points || "") : "";
    note.hidden = !pick.value && !note.value;
  });

  // What looks wrong in the grid as it stands, said above it.
  function refresh() {
    var notes = [], byPos = {}, heat = form.elements.dead_heat && form.elements.dead_heat.checked;
    rows.forEach(function (r) {
      var pos = q(r, ".rr-pos"), st = q(r, ".rr-status");
      pos.classList.remove("is-dupe");
      var p = parseInt(pos.value, 10);
      if (p && (st.value === "-" || st.value === "classified")) (byPos[p] = byPos[p] || []).push(r);
      if (p && st.value === "-") st.value = "classified";
    });
    var places = Object.keys(byPos).map(Number).sort(function (a, b) { return a - b; });
    places.forEach(function (p) {
      if (byPos[p].length > 1 && !heat) {
        byPos[p].forEach(function (r) { q(r, ".rr-pos").classList.add("is-dupe"); });
        notes.push("place " + p + " is shared by " + byPos[p].map(function (r) { return q(r, ".who").textContent; }).join(" and "));
      }
    });
    if (places.length && places[0] !== 1) notes.push("nobody is placed first");
    var over = tooMany();
    over.forEach(function (t) {
      notes.push(t.team + " has " + t.n + " drivers in this round, and the season races " + cars + " per team");
    });
    var box = byId("rr-notes");
    box.hidden = !notes.length;
    box.textContent = notes.length ? "Before you save: " + notes.join("; ") + "." : "";
    return over;
  }
  form.addEventListener("input", refresh);
  form.addEventListener("change", refresh);

  // Cars per team (PLAN.md 4.13): a team with more drivers in the round
  // than the season's rule allows is not saved. Said before the save, so
  // nothing typed is lost; the server refuses it too.
  var table = q(form, "table.rr"), cars = table ? parseInt(table.dataset.cars, 10) || 2 : 2;
  function tooMany() {
    var by = {}, out = [];
    rows.forEach(function (r) {
      var st = q(r, ".rr-status").value, pen = q(r, ".pen-pick"), pts = q(r, ".rr-penpts"), note = q(r, ".pen-note");
      var on = q(r, ".rr-pos").value !== "" || (st && st !== "-") || (pen && pen.value) ||
               (pts && parseInt(pts.value, 10)) || (note && note.value.trim());
      if (on) (by[r.dataset.te] = by[r.dataset.te] || { team: r.dataset.team, n: 0 }).n += 1;
    });
    Object.keys(by).forEach(function (k) { if (by[k].n > cars) out.push(by[k]); });
    return out;
  }
  form.addEventListener("submit", function (e) {
    if (refresh().length) {
      e.preventDefault();
      byId("rr-notes").scrollIntoView({ block: "center" });
    }
  });

  // Down and up the Finish column with Enter and the arrow keys.
  body.addEventListener("keydown", function (e) {
    if (!e.target.classList.contains("rr-pos") || (e.key !== "Enter" && e.key !== "ArrowDown" && e.key !== "ArrowUp")) return;
    e.preventDefault();
    var live = Array.prototype.slice.call(body.querySelectorAll(".rr-pos"));
    var next = live[live.indexOf(e.target) + (e.key === "ArrowUp" ? -1 : 1)];
    if (next) { next.focus(); next.select(); }
  });

  function setOrder(how) {
    var sorted = rows.slice();
    if (how === "finish") {
      var rank = function (r) {
        var p = parseInt(q(r, ".rr-pos").value, 10);
        if (p) return p;
        return q(r, ".rr-status").value === "-" ? 2000 : 1000;
      };
      sorted.sort(function (a, b) { return rank(a) - rank(b) || a.dataset.i - b.dataset.i; });
    } else {
      sorted.sort(function (a, b) { return a.dataset.i - b.dataset.i; });
    }
    sorted.forEach(function (r) { body.appendChild(r); });
    Array.prototype.forEach.call(form.querySelectorAll("[data-order]"), function (b) {
      b.classList.toggle("on", b.dataset.order === how);
    });
  }
  Array.prototype.forEach.call(form.querySelectorAll("[data-order]"), function (b) {
    b.addEventListener("click", function (e) { e.preventDefault(); setOrder(b.dataset.order); });
  });
})();
