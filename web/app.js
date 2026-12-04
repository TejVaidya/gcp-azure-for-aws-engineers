(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var LABS_KEY = "aws2cloud.labs";

  /* ---------- theme ---------- */
  var themeBtn = $("#theme-btn");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
    });
  }

  /* ---------- mobile menu ---------- */
  var menuBtn = $("#menu-btn"), scrim = $("#scrim");
  function setMenu(open) {
    document.body.classList.toggle("menu-open", open);
    if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
    if (scrim) scrim.hidden = !open;
  }
  if (menuBtn) menuBtn.addEventListener("click", function () { setMenu(!document.body.classList.contains("menu-open")); });
  if (scrim) scrim.addEventListener("click", function () { setMenu(false); });
  $$("#sidebar a").forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });

  /* ---------- search ---------- */
  var dlg = $("#search-dialog"), input = $("#search-input"), list = $("#search-results");
  var index = null, loading = null, active = -1, shown = [];

  function loadIndex() {
    if (index) return Promise.resolve(index);
    if (!loading) loading = fetch("assets/search.json").then(function (r) { return r.json(); }).then(function (j) { index = j; return j; });
    return loading;
  }
  function tokens(q) { return q.toLowerCase().split(/[^a-z0-9\.\-\/+]+/).filter(function (t) { return t.length > 1; }); }
  function escRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function mark(text, toks) {
    var frag = document.createDocumentFragment();
    if (!toks.length) { frag.appendChild(document.createTextNode(text)); return frag; }
    var re = new RegExp("(" + toks.map(escRe).join("|") + ")", "ig");
    text.split(re).forEach(function (part, i) {
      if (i % 2) { var m = document.createElement("mark"); m.textContent = part; frag.appendChild(m); }
      else if (part) frag.appendChild(document.createTextNode(part));
    });
    return frag;
  }
  function snippet(t, toks) {
    var low = t.toLowerCase(), pos = -1;
    for (var i = 0; i < toks.length && pos < 0; i++) pos = low.indexOf(toks[i]);
    var start = Math.max(0, pos - 50);
    return (start ? "…" : "") + t.slice(start, start + 150) + (start + 150 < t.length ? "…" : "");
  }
  function search(q) {
    var toks = tokens(q);
    if (!toks.length || !index) return [];
    var res = [];
    index.forEach(function (e) {
      var h = e.h.toLowerCase(), t = e.t.toLowerCase(), score = 0, all = true;
      toks.forEach(function (tok) {
        var inH = h.indexOf(tok) > -1, inT = t.indexOf(tok) > -1;
        if (!inH && !inT) all = false;
        if (inH) score += 8;
        if (inT) score += 2 + Math.min(5, t.split(tok).length - 1);
      });
      if (all) res.push({ e: e, s: score + (h.indexOf(toks.join(" ")) > -1 ? 10 : 0) });
    });
    res.sort(function (a, b) { return b.s - a.s; });
    return res.slice(0, 12).map(function (r) { return r.e; });
  }
  function render(q) {
    var toks = tokens(q);
    shown = search(q); active = shown.length ? 0 : -1;
    list.textContent = "";
    if (!q.trim()) return;
    if (!shown.length) {
      var li = document.createElement("li"); li.className = "none";
      li.textContent = "No matches for “" + q.trim() + "”. Try a service name such as Pub/Sub or Key Vault.";
      list.appendChild(li); return;
    }
    shown.forEach(function (e, i) {
      var li = document.createElement("li"), a = document.createElement("a");
      a.href = e.u; a.setAttribute("role", "option"); a.setAttribute("aria-selected", String(i === 0));
      var d = document.createElement("span"); d.className = "sr-d"; d.textContent = e.d;
      var h = document.createElement("span"); h.className = "sr-h"; h.appendChild(mark(e.h, toks));
      var t = document.createElement("span"); t.className = "sr-t"; t.appendChild(mark(snippet(e.t, toks), toks));
      a.appendChild(d); a.appendChild(document.createElement("br")); a.appendChild(h); a.appendChild(t);
      li.appendChild(a); list.appendChild(li);
    });
  }
  function move(delta) {
    var links = $$("a", list); if (!links.length) return;
    active = (active + delta + links.length) % links.length;
    links.forEach(function (a, i) { a.setAttribute("aria-selected", String(i === active)); });
    links[active].scrollIntoView({ block: "nearest" });
  }
  function openSearch() {
    if (!dlg || typeof dlg.showModal !== "function") return;
    setMenu(false);
    if (!dlg.open) dlg.showModal();
    input.focus(); input.select();
    loadIndex().then(function () { render(input.value); });
  }
  if (dlg) {
    ["#search-btn", "#search-btn-top"].forEach(function (s) { var b = $(s); if (b) b.addEventListener("click", openSearch); });
    input.addEventListener("input", function () { loadIndex().then(function () { render(input.value); }); });
    input.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown") { ev.preventDefault(); move(1); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); move(-1); }
      else if (ev.key === "Enter") { ev.preventDefault(); var l = $$("a", list)[active]; if (l) location.href = l.getAttribute("href"); }
    });
    dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });
    list.addEventListener("click", function () { dlg.close(); });
  }
  document.addEventListener("keydown", function (ev) {
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "k") { ev.preventDefault(); openSearch(); }
    else if (ev.key === "/" && !/^(INPUT|TEXTAREA)$/.test((document.activeElement || {}).tagName || "")) {
      var q = $("#q"); if (q) { ev.preventDefault(); q.focus(); } else { ev.preventDefault(); openSearch(); }
    }
  });
  var kbd = $(".search-btn kbd");
  if (kbd && /Mac|iPhone|iPad/.test(navigator.platform)) kbd.textContent = "⌘ K";

  /* ---------- translator (home) ---------- */
  var q = $("#q"), rowsEl = $("#tr-rows"), metaEl = $("#tr-meta"), dataEl = $("#mapping-data");
  if (q && rowsEl && dataEl) {
    var data = JSON.parse(dataEl.textContent);
    var DEFAULT_META = metaEl.textContent;
    var featuredHTML = rowsEl.innerHTML;
    function cell(cls, label, text) {
      var d = document.createElement("div"); d.className = "cell " + cls;
      var s = document.createElement("span"); s.className = "cl"; s.textContent = label;
      d.appendChild(s); d.appendChild(document.createTextNode(text)); return d;
    }
    function rowEl(r) {
      var el = document.createElement("div"); el.className = "row"; el.setAttribute("role", "listitem");
      el.appendChild(cell("aws", "AWS", r.aws)); el.appendChild(cell("gcp", "GCP", r.gcp)); el.appendChild(cell("azure", "Azure", r.azure));
      var c = document.createElement("p"); c.className = "cat"; c.textContent = r.cat; el.appendChild(c);
      if (r.note) { var n = document.createElement("p"); n.className = "note"; n.textContent = r.note; el.appendChild(n); }
      return el;
    }
    function run() {
      var toks = tokens(q.value);
      if (!toks.length) { rowsEl.innerHTML = featuredHTML; metaEl.textContent = DEFAULT_META; return; }
      var res = [];
      data.forEach(function (r) {
        var names = (r.aws + " " + r.gcp + " " + r.azure).toLowerCase(), rest = (r.note + " " + r.cat).toLowerCase(), s = 0, ok = true;
        toks.forEach(function (t) {
          if (r.aws.toLowerCase().indexOf(t) === 0) s += 12;
          if (names.indexOf(t) > -1) s += 6; else if (rest.indexOf(t) > -1) s += 1; else ok = false;
        });
        if (ok) res.push({ r: r, s: s });
      });
      res.sort(function (a, b) { return b.s - a.s; });
      rowsEl.textContent = "";
      if (!res.length) {
        var e = document.createElement("p"); e.className = "empty";
        e.textContent = "No service matches “" + q.value.trim() + "”. Try the AWS name, or a product such as BigQuery or Event Hubs.";
        rowsEl.appendChild(e); metaEl.textContent = "0 matches";
      } else {
        res.slice(0, 40).forEach(function (x) { rowsEl.appendChild(rowEl(x.r)); });
        metaEl.textContent = res.length + (res.length === 1 ? " match" : " matches") + (res.length > 40 ? ", showing the first 40" : "");
      }
    }
    q.addEventListener("input", run);
  }

  /* ---------- labs + progress ---------- */
  function totalLabs() { var n = 0; $$("#weeks li").forEach(function (li) { var l = li.dataset.labs; if (l) n += l.split(",").length; }); return n; }
  function updateProgress() {
    var done = store.get(LABS_KEY, []);
    var weeks = $$("#weeks li");
    weeks.forEach(function (li) {
      var labs = li.dataset.labs ? li.dataset.labs.split(",") : [];
      if (!labs.length) return;
      var n = labs.filter(function (l) { return done.indexOf(l) > -1; }).length;
      var p = $(".wp", li); if (p) p.textContent = n + " of " + labs.length + " labs";
      li.classList.toggle("done", n === labs.length);
    });
    var mini = $("#progress-mini");
    if (mini) {
      var total = totalLabs() || window.__labTotal || 0;
      if (total) {
        var n = Math.min(done.length, total);
        mini.hidden = false; mini.textContent = "";
        var t = document.createElement("div"); t.textContent = "Labs finished: " + n + " of " + total;
        var bar = document.createElement("div"); bar.className = "bar"; var b = document.createElement("b"); b.style.width = (100 * n / total) + "%"; bar.appendChild(b);
        mini.appendChild(t); mini.appendChild(bar);
      }
    }
  }
  var weeksList = $("#weeks");
  if (weeksList) { window.__labTotal = totalLabs(); try { sessionStorage.setItem("labTotal", String(window.__labTotal)); } catch (e) {} }
  else { try { window.__labTotal = parseInt(sessionStorage.getItem("labTotal") || "0", 10); } catch (e) {} }

  var prose = $(".prose");
  if (prose && /study-plan-and-labs/.test(location.pathname)) {
    var count = 0;
    $$("li", prose).forEach(function (li) {
      var m = /^(Lab \d[A-Z])\b/.exec(li.textContent.trim());
      if (!m) return;
      count++;
      var id = m[1], box = document.createElement("input"), wrap = document.createElement("div");
      box.type = "checkbox"; box.setAttribute("aria-label", "Mark " + id + " as done");
      while (li.firstChild) wrap.appendChild(li.firstChild);
      li.className = "lab"; li.appendChild(box); li.appendChild(wrap);
      var done = store.get(LABS_KEY, []);
      box.checked = done.indexOf(id) > -1; li.classList.toggle("done", box.checked);
      box.addEventListener("change", function () {
        var cur = store.get(LABS_KEY, []), i = cur.indexOf(id);
        if (box.checked && i < 0) cur.push(id); else if (!box.checked && i > -1) cur.splice(i, 1);
        store.set(LABS_KEY, cur); li.classList.toggle("done", box.checked); updateProgress();
      });
    });
    window.__labTotal = count;
    try { sessionStorage.setItem("labTotal", String(count)); } catch (e) {}
  }
  updateProgress();

  /* ---------- code copy ---------- */
  $$(".prose .hl, .prose > pre").forEach(function (block) {
    var wrap = document.createElement("div"); wrap.className = "codewrap";
    block.parentNode.insertBefore(wrap, block); wrap.appendChild(block);
    var btn = document.createElement("button"); btn.className = "copy"; btn.type = "button"; btn.textContent = "Copy";
    btn.addEventListener("click", function () {
      var pre = $("pre", block) || block;
      var done = function () { btn.textContent = "Copied"; setTimeout(function () { btn.textContent = "Copy"; }, 1400); };
      if (navigator.clipboard) navigator.clipboard.writeText(pre.innerText).then(done, function () { btn.textContent = "Press Ctrl C"; });
      else btn.textContent = "Press Ctrl C";
    });
    wrap.appendChild(btn);
  });

  /* ---------- toc scrollspy ---------- */
  var tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var heads = $$(".prose h2[id], .prose h3[id]");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          tocLinks.forEach(function (a) { a.classList.remove("active"); });
          var a = map[en.target.id]; if (a) a.classList.add("active");
        }
      });
    }, { rootMargin: "-10% 0px -80% 0px" });
    heads.forEach(function (h) { io.observe(h); });
  }
})();
