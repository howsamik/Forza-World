/* The homepage keeps the arrival it had in 1.6 (Sam, 2026-11-21): its parts
   one after another (the delays; the movement is in ifma.css) and its
   numbers counting up from 0. The printed number stays if this never runs. */
if (document.body.classList.contains('home') &&
    !document.documentElement.classList.contains('returning') &&
    !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.reveal').forEach(function (el, i) {
    el.style.animationDelay = (60 + Math.min(i * 45, 640)) + 'ms';
  });
  document.querySelectorAll('[data-count]').forEach(function (el) {
    var target = parseFloat(el.getAttribute('data-count')) || 0;
    var t0 = null, dur = 900, done = false;
    el.textContent = '0';
    function step(ts) {
      if (done) return;
      if (!t0) t0 = ts;
      var p = Math.min((ts - t0) / dur, 1);
      p = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * p).toLocaleString('en-US');
      if (p < 1) requestAnimationFrame(step); else done = true;
    }
    requestAnimationFrame(step);
    /* rAF is throttled in a background tab: land on the number anyway. */
    setTimeout(function () {
      if (!done) { done = true; el.textContent = target.toLocaleString('en-US'); }
    }, dur + 400);
  });
}

/* The page title folds into the bar once it scrolls under it. */
(function () {
  var t = document.querySelector('.main .page-title'),
      c = document.getElementById('fwCrumb');
  if (!t || !c || !('IntersectionObserver' in window)) return;
  /* data-crumb where the title alone would not place the page: a season
     entry's title is the name it raced under that season, and twenty
     seasons can share one. */
  c.textContent = (t.getAttribute('data-crumb') || t.textContent).replace(/\s+/g, ' ').trim();
  new IntersectionObserver(function (es) {
    var e = es[0];
    c.classList.toggle('show', !e.isIntersecting && e.boundingClientRect.top < 120);
  }, { rootMargin: '-110px 0px 0px 0px' }).observe(t);
})();

/* Toast lifecycle */
document.querySelectorAll('.toast').forEach(function (t, i) {
  t.querySelector('.toast-x').addEventListener('click', function () {
    t.classList.add('hide'); setTimeout(function () { t.remove(); }, 300);
  });
  setTimeout(function () {
    t.classList.add('hide'); setTimeout(function () { t.remove(); }, 300);
  }, 6500 + i * 900);
});

/* Collapsible add-panels */
document.querySelectorAll('[data-toggle]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var target = document.querySelector(btn.getAttribute('data-toggle'));
    if (!target) return;
    target.classList.toggle('open');
    if (target.classList.contains('open')) {
      var first = target.querySelector('input, select, textarea');
      setTimeout(function () { if (first) first.focus(); }, 380);
    }
  });
});

/* ═══ Forza World bar: the glow behind the glass ═══
   One light source for the whole bar, moved to whichever item the pointer
   is over. Tracking one element rather than giving each link its own glow
   is what makes it read as a lamp behind the pane instead of a hover fill. */
(function () {
  var bar = document.getElementById('fwBar');
  if (!bar) return;
  var glow = bar.querySelector('.fw-glow');
  // Only the centre menu moves the light. The logo and the settings button
  // sit outside its travel, so hovering them fades the glow out where it is
  // rather than dragging it across the whole pill.
  var lit = bar.querySelectorAll('.fw-link');
  var dark = bar.querySelectorAll('.fw-logo, .fw-icon-btn');
  if (!glow || !lit.length) return;

  // Hue shifts along the bar so the light is not the same violet everywhere.
  var TINTS = [
    'rgba(255,46,99,.85), rgba(139,92,246,.35) 45%, transparent 72%',
    'rgba(139,92,246,.85), rgba(0,212,255,.32) 45%, transparent 72%',
    'rgba(0,212,255,.80), rgba(139,92,246,.35) 45%, transparent 72%'
  ];
  // Done synchronously on purpose. mouseenter fires rarely enough that
  // coalescing buys nothing, and rAF is paused while the tab is hidden —
  // which would leave the bar dark on the first hover after a tab switch.
  var nav = bar.querySelector('.fw-nav');

  function place(el) {
    var b = bar.getBoundingClientRect();
    var r = el.getBoundingClientRect();
    var x = r.left - b.left + r.width / 2;
    glow.style.setProperty('--gx', x + 'px');
    // Keyed to the menu's own span, not the bar's: the menu sits in the
    // middle third, so measuring against the full width would give every
    // item the same tint.
    var span = nav ? nav.getBoundingClientRect() : b;
    var t = (r.left + r.width / 2 - span.left) / Math.max(span.width, 1);
    var tint = TINTS[Math.max(0, Math.min(TINTS.length - 1,
               Math.floor(t * TINTS.length)))];
    glow.style.background = 'radial-gradient(closest-side, ' + tint + ')';
  }

  function lightUp(el) {
    place(el);
    bar.classList.add('lit');
  }

  lit.forEach(function (el) {
    el.addEventListener('mouseenter', function () { lightUp(el); });
    el.addEventListener('focus', function () { lightUp(el); });
  });
  // Fade out, but keep --gx where it was, so returning to the menu brings
  // the glow back at the item under the pointer rather than sliding in.
  dark.forEach(function (el) {
    el.addEventListener('mouseenter', function () { bar.classList.remove('lit'); });
    el.addEventListener('focus', function () { bar.classList.remove('lit'); });
  });
  bar.addEventListener('mouseleave', function () { bar.classList.remove('lit'); });
  bar.addEventListener('focusout', function (e) {
    if (!bar.contains(e.relatedTarget)) bar.classList.remove('lit');
  });

  // Park the light under the active item without switching it on, so the
  // first hover slides from somewhere sensible rather than from the left edge.
  var current = bar.querySelector('.fw-link.active, .fw-icon-btn.active');
  if (current) place(current);
})();

/* ═══ Championship rail ═══
   Opening is driven from script rather than :hover, because the same
   state has to be reachable by tap and by keyboard, and because the
   title types itself only on the transition into open — a CSS :hover
   rule would restart it on every pointer jitter. */
(function () {
  var wrap = document.querySelector('[data-champ-rail-wrap]');
  var rail = document.querySelector('[data-champ-rail]');
  if (!wrap || !rail) return;
  var btns = Array.prototype.slice.call(rail.querySelectorAll('.champ-btn'));
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── typing ──
     The flavour text types itself out; the title just glides into place.
     A title is an identity and should be readable the instant the card
     is pointed at, while the blurb is the thing worth watching arrive.
     The per-character delay is derived from the length so a long blurb
     and a short one both finish in about a second — a fixed 34ms/char
     would take four seconds over a paragraph. */
  var TYPE_MS = 1050;
  function type(btn) {
    var el = btn.querySelector('.cb-flavour');
    if (!el || el.dataset.typing === '1') return;
    var full = el.dataset.text || el.textContent.trim();
    el.dataset.text = full;
    if (reduce || !full) { el.textContent = full; return; }
    el.dataset.typing = '1';
    el.classList.add('typing');
    el.textContent = '';
    var step_ms = Math.max(8, Math.round(TYPE_MS / full.length));
    var i = 0;
    (function step() {
      if (el.dataset.typing !== '1') return;          // closed mid-type
      el.textContent = full.slice(0, ++i);
      if (i < full.length) {
        setTimeout(step, step_ms);
      } else {
        el.dataset.typing = '0';
        setTimeout(function () { el.classList.remove('typing'); }, 900);
      }
    })();
  }
  function untype(btn) {
    var el = btn.querySelector('.cb-flavour');
    if (!el) return;
    el.dataset.typing = '0';
    el.classList.remove('typing');
    el.textContent = el.dataset.text || el.textContent;
  }

  /* Every card on the rail, the marquee's copies included. A copy has to
     open like the card it copies: half the time it is the one under the
     pointer, and a card that ignores you reads as a broken one. */
  function cards() { return rail.querySelectorAll('.champ-btn'); }

  function open(btn) {
    if (btn.classList.contains('open')) return;
    cards().forEach(function (o) { if (o !== btn) { o.classList.remove('open'); untype(o); } });
    btn.classList.add('open');
    type(btn);
  }
  function closeAll() {
    cards().forEach(function (o) { o.classList.remove('open'); untype(o); });
    rail.classList.remove('held');
  }

  /* Delegated, so the copies made below answer exactly as the originals
     do without a second set of listeners to keep in step. */
  if (fine) {
    rail.addEventListener('mouseover', function (e) {
      var btn = e.target.closest('.champ-btn');
      if (btn) open(btn);
    });
  }
  rail.addEventListener('click', function (e) {
    var btn = e.target.closest('.champ-btn');
    if (!btn || e.target.closest('.cb-go')) return;  // that one is a link
    if (!btn.classList.contains('open')) { e.preventDefault(); open(btn); }
  });
  rail.addEventListener('keydown', function (e) {
    var btn = e.target.closest('.champ-btn');
    if (!btn) return;
    if (e.key === 'Enter' || e.key === ' ') {
      if (e.target.closest('.cb-go')) return;
      e.preventDefault();
      if (btn.classList.contains('open')) closeAll(); else open(btn);
    } else if (e.key === 'Escape') { closeAll(); }
  });
  rail.addEventListener('focusin', function (e) {
    var btn = e.target.closest('.champ-btn');
    if (btn) open(btn);
  });

  if (fine) wrap.addEventListener('mouseleave', closeAll);
  document.addEventListener('click', function (e) {
    if (!e.target.closest('[data-champ-rail-wrap]')) closeAll();
  });

  /* ── marquee, only when the set does not fit ──
     The decision is arithmetic, not a measurement. Every closed card is
     the same width - its own --cb-w, or the whole rail when the rail is
     narrower than one card - so whether n cards fit is n widths plus the
     gaps between them. Measuring the cards instead read whatever state
     they were caught in: mid-way through closing, or the full-width
     stacked layout a narrow window used to switch to, where the widths
     added up to several times the rail. That is what cloned two series
     that plainly fitted and drove them off the left edge into an empty
     gap.

     Once it runs, the copies follow the originals at the same 16px gap,
     and the track moves by exactly one set plus one gap, so the first
     copy lands where the first card started and the loop has no seam. */
  var GAP = 16;
  var PAD = 4;                                // the rail's own side padding
  var clones = [];

  function makeClones() {
    if (clones.length) return;
    btns.forEach(function (b) {
      var c = b.cloneNode(true);
      c.classList.remove('open');
      c.setAttribute('aria-hidden', 'true');
      c.setAttribute('tabindex', '-1');
      c.querySelectorAll('a, button, [tabindex]').forEach(function (el) {
        el.setAttribute('tabindex', '-1');
      });
      rail.appendChild(c);
      clones.push(c);
    });
  }

  function cardWidth(avail) {
    var w = parseFloat(getComputedStyle(btns[0]).getPropertyValue('--cb-w')) || 340;
    return Math.min(w, avail - PAD);
  }

  function apply() {
    var avail = wrap.clientWidth;
    if (avail < 120) return;                  // not laid out yet
    rail.style.setProperty('--rail-w', (avail - PAD) + 'px');
    var w = cardWidth(avail);
    var set = btns.length * w + GAP * (btns.length - 1);
    var overflows = btns.length > 1 && set > avail - PAD + 0.5;

    if (overflows && !reduce) {
      makeClones();
      clones.forEach(function (c) { c.style.display = ''; });
      var step = set + GAP;
      rail.style.setProperty('--half', step + 'px');
      // A steady ~26 px/s regardless of how many series there are.
      rail.style.setProperty('--drift', Math.max(20, Math.round(step / 26)) + 's');
      rail.classList.add('marquee');
      wrap.classList.remove('scrolls');
    } else {
      clones.forEach(function (c) { c.classList.remove('open'); c.style.display = 'none'; });
      rail.classList.remove('marquee');
      // Asked for no motion: the rail scrolls by hand instead of drifting.
      wrap.classList.toggle('scrolls', overflows);
    }
  }

  if (window.ResizeObserver) new ResizeObserver(apply).observe(wrap);
  window.addEventListener('resize', apply);
  apply();
  requestAnimationFrame(apply);

  /* Touch: hold the drift while a card is open; closing lets it go. */
  wrap.addEventListener('touchstart', function () { rail.classList.add('held'); },
                        { passive: true });
})();

/* Long histories start clamped; the button un-clamps and never re-clamps. */
document.querySelectorAll('[data-prose-more]').forEach(function (btn) {
  var box = document.querySelector(btn.getAttribute('data-prose-more'));
  if (!box) return;
  if (box.scrollHeight <= box.clientHeight + 8) { btn.style.display = 'none'; return; }
  btn.addEventListener('click', function () {
    box.classList.remove('prose-clamp');
    btn.remove();
  });
});

/* Mobile sidebar */
var menuBtn = document.getElementById('menuBtn');
if (menuBtn) menuBtn.addEventListener('click', function () {
  document.getElementById('sidebar').classList.toggle('open');
});

/* Confirm destructive submits */
/* ═══ Unsaved work ═════════════════════════════════════════════════
   A form that has been typed in and not saved asks before the page is
   left. A typed round - twenty-two rows - used to vanish on a click of
   another round's chip. Any form marked data-guard, and every edit form
   (.fcard), is watched; saving clears it. A script that fills fields
   itself calls window.ifmaDirty(), since that fires no input event. */
(function () {
  var dirty = false;
  document.querySelectorAll('form[data-guard], .fcard form[method="post"]').forEach(function (f) {
    f.addEventListener('input', function () { dirty = true; });
    f.addEventListener('change', function () { dirty = true; });
    f.addEventListener('submit', function () { dirty = false; });
  });
  window.ifmaDirty = function () { dirty = true; };
  window.addEventListener('beforeunload', function (e) {
    if (!dirty) return;
    e.preventDefault();
    e.returnValue = '';
  });
})();

/* The confirm sheet (DESIGN.md, Components). The form's own question, and
   its own button's words on the act; red only for what destroys. */
(function () {
  var sheet = document.getElementById('confirmSheet');
  document.querySelectorAll('form[data-confirm]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (f.dataset.confirmed) return;
      e.preventDefault();
      if (!sheet || !sheet.showModal) {
        if (window.confirm(f.getAttribute('data-confirm'))) { f.dataset.confirmed = '1'; f.submit(); }
        return;
      }
      var btn = f.querySelector('[type=submit]');
      var words = (btn && btn.textContent.trim()) || '';
      var act = sheet.querySelector('[data-sheet=go]');
      var destroys = /\/(delete|remove)\b/.test(f.getAttribute('action') || '') ||
                     /^(delete|remove|terminate)\b/i.test(words);
      sheet.querySelector('#confirmQ').textContent = f.getAttribute('data-confirm');
      act.textContent = words || (destroys ? 'Delete' : 'Confirm');
      act.className = 'l2-btn ' + (destroys ? 'danger-fill' : 'primary');
      act.onclick = function () { sheet.close(); f.dataset.confirmed = '1'; f.submit(); };
      sheet.showModal();
      sheet.querySelector('[data-sheet=cancel]').focus();
    });
  });
  if (sheet) sheet.querySelector('[data-sheet=cancel]').addEventListener('click', function () { sheet.close(); });
})();

/* Tabs */
document.querySelectorAll('[data-tabs]').forEach(function (scope) {
  var btns = scope.querySelectorAll('[data-tab]');
  btns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      btns.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      scope.querySelectorAll('.tab-panel').forEach(function (p) {
        p.classList.toggle('active', p.getAttribute('data-panel') === btn.getAttribute('data-tab'));
      });
    });
  });
});

/* Interactive half-star rating inputs */
document.querySelectorAll('.star-input').forEach(function (wrap) {
  var input = document.querySelector(wrap.getAttribute('data-target'));
  var fill = wrap.querySelector('.fill');
  var out = wrap.parentElement.querySelector('.star-value');
  function render(v) {
    fill.style.width = (v / 5 * 100) + '%';
    if (out) out.textContent = v ? v.toFixed(1).replace('.0', '') + ' / 5' : '—';
  }
  render(parseFloat(input.value) || 0);
  for (var i = 1; i <= 10; i++) {
    (function (i) {
      var zone = document.createElement('span');
      zone.className = 'zone';
      zone.style.left = ((i - 1) * 10) + '%';
      zone.style.width = '10%';
      zone.addEventListener('mouseenter', function () { render(i / 2); });
      zone.addEventListener('mouseleave', function () { render(parseFloat(input.value) || 0); });
      zone.addEventListener('click', function () {
        input.value = (parseFloat(input.value) === i / 2) ? '' : i / 2;
        render(parseFloat(input.value) || 0);
      });
      wrap.appendChild(zone);
    })(i);
  }
});

/* League level slider labels */
document.querySelectorAll('.league-slider').forEach(function (box) {
  var range = box.querySelector('input[type=range]');
  var ticks = box.querySelectorAll('.league-ticks span');
  function update() {
    ticks.forEach(function (t, i) { t.classList.toggle('on', i + 1 === parseInt(range.value, 10)); });
  }
  range.addEventListener('input', update);
  update();
});

/* Contract role: custom text + reserve greys out seat priority */
document.querySelectorAll('select[data-role-select]').forEach(function (sel) {
  var form = sel.closest('form');
  var custom = form.querySelector('[data-role-custom]');
  var prio = form.querySelector('[data-priority-box]');
  function update() {
    var isCustom = sel.value === '__custom';
    var isReserve = sel.value.toLowerCase() === 'reserve';
    if (custom) custom.style.display = isCustom ? '' : 'none';
    if (prio) {
      var select = prio.querySelector('select');
      var note = prio.querySelector('[data-reserve-note]');
      select.disabled = isReserve;
      select.style.display = isReserve ? 'none' : '';
      if (note) note.style.display = isReserve ? '' : 'none';
      prio.style.opacity = isReserve ? '.55' : '1';
    }
  }
  sel.addEventListener('change', update);
  update();
});

/* Colour picker <-> hex text sync */
document.querySelectorAll('.color-pair').forEach(function (pair) {
  var picker = pair.querySelector('input[type=color]');
  var text = pair.querySelector('input[type=text]');
  if (!picker || !text) return;
  picker.addEventListener('input', function () { text.value = picker.value; });
  text.addEventListener('input', function () {
    if (/^#[0-9a-fA-F]{6}$/.test(text.value.trim())) picker.value = text.value.trim();
  });
});

/* An address ending in #<id> of a folded new-look section opens it, so a
   link can land on a form ("Start the next season" -> the hub's #add-season). */
if (location.hash.length > 1) {
  var opened = document.getElementById(location.hash.slice(1));
  if (opened && opened.classList.contains('l2-collapse')) opened.classList.add('open');
}

/* A worn colour combination fills the three colour boxes of its form. */
document.querySelectorAll('[data-livery]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var vals = btn.getAttribute('data-livery').split(',');
    ['color_primary', 'color_secondary', 'color_accent'].forEach(function (name, i) {
      var box = btn.form && btn.form.querySelector('input[name=' + name + ']');
      if (box) { box.value = vals[i] || ''; box.dispatchEvent(new Event('input')); }
    });
  });
});

/* Drag-and-drop custom order with memory (localStorage).
   Active only when the view is not explicitly sorted. */
document.querySelectorAll('[data-reorder]').forEach(function (container) {
  if (container.hasAttribute('data-sorted')) return;
  var key = 'ifma-order-' + container.getAttribute('data-reorder');
  function items() {
    return Array.prototype.slice.call(container.querySelectorAll(':scope > [data-id]'));
  }
  var stored = null;
  try { stored = JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) {}
  if (stored && stored.length) {
    var map = {};
    items().forEach(function (el) { map[el.getAttribute('data-id')] = el; });
    stored.forEach(function (id) { if (map[id]) container.appendChild(map[id]); });
  }
  function save() {
    localStorage.setItem(key, JSON.stringify(
      items().map(function (el) { return el.getAttribute('data-id'); })));
  }
  var src = null;
  items().forEach(function (el) {
    el.setAttribute('draggable', 'true');
    el.addEventListener('dragstart', function (e) {
      src = el; el.classList.add('drag-src');
      e.dataTransfer.effectAllowed = 'move';
      try { e.dataTransfer.setData('text/plain', el.getAttribute('data-id')); } catch (err) {}
    });
    el.addEventListener('dragend', function () {
      if (src) src.classList.remove('drag-src');
      items().forEach(function (x) { x.classList.remove('drag-over-top', 'drag-over-bot'); });
      src = null; save();
    });
    el.addEventListener('dragover', function (e) {
      if (!src || src === el) return;
      e.preventDefault();
      var rect = el.getBoundingClientRect();
      var before = (e.clientY - rect.top) < rect.height / 2;
      el.classList.toggle('drag-over-top', before);
      el.classList.toggle('drag-over-bot', !before);
      container.insertBefore(src, before ? el : el.nextSibling);
    });
    el.addEventListener('dragleave', function () {
      el.classList.remove('drag-over-top', 'drag-over-bot');
    });
    el.addEventListener('drop', function (e) { e.preventDefault(); });
  });
});

/* ═══ Custom bounce sliders ═══════════════════════════════════════ */
(function () {
  var SCALE = ["#2fe6a8", "#ffd166", "#ffb454", "#ff4d5e", "#8b5cf6"];
  document.querySelectorAll('.fslider').forEach(function (sl) {
    var input = document.querySelector(sl.getAttribute('data-target'));
    var fill = sl.querySelector('.fslider-fill');
    var thumb = sl.querySelector('.fslider-thumb');
    var label = sl.querySelector('.fslider-label');
    var max = parseInt(sl.getAttribute('data-max') || '5', 10);
    var min = parseInt(sl.getAttribute('data-min') || '1', 10);
    var labels = (sl.getAttribute('data-labels') || '').split('|');
    var emojis = (sl.getAttribute('data-emojis') || '').split('|');
    var useScale = sl.hasAttribute('data-scale');
    /* The Clear button is the slider's own: the next one after it. */
    var clear = sl.nextElementSibling;
    while (clear && !clear.classList.contains('fslider-clear')) {
      if (clear.classList.contains('fslider')) { clear = null; break; }
      clear = clear.nextElementSibling;
    }
    /* Not set: no fill, no value posted. The slider used to open on a
       number and write it into the form before anyone touched it. */
    function unset() {
      sl.classList.add('is-unset');
      fill.style.width = '0%';
      thumb.style.transform = 'translateX(0)';
      thumb.textContent = '';
      thumb.style.boxShadow = '';
      sl.style.boxShadow = '';
      if (label) { label.textContent = 'Not set'; label.style.color = ''; }
      if (input) input.value = '';
      if (clear) clear.hidden = true;
    }
    function render(v) {
      sl.classList.remove('is-unset');
      if (clear) clear.hidden = false;
      var frac = (v - min) / (max - min);
      var pct = frac * 100;
      var color = useScale ? SCALE[Math.min(v - 1, SCALE.length - 1)] : 'var(--a2)';
      fill.style.width = pct + '%';
      fill.style.background = color;
      var trackW = sl.clientWidth - 6 - thumb.offsetWidth;
      thumb.style.transform = 'translateX(' + (frac * trackW) + 'px)';
      thumb.textContent = emojis[v - min] || '';
      thumb.style.boxShadow = '0 4px 18px ' + (useScale ? color : 'rgba(139,92,246,.6)') + ', inset 0 1px 0 rgba(255,255,255,.4)';
      sl.style.boxShadow = 'inset 0 2px 8px rgba(0,0,0,.4), 0 0 22px -6px ' + (useScale ? color : 'rgba(139,92,246,.5)');
      if (label) { label.textContent = labels[v - min] || v; label.style.color = useScale ? color : 'var(--text-1)'; }
      if (input) input.value = v;
    }
    function fromEvent(e) {
      var rect = sl.getBoundingClientRect();
      var x = ((e.touches ? e.touches[0].clientX : e.clientX) - rect.left) / rect.width;
      var v = Math.round(min + x * (max - min));
      return Math.max(min, Math.min(max, v));
    }
    var dragging = false;
    sl.addEventListener('mousedown', function (e) { dragging = true; render(fromEvent(e)); });
    window.addEventListener('mousemove', function (e) { if (dragging) render(fromEvent(e)); });
    window.addEventListener('mouseup', function () { dragging = false; });
    sl.addEventListener('click', function (e) { render(fromEvent(e)); });
    if (clear) clear.addEventListener('click', unset);
    var start = parseInt((input && input.value) || sl.getAttribute('data-value') || '', 10);
    requestAnimationFrame(function () { if (isNaN(start)) unset(); else render(start); });
  });
})();

/* ═══ Flag / country picker ═══════════════════════════════════════ */
document.querySelectorAll('.flag-field').forEach(function (field) {
  var pop = field.querySelector('.flag-pop');
  var current = field.querySelector('.flag-current');
  var search = field.querySelector('.flag-search');
  var input = field.querySelector('input[type=hidden]');
  var display = field.querySelector('.flag-current .fg');
  var name = field.querySelector('.flag-current .nm');
  current.addEventListener('click', function () {
    pop.classList.toggle('open');
    if (pop.classList.contains('open') && search) { search.value = ''; filter(''); search.focus(); }
  });
  function filter(q) {
    q = q.toLowerCase();
    field.querySelectorAll('.flag-cell').forEach(function (c) {
      c.style.display = c.getAttribute('data-name').toLowerCase().indexOf(q) >= 0
        || c.getAttribute('data-code').indexOf(q) >= 0 ? '' : 'none';
    });
  }
  if (search) search.addEventListener('input', function () { filter(search.value); });
  field.querySelectorAll('.flag-cell').forEach(function (c) {
    c.addEventListener('click', function () {
      input.value = c.getAttribute('data-code');
      if (display) display.textContent = c.querySelector('.fg').textContent;
      if (name) name.textContent = c.getAttribute('data-name');
      field.querySelectorAll('.flag-cell').forEach(function (x) { x.classList.remove('sel'); });
      c.classList.add('sel');
      pop.classList.remove('open');
    });
  });
  document.addEventListener('click', function (e) { if (!field.contains(e.target)) pop.classList.remove('open'); });
});

/* ═══ Image upload dropzone + preview ═════════════════════════════ */
document.querySelectorAll('.uploader').forEach(function (up) {
  var input = up.querySelector('input[type=file]');
  var preview = up.querySelector('.up-preview');
  var hint = up.querySelector('.up-hint');
  up.addEventListener('click', function (e) { if (e.target.tagName !== 'INPUT') input.click(); });
  function show(file) {
    if (!file) return;
    var url = URL.createObjectURL(file);
    if (preview) { preview.src = url; preview.style.display = ''; }
    if (hint) hint.textContent = file.name;
  }
  input.addEventListener('change', function () { if (input.files[0]) show(input.files[0]); });
  ['dragover', 'dragenter'].forEach(function (ev) {
    up.addEventListener(ev, function (e) { e.preventDefault(); up.classList.add('drag'); });
  });
  ['dragleave', 'drop'].forEach(function (ev) {
    up.addEventListener(ev, function (e) { e.preventDefault(); up.classList.remove('drag'); });
  });
  up.addEventListener('drop', function (e) {
    if (e.dataTransfer.files[0]) { input.files = e.dataTransfer.files; show(e.dataTransfer.files[0]); }
  });
});

/* ═══ Widget grid: edit / drag / resize / add / remove + memory ═══ */
document.querySelectorAll('[data-wgrid]').forEach(function (grid) {
  var key = 'ifma-wgrid-' + grid.getAttribute('data-wgrid');
  /* The layout's version is kept BESIDE the layout. It used to be set as
     a property on the saved array, which JSON.stringify silently drops,
     so the "once" migration below ran on every single page load. */
  var verKey = key + ':v';
  var LAYOUT_VERSION = 3;
  function widgets() { return Array.prototype.slice.call(grid.querySelectorAll(':scope > .widget')); }
  function load() { try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) { return null; } }
  function save() {
    var state = widgets().map(function (w) {
      /* A panel that fits its content saves no height until someone
         drags one. The layout is shared by every page of this kind, so a
         height fitted to a twelve-driver season, saved, would put a
         scrollbar on a twenty-four-driver one. */
      var sized = w.dataset.sized === '1';
      var fitted = w.hasAttribute('data-fit') && !sized;
      return { id: w.getAttribute('data-id'), w: w.style.getPropertyValue('--w'),
               h: fitted ? '' : w.style.getPropertyValue('--h'),
               sized: sized, hidden: w.classList.contains('hidden') };
    });
    try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) {}
    refreshShelf();
  }
  var saved = load();
  var ver = 0;
  try { ver = parseInt(localStorage.getItem(verKey), 10) || 0; } catch (e) {}
  if (saved && ver < LAYOUT_VERSION) {
    var byId = {}; widgets().forEach(function (w) { byId[w.getAttribute('data-id')] = w; });
    saved = saved.map(function (s) {
      var w = byId[s.id];
      if (!w) return s;
      var out = { id: s.id, w: s.w, h: s.h, sized: !!s.sized, hidden: s.hidden };
      /* v2. A stat tile used to default to two rows and now defaults to
         one. A saved "2" on a stat tile is therefore the OLD DEFAULT
         rather than a height anyone chose, so it is dropped once. */
      if (ver < 2 && w.classList.contains('stat') && String(s.h) === '2') out.h = '';
      /* v3. Before panels fitted their content, every panel's height was
         saved whether anyone had chosen it or not. A fitting panel that
         still holds its old default was never sized by anyone, so it goes
         back to fitting; any other height was dragged there on purpose,
         and is kept as the user's. */
      if (ver < 3 && w.hasAttribute('data-fit') && !s.sized) {
        if (!s.h || String(s.h) === w.getAttribute('data-fit-was')) out.h = '';
        else out.sized = true;
      }
      /* v3. A panel taken off the page for everyone comes off a layout
         that was saved with it showing - once. After that it is back in
         Show or hide, and showing it again sticks. */
      if (ver < 3 && w.hasAttribute('data-rehide')) out.hidden = true;
      return out;
    });
    try { localStorage.setItem(key, JSON.stringify(saved)); } catch (e) {}
  }
  /* Stamped whether or not there was anything to migrate. A layout saved
     for the first time AFTER this version must not be migrated later -
     that would take a panel the user deliberately showed off the page. */
  try { localStorage.setItem(verKey, String(LAYOUT_VERSION)); } catch (e) {}
  if (saved) {
    /* The order the template wrote them in, before the saved order is
       applied: it is where a panel the layout has never seen belongs. */
    var tmpl = widgets();
    var known = {};
    var map = {}; tmpl.forEach(function (w) { map[w.getAttribute('data-id')] = w; });
    saved.forEach(function (s) {
      var w = map[s.id];
      if (!w) return;
      known[s.id] = true;
      if (s.w) w.style.setProperty('--w', s.w);
      if (s.h) w.style.setProperty('--h', s.h);
      if (s.sized) w.dataset.sized = '1';
      w.classList.toggle('hidden', !!s.hidden);
      /* Both ways. A panel that starts hidden carries display:none in
         the template, and this used to set it only when hiding - so one
         shown from the shelf lost its class on the next load but kept
         the inline display:none, and came back invisible while its chip
         said it was on the page. */
      w.style.display = s.hidden ? 'none' : '';
      grid.appendChild(w);
    });
    /* A panel added to the page after the layout was saved is in no saved
       order. Left alone it stayed where the template put it while every
       saved panel was re-appended after it - so it opened as the FIRST
       thing on the page, above the stat tiles, on every page of the kind.
       Each one goes directly after the panel it follows in the template,
       wherever the user has dragged that panel to. Walked in template
       order, so the panel before it has always been placed already. */
    tmpl.forEach(function (w, i) {
      if (known[w.getAttribute('data-id')]) return;
      if (i === 0) grid.insertBefore(w, grid.firstChild);
      else tmpl[i - 1].after(w);
    });
  }
  // controls injected per widget
  widgets().forEach(function (w) {
    if (w.querySelector('.w-controls')) return;
    var grip = document.createElement('div'); grip.className = 'w-grip';
    grip.innerHTML = '<svg><use href="#i-grip"/></svg>'; w.appendChild(grip);
    var ctr = document.createElement('div'); ctr.className = 'w-controls';
    ctr.innerHTML = '<div class="w-btn" data-act="remove" title="Remove">✕</div>';
    w.appendChild(ctr);
    ctr.querySelector('[data-act=remove]').addEventListener('click', function (e) {
      e.stopPropagation(); w.classList.add('hidden'); w.style.display = 'none'; save();
    });

    // Drag the edges instead of cycling a button through preset sizes.
    ['x', 'y', 'xy'].forEach(function (axis) {
      var h = document.createElement('div');
      h.className = 'w-res w-res-' + axis;
      h.setAttribute('data-axis', axis);
      w.appendChild(h);
      h.addEventListener('pointerdown', function (e) { startResize(e, w, axis); });
    });
  });

  /* ── Panels sized to their content ────────────────────────────
     A panel marked data-fit opens tall enough that nothing in it
     scrolls: every driver in the season table, every team in the
     constructors'. The grid moves in whole rows, so it takes the fewest
     rows that hold the content. A panel whose height someone dragged is
     left alone - that is the only way one of these grows a scrollbar.

     Layout sizes throughout (offsetHeight, clientHeight), never
     getBoundingClientRect: panels enter with a scale animation, and a
     rect measured mid-animation is a few pixels short. */
  function fitOne(w) {
    if (!w.hasAttribute('data-fit') || w.dataset.sized === '1'
        || w.classList.contains('hidden')) return;
    var card = w.querySelector(':scope > .card');
    if (!card || !card.offsetHeight) return;       // not laid out
    var gs = getComputedStyle(grid);
    var rowH = parseFloat(gs.gridAutoRows) || 92;
    var gap = parseFloat(gs.rowGap) || 16;
    function contentOf(el) {
      var s = getComputedStyle(el);
      var h = parseFloat(s.paddingTop) + parseFloat(s.paddingBottom);
      [].forEach.call(el.children, function (c) {
        var m = getComputedStyle(c);
        if (m.position === 'absolute' || m.position === 'fixed') return;
        h += c.offsetHeight + parseFloat(m.marginTop) + parseFloat(m.marginBottom);
      });
      return h;
    }
    var body = card.querySelector(':scope > .wbody');
    var need;
    if (body) {
      /* Everything in the card that is not the body's content: the
         heading, the padding, the borders, and a sideways scrollbar when
         the table is wider than the panel - clientHeight excludes it. */
      need = (card.offsetHeight - body.clientHeight) + contentOf(body);
    } else {
      /* No scrolling body means an empty state - "no rounds scheduled
         yet" - which should be a short panel, not one sized for a table
         that does not exist. */
      var cs = getComputedStyle(card);
      need = contentOf(card) + parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth);
    }
    need = Math.ceil(need) + 1;
    var rows = Math.max(1, Math.ceil((need + gap) / (rowH + gap)));
    if (String(rows) !== w.style.getPropertyValue('--h').trim()) {
      w.style.setProperty('--h', rows);
    }
  }
  function fitAll() { widgets().forEach(fitOne); }
  fitAll();
  // Text measured before the web font arrives is a different height.
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitAll);
  var refit = null;
  window.addEventListener('resize', function () {
    clearTimeout(refit); refit = setTimeout(fitAll, 150);
  });

  // Snap to whole grid cells while dragging: the layout is a grid, so a
  // resize that lands between columns has nowhere to go.
  function startResize(e, w, axis) {
    if (!grid.classList.contains('editing')) return;
    e.preventDefault(); e.stopPropagation();
    var cols = parseInt(getComputedStyle(grid).getPropertyValue('--cols'), 10) || 8;
    var scale = parseFloat(getComputedStyle(grid).getPropertyValue('--wscale')) || 1;
    var gap = parseFloat(getComputedStyle(grid).gap) || 16;
    var rowH = parseFloat(getComputedStyle(grid).gridAutoRows) || 92;
    var colW = (grid.clientWidth - gap * (cols - 1)) / cols;
    var startX = e.clientX, startY = e.clientY;
    var w0 = parseFloat(w.style.getPropertyValue('--w')) || 2;
    var h0 = parseFloat(w.style.getPropertyValue('--h')) || 2;
    var maxW = Math.round(cols / scale);

    w.classList.add('resizing');
    document.body.classList.add('w-resizing');
    e.target.setPointerCapture(e.pointerId);

    function move(ev) {
      if (axis !== 'y') {
        var dCols = Math.round((ev.clientX - startX) / ((colW + gap) * scale));
        var nw = Math.min(maxW, Math.max(1, w0 + dCols));
        w.style.setProperty('--w', nw);
      }
      if (axis !== 'x') {
        var dRows = Math.round((ev.clientY - startY) / (rowH + gap));
        w.style.setProperty('--h', Math.max(1, Math.min(14, h0 + dRows)));
      }
    }
    function up(ev) {
      e.target.releasePointerCapture(ev.pointerId);
      e.target.removeEventListener('pointermove', move);
      e.target.removeEventListener('pointerup', up);
      w.classList.remove('resizing');
      document.body.classList.remove('w-resizing');
      /* Dragging the height is choosing one: from here on this panel
         keeps it, and scrolls if its content is taller. Dragging only
         the width leaves the height to fitting, which is re-measured
         because a narrower panel can grow a sideways scrollbar. */
      if (axis === 'x') fitOne(w);
      else w.dataset.sized = '1';
      save();
    }
    e.target.addEventListener('pointermove', move);
    e.target.addEventListener('pointerup', up);
  }
  // drag reorder (only in edit mode)
  var dragEl = null;
  widgets().forEach(function (w) {
    w.setAttribute('draggable', 'false');
    w.addEventListener('dragstart', function (e) {
      if (!grid.classList.contains('editing')) return;
      dragEl = w; w.classList.add('dragging');
      e.dataTransfer.effectAllowed = 'move';
    });
    w.addEventListener('dragend', function () {
      if (dragEl) dragEl.classList.remove('dragging');
      widgets().forEach(function (x) { x.classList.remove('drop-target'); });
      dragEl = null; save();
    });
    w.addEventListener('dragover', function (e) {
      if (!dragEl || dragEl === w) return; e.preventDefault();
      var r = w.getBoundingClientRect();
      var before = (e.clientX - r.left) < r.width / 2;
      grid.insertBefore(dragEl, before ? w : w.nextSibling);
    });
  });
  function setEditing(on) {
    grid.classList.toggle('editing', on);
    widgets().forEach(function (w) { w.setAttribute('draggable', on ? 'true' : 'false'); });
  }
  // wire the layout toolbar for this grid
  var bar = document.querySelector('[data-wgrid-bar="' + grid.getAttribute('data-wgrid') + '"]');
  var shelf = document.querySelector('[data-wgrid-shelf="' + grid.getAttribute('data-wgrid') + '"]');
  function refreshShelf() {
    if (!shelf) return;
    shelf.querySelectorAll('.shelf-chip').forEach(function (chip) {
      var w = grid.querySelector(':scope > .widget[data-id="' + chip.getAttribute('data-id') + '"]');
      chip.classList.toggle('in', w && !w.classList.contains('hidden'));
    });
  }
  if (bar) {
    var editBtn = bar.querySelector('[data-act=edit]');
    var addBtn = bar.querySelector('[data-act=add]');
    var resetBtn = bar.querySelector('[data-act=reset]');
    if (editBtn) editBtn.addEventListener('click', function () {
      var on = !grid.classList.contains('editing'); setEditing(on);
      editBtn.classList.toggle('btn-primary', on); editBtn.classList.toggle('btn-ghost', !on);
      editBtn.querySelector('.lbl').textContent = on ? 'Done' : 'Edit layout';
    });
    if (addBtn && shelf) addBtn.addEventListener('click', function () { shelf.classList.toggle('open'); });
    if (resetBtn) resetBtn.addEventListener('click', function () {
      /* Reset used to wipe the layout with no warning and no account of
         what it touched. */
      if (!confirm("Reset this page's layout?\n\nEvery panel comes back, in its "
                   + "original position and size. Only this page is affected, and "
                   + "nothing in the database changes.")) return;
      localStorage.removeItem(key); location.reload();
    });
    var toggle = bar.querySelector('.lay-toggle');
    var panel = bar.querySelector('.lay-panel');
    if (toggle && panel) {
      toggle.addEventListener('click', function (e) {
        e.stopPropagation();
        var open = panel.hidden;
        panel.hidden = !open;
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        toggle.classList.toggle('btn-primary', open);
        toggle.classList.toggle('btn-ghost', !open);
      });
      /* Click anywhere else and it goes away, like any other popover. */
      document.addEventListener('click', function (e) {
        if (!panel.hidden && !bar.contains(e.target)) {
          panel.hidden = true;
          toggle.setAttribute('aria-expanded', 'false');
          toggle.classList.add('btn-ghost'); toggle.classList.remove('btn-primary');
        }
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && !panel.hidden) { toggle.click(); }
      });
    }
  }
  if (shelf) shelf.querySelectorAll('.shelf-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      var w = grid.querySelector(':scope > .widget[data-id="' + chip.getAttribute('data-id') + '"]');
      if (!w) return;
      var show = w.classList.contains('hidden');
      w.classList.toggle('hidden', !show); w.style.display = show ? '' : 'none';
      if (show) { grid.appendChild(w); fitOne(w); }
      save();
    });
  });
  refreshShelf();
});

/* ═══ Championships: carousel, league columns, podium tips ═══════ */
(function () {
  var rail = document.getElementById('champCarousel');
  if (rail) {
    var step = function () { var c = rail.querySelector('.cc'); return c ? c.getBoundingClientRect().width + 18 : 320; };
    document.querySelectorAll('.car-nav').forEach(function (b) {
      b.addEventListener('click', function () {
        rail.scrollBy({ left: (b.classList.contains('next') ? 1 : -1) * step(), behavior: 'smooth' });
      });
    });
    /* A wheel over the rail scrolls it sideways; the page keeps its own scroll. */
    rail.addEventListener('wheel', function (e) {
      if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && rail.scrollWidth > rail.clientWidth) {
        rail.scrollLeft += e.deltaY; e.preventDefault();
      }
    }, { passive: false });
  }

  function notify(text, kind) {
    var box = document.getElementById('toasts'); if (!box) return;
    var t = document.createElement('div'); t.className = 'toast ' + (kind || 'ok');
    t.innerHTML = '<button class="toast-x" aria-label="Dismiss">\u00d7</button>';
    t.insertBefore(document.createTextNode(text), t.firstChild);
    box.appendChild(t);
    t.querySelector('.toast-x').addEventListener('click', function () { t.remove(); });
    setTimeout(function () { t.classList.add('hide'); setTimeout(function () { t.remove(); }, 300); }, 4200);
  }

  /* League columns. Every column's order is sent after a drop, so the
     tier and the position are written together. */
  var cols = document.getElementById('leagueCols');
  if (cols) {
    var src = null;
    var leagueName = {}, leagueColor = {};
    cols.querySelectorAll('.league-col').forEach(function (col) {
      leagueName[col.dataset.tier] = col.querySelector('.lc-name').textContent.trim();
      leagueColor[col.dataset.tier] = getComputedStyle(col).getPropertyValue('--lc').trim();
    });
    function payload() {
      var out = {};
      cols.querySelectorAll('.league-col').forEach(function (col) {
        out[col.dataset.tier] = Array.prototype.map.call(col.querySelectorAll('.lp'), function (p) { return p.dataset.id; });
      });
      return out;
    }
    function commit() {
      var body = payload();
      fetch(cols.dataset.endpoint, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ columns: body })
      }).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function () {
          /* Reflect the new level on the card in the carousel. */
          Object.keys(body).forEach(function (tier) {
            body[tier].forEach(function (id) {
              var lg = document.querySelector('.cc[data-id="' + id + '"] [data-league]');
              if (lg) { lg.textContent = leagueName[tier]; lg.style.color = leagueColor[tier]; }
            });
          });
          notify('League levels saved.');
        })
        .catch(function () { notify('Could not save the league change \u2014 reloading.', 'alert');
                             setTimeout(function () { location.reload(); }, 1200); });
    }
    cols.querySelectorAll('.lp').forEach(function (p) {
      /* A pill is a link to the hub; a drag must not also open it. */
      p.addEventListener('click', function (e) { if (p.classList.contains('moved')) { e.preventDefault(); p.classList.remove('moved'); } });
      p.addEventListener('dragstart', function (e) {
        src = p; p.classList.add('drag-src');
        e.dataTransfer.effectAllowed = 'move';
        try { e.dataTransfer.setData('text/plain', p.dataset.id); } catch (err) {}
      });
      p.addEventListener('dragend', function () {
        if (src) { src.classList.remove('drag-src'); src.classList.add('moved'); }
        cols.querySelectorAll('.league-col').forEach(function (c) { c.classList.remove('over'); });
        src = null;
      });
    });
    cols.querySelectorAll('.league-col').forEach(function (col) {
      var body = col.querySelector('.lc-body'), empty = col.querySelector('.lc-empty');
      col.addEventListener('dragenter', function (e) { if (src) { e.preventDefault(); col.classList.add('over'); } });
      col.addEventListener('dragleave', function (e) { if (!col.contains(e.relatedTarget)) col.classList.remove('over'); });
      col.addEventListener('dragover', function (e) {
        if (!src) return;
        e.preventDefault(); e.dataTransfer.dropEffect = 'move';
        var pills = Array.prototype.filter.call(body.querySelectorAll('.lp'), function (x) { return x !== src; });
        var after = null;
        for (var i = 0; i < pills.length; i++) {
          var r = pills[i].getBoundingClientRect();
          if (e.clientY < r.top + r.height / 2) { after = pills[i]; break; }
        }
        body.insertBefore(src, after || empty);
      });
      col.addEventListener('drop', function (e) { e.preventDefault(); col.classList.remove('over'); commit(); });
    });
  }

  /* Podium breakdown: hover shows it, a tap pins it. */
  document.querySelectorAll('.pod').forEach(function (p) {
    p.addEventListener('click', function () { p.classList.toggle('on'); });
  });
})();

/* ═══ Narrow screens: label every cell from its column ═══════════
   Done in script so no template has to write data-label several hundred
   times. Only below the breakpoint, only for tables small enough that
   walking them is free, and only once per table. */
(function () {
  var BREAK = 720, LIMIT = 400;
  function stack() {
    if (window.innerWidth > BREAK) return;
    document.querySelectorAll('table.tbl').forEach(function (tbl) {
      if (tbl.dataset.stacked === '1') return;
      /* A season-by-season grid is meant to be read as a grid. */
      if (tbl.classList.contains('pgrid')) return;
      var rows = tbl.tBodies[0] ? tbl.tBodies[0].rows : [];
      if (!rows.length || rows.length > LIMIT) return;
      var heads = [];
      var hr = tbl.tHead && tbl.tHead.rows[tbl.tHead.rows.length - 1];
      if (hr) {
        for (var i = 0; i < hr.cells.length; i++) {
          heads.push((hr.cells[i].textContent || '').trim());
        }
      }
      for (var r = 0; r < rows.length; r++) {
        var cells = rows[r].cells;
        for (var c = 0; c < cells.length; c++) {
          if (!cells[c].hasAttribute('data-label')) {
            cells[c].setAttribute('data-label', heads[c] || '');
          }
        }
      }
      tbl.classList.add('stacked');
      tbl.dataset.stacked = '1';
    });
  }
  stack();
  var t;
  window.addEventListener('resize', function () {
    clearTimeout(t); t = setTimeout(stack, 180);
  });
})();

/* ═══ The timeline, shrunk ════════════════════════════════════════
   The dashboard and the championship hub embed the same component the
   /timeline page uses. All they need is the scale: compact fits the
   whole span into the widget, the seasons lens keeps the 64px quarter so
   a season is a readable block, and both open looking at the latest
   year rather than at the beginning of history. */
(function () {
  var minis = document.querySelectorAll('.tlx.mini');
  if (!minis.length) return;
  function size(el) {
    var frame = el.querySelector('.tlx-frame');
    if (!frame) return;
    var years = parseInt(el.style.getPropertyValue('--years'), 10) || 1;
    if (el.dataset.mode !== 'compact') {
      el.style.removeProperty('--yw');
    } else {
      var yw = Math.max(30, (frame.clientWidth - 4) / years);
      el.style.setProperty('--yw', yw.toFixed(2) + 'px');
      el.dataset.dense = yw < 58 ? '1' : '0';
    }
    if (el.dataset.anchor === 'end') frame.scrollLeft = frame.scrollWidth;
  }
  minis.forEach(function (el) {
    size(el);
    if (window.ResizeObserver) {
      new ResizeObserver(function () { size(el); })
        .observe(el.querySelector('.tlx-frame'));
    }
  });
})();
/* ── Rule controls ─────────────────────────────────────────────────
   Each [data-rule] keeps its value in a hidden input, which is what the
   form posts: blank means "not set" on an era and "same as the era" on a
   season. The visible control only ever shows the value in force - the
   season's own, else the era's.

   On a season, setting a rule to exactly what the era has is not a
   change: the hidden value goes back to blank and the highlight goes, so
   what is saved is only what really differs from the era. */
(function () {
  var rules = document.querySelectorAll('[data-rule]');
  if (!rules.length) return;
  rules.forEach(function (el) {
    var own = function (sel) {
      // This rule's own parts, never those of a rule nested inside it.
      return [].filter.call(el.querySelectorAll(sel), function (n) {
        return n.closest('[data-rule]') === el; });
    };
    var hidden = own('input[type=hidden]')[0];
    if (!hidden) return;
    var mode = el.getAttribute('data-mode');
    var kind = el.getAttribute('data-kind');
    var era = el.getAttribute('data-era') || '';
    var opts = (el.getAttribute('data-options') || '').split('|').filter(Boolean);
    var label = own('.rule-v')[0];

    function inForce() { return hidden.value || (mode === 'season' ? era : ''); }
    function paint() {
      var v = inForce();
      el.classList.toggle('is-unset', !v);
      el.classList.toggle('custom', mode === 'season' && !!hidden.value);
      if (label) label.textContent = v || (mode === 'season' ? 'Not set in the era' : 'Not set');
      own('.sw').forEach(function (b) {
        b.setAttribute('aria-checked', v && v === opts[0] ? 'true' : 'false'); });
      own('.seg button').forEach(function (b) {
        b.setAttribute('aria-checked', b.getAttribute('data-v') === v ? 'true' : 'false'); });
      own('.scale input').forEach(function (r) {
        var i = opts.indexOf(v); r.value = i < 0 ? 0 : i;
        r.setAttribute('aria-valuetext', v || 'Not set'); });
      own('input.rule-num').forEach(function (n) {
        if (document.activeElement !== n) n.value = hidden.value; });
    }
    function set(v) {
      v = (v || '').trim();
      if (mode === 'season' && v === era) v = '';
      hidden.value = v;
      paint();
    }
    own('.sw').forEach(function (b) {
      b.addEventListener('click', function () {
        set(inForce() === opts[0] ? opts[1] : opts[0]); }); });
    own('.seg button').forEach(function (b) {
      b.addEventListener('click', function () { set(b.getAttribute('data-v')); }); });
    own('.scale input').forEach(function (r) {
      r.addEventListener('input', function () { set(opts[parseInt(r.value, 10)]); }); });
    own('input.rule-num').forEach(function (n) {
      n.addEventListener('input', function () { set(n.value); });
      n.addEventListener('blur', paint); });
    own('.rule-x').forEach(function (x) {
      x.addEventListener('click', function () { set(''); }); });
    paint();
  });
})();
/* ── Coming back to the row you left ─────────────────────────────
   A list marked [data-return-rows] remembers, whenever a link inside one
   of its rows (tr[data-id]) is followed, exactly where that row sat on
   the screen. Arriving back with ?row=<id> - which Back from a profile
   and Save on the edit form both do - puts the row in that same place
   again: in the page, and inside the panel the table scrolls in. It is
   placed by where the ROW was rather than by the old scroll offsets, so
   it still lands right when an edit has re-sorted the list around it.
   ?shine=1 lights the row for two seconds.

   Both parameters are then taken out of the address, so reloading the
   page does not do it all again. With nothing remembered - the tab was
   closed in between - the row is simply brought to the middle. */
(function () {
  var lists = document.querySelectorAll('[data-return-rows]');
  if (!lists.length) return;
  var KEY = 'ifma-return-row';
  var FRESH = 30 * 60 * 1000;

  lists.forEach(function (list) {
    list.addEventListener('click', function (e) {
      var a = e.target.closest('a[href]');
      var tr = a && a.closest('tr[data-id]');
      if (!tr || !list.contains(tr)) return;
      var body = tr.closest('.wbody');
      var top = tr.getBoundingClientRect().top;
      try {
        sessionStorage.setItem(KEY, JSON.stringify({
          path: location.pathname, id: tr.getAttribute('data-id'), top: top,
          inBody: body ? top - body.getBoundingClientRect().top : null,
          t: Date.now() }));
      } catch (err) {}
    });
  });

  var params = new URLSearchParams(location.search);
  var id = params.get('row');
  if (!id || !/^\d+$/.test(id)) return;
  var shine = params.get('shine') === '1';
  params.delete('row'); params.delete('shine');
  var rest = params.toString();
  try {
    history.replaceState(history.state, '',
      location.pathname + (rest ? '?' + rest : '') + location.hash);
  } catch (err) {}

  var ctx = null;
  try { ctx = JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (err) {}
  try { sessionStorage.removeItem(KEY); } catch (err) {}
  if (ctx && (ctx.id !== id || ctx.path !== location.pathname
              || Date.now() - ctx.t > FRESH)) ctx = null;

  var tr = document.querySelector('[data-return-rows] tr[data-id="' + id + '"]');
  if (!tr) return;       // filtered out by the edit, or deleted: nothing to find

  function place() {
    var body = tr.closest('.wbody');
    if (ctx) {
      if (body && ctx.inBody !== null) {
        body.scrollTop += (tr.getBoundingClientRect().top
                           - body.getBoundingClientRect().top) - ctx.inBody;
      }
      window.scrollBy(0, tr.getBoundingClientRect().top - ctx.top);
    } else {
      tr.scrollIntoView({ block: 'center' });
    }
    /* Near the end of a list that got shorter, the old place may not be
       reachable. Then at least the row is on screen. */
    var r = tr.getBoundingClientRect();
    var b = body && body.getBoundingClientRect();
    if (r.top < 0 || r.bottom > window.innerHeight
        || (b && (r.top < b.top || r.bottom > b.bottom))) {
      tr.scrollIntoView({ block: 'nearest' });
    }
    if (shine) {
      tr.style.setProperty('--row-w', tr.offsetWidth + 'px');
      [].forEach.call(tr.cells, function (td) {
        td.style.setProperty('--td-x', -td.offsetLeft + 'px');
      });
      tr.classList.add('row-shine');
      setTimeout(function () { tr.classList.remove('row-shine'); }, 2100);
    }
  }
  /* Rows measured before the web font arrives are the wrong height. */
  if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(place);
  else place();
})();
/* ── The season backdrop cycles its pictures ──────────────────────
   One picture at a time, crossfaded by the CSS transition on .on.
   A single picture never cycles: swapping an element for itself is
   a flash and nothing else. The timer stops while the tab is hidden,
   so coming back does not land mid-fade on a stale frame. */
(function () {
  var stage = document.querySelector('.sbg-shots');
  if (!stage) return;
  var shots = [].slice.call(stage.querySelectorAll('i'));
  if (shots.length < 2) return;
  var every = parseInt(stage.dataset.cycle, 10) || 9000;
  var at = 0, timer = null;
  function step() {
    shots[at].classList.remove('on');
    at = (at + 1) % shots.length;
    shots[at].classList.add('on');
  }
  function run()  { if (!timer) timer = setInterval(step, every); }
  function stop() { clearInterval(timer); timer = null; }
  document.addEventListener('visibilitychange', function () {
    document.hidden ? stop() : run();
  });
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) run();
})();
/* ── The penalty picker fills in its own points ───────────────────
   The catalogue says what an offence costs; the number stays editable
   because a one-off can differ from the tariff. Changing the offence
   overwrites the number — that is the whole point of choosing one —
   but only when the field still holds the previous offence's tariff or
   nothing at all, so a figure typed by hand is not thrown away. */
(function () {
  var picks = document.querySelectorAll('.pen-pick');
  if (!picks.length) return;
  picks.forEach(function (sel) {
    var box = document.querySelector(sel.dataset.pts);
    if (!box) return;
    function tariff(s) {
      var o = s.options[s.selectedIndex];
      return o && o.dataset.points ? o.dataset.points : '';
    }
    var was = tariff(sel);
    sel.addEventListener('change', function () {
      var now = tariff(sel);
      if (box.value === '' || box.value === was) box.value = now;
      was = now;
    });
  });
})();

/* The amber mark beside a figure one of the user's records disagrees
   with: its explanation, above it (below when there is no room), drawn on
   <body> so that a tile or a scrolling table cannot clip it. Hover or
   keyboard focus opens it; leaving, blurring or scrolling closes it. */
(function () {
  var tip = null, owner = null;
  function hide() { if (tip) { tip.remove(); } tip = null; owner = null; }
  function show(el) {
    if (owner === el) return;
    hide();
    tip = document.createElement('div');
    tip.className = 'rec-tip';
    tip.textContent = el.getAttribute('data-tip');
    document.body.appendChild(tip);
    owner = el;
    var r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
    var x = Math.min(Math.max(8, r.left + r.width / 2 - t.width / 2),
                     window.innerWidth - t.width - 8);
    var y = r.top - t.height - 9;
    if (y < 8) y = r.bottom + 9;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  }
  function mark(e) { return e.target.closest ? e.target.closest('.rec-flag') : null; }
  document.addEventListener('mouseover', function (e) { var m = mark(e); if (m) show(m); });
  document.addEventListener('mouseout', function (e) { if (mark(e)) hide(); });
  document.addEventListener('focusin', function (e) { var m = mark(e); if (m) show(m); });
  document.addEventListener('focusout', function (e) { if (mark(e)) hide(); });
  window.addEventListener('scroll', hide, true);
})();
