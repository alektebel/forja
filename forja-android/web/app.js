/* Forja for Android.
   Home -> Challenges -> Course -> Problem -> Editor -> Results -> Code review.
   Course data is the published site's state.json and workspaces/<slug>.json.
   Learner code, runs and progress live in localStorage on the phone; the code
   runs in a Pyodide worker, the same checker the web workspace uses. */
(() => {
  "use strict";

  const SITE = "https://diegoatencia.dev/forja/";
  const $app = document.getElementById("app");

  /* ---------------------------------------------------------- storage */
  const store = {
    get(key, fallback) {
      try { const v = localStorage.getItem("forja:" + key); return v == null ? fallback : JSON.parse(v); }
      catch { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem("forja:" + key, JSON.stringify(value)); return true; }
      catch { return false; }
    },
    del(key) { try { localStorage.removeItem("forja:" + key); } catch { /* ignore */ } },
  };

  let STATE = null;          // state.json
  let CATALOG = [];          // flattened courses
  const WS = new Map();      // slug -> workspace json
  let PROG = store.get("progress", {});   // slug -> { passed:{n:iso}, runs:{n:[run]}, last:n, at:iso }
  let PREFS = store.get("prefs", { name: "", vim: false });
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  PREFS.codePx = clamp(+PREFS.codePx || 13, 9, 24);   // editor + code review font size
  PREFS.textScale = clamp(+PREFS.textScale || 1, 0.8, 1.6); // reading screens
  const applyZoom = () => {
    const r = document.documentElement.style;
    r.setProperty("--code-px", PREFS.codePx + "px");
    r.setProperty("--rs", String(PREFS.textScale));
  };
  applyZoom();

  const saveProg = () => { if (!store.set("progress", PROG)) toast("Could not save progress — storage is full"); };
  const savePrefs = () => { if (!store.set("prefs", PREFS)) toast("Could not save settings — storage is full"); };
  const courseProg = (slug) => (PROG[slug] ||= { passed: {}, runs: {}, last: 1, at: null });

  /* ---------------------------------------------------------- helpers */
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  /* Inline `code` spans in prose, everything else escaped. */
  const prose = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>");
  const pad2 = (n) => String(n).padStart(2, "0");
  const dayStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const today = () => dayStr(new Date());
  const ago = (iso) => {
    if (!iso) return "";
    const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
    if (s < 60) return "just now";
    if (s < 3600) return `${Math.round(s / 60)} min ago`;
    if (s < 86400) return `${Math.round(s / 3600)} h ago`;
    return `${Math.round(s / 86400)} d ago`;
  };
  const hash7 = (text) => {
    let h = 0x811c9dc5;
    for (let i = 0; i < text.length; i += 1) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193); }
    return (h >>> 0).toString(16).padStart(8, "0").slice(0, 7);
  };
  const initials = () => {
    const parts = (PREFS.name || "").trim().split(/\s+/).filter(Boolean);
    if (!parts.length) return "·";
    return (parts[0][0] + (parts[1]?.[0] || "")).toUpperCase();
  };
  let toastTimer = 0;
  function toast(msg) {
    document.querySelector(".toast")?.remove();
    const el = document.createElement("div");
    el.className = "toast"; el.textContent = msg;
    document.body.appendChild(el);
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.remove(), 2600);
  }

  const ICON = {
    back: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#E8EAEB" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>',
    close: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#E8EAEB" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    chev: (c = "#6B747C", s = 18) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg>`,
    search: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
  };
  const NAV = [
    ["home", "Home", "M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z"],
    ["challenges", "Challenges", "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"],
    ["tree", "Tree", "M12 3v6M12 9l-6 6M12 9l6 6M6 15v4M18 15v4M12 9v10"],
    ["profile", "Profile", "M12 12a4 4 0 100-8 4 4 0 000 8zM4 21a8 8 0 0116 0"],
  ];
  const nav = (active) => `<nav class="nav">${NAV.map(([id, label, d]) => {
    const on = id === active; const c = on ? "#54d1a4" : "#9AA3AB";
    return `<button type="button" class="${on ? "on" : ""}" data-tab="${id}"><span class="pillicon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg></span><span>${label}</span></button>`;
  }).join("")}</nav>`;

  /* ---------------------------------------------------------- data */
  // Course data (state.json is ~0.7 MB, every workspace is large) lives in the Cache
  // Storage API so it never competes with learner code and progress for localStorage.
  const dataReq = (key) => new Request("/__forja_data/" + encodeURIComponent(key));
  async function cacheGet(key) {
    try { const r = await (await caches.open("forja-data")).match(dataReq(key)); return r ? await r.json() : null; }
    catch { return null; }
  }
  async function cachePut(key, data) {
    try {
      await (await caches.open("forja-data")).put(dataReq(key), new Response(JSON.stringify(data), { headers: { "content-type": "application/json" } }));
    } catch { /* quota or unsupported: the network copy is still used */ }
  }
  function migrateCache() {
    try {
      for (const k of Object.keys(localStorage)) if (k === "forja:state" || k.startsWith("forja:ws:")) localStorage.removeItem(k);
    } catch { /* ignore */ }
  }
  async function fetchJSON(path, cacheKey) {
    try {
      const res = await fetch(SITE + path, { cache: "no-cache" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (cacheKey) cachePut(cacheKey, data);
      return data;
    } catch (err) {
      const cached = cacheKey ? await cacheGet(cacheKey) : null;
      if (cached) return cached;
      throw err;
    }
  }

  function buildCatalog(state) {
    const showcase = new Map((state.showcase?.track || []).map((t) => [t.slug, t]));
    const ws = new Set(state.workspaces || []);
    const out = [];
    const seen = new Set();
    for (const phase of state.phases || []) {
      for (const it of phase.items || []) {
        if (!it.course || seen.has(it.course)) continue;
        seen.add(it.course);
        const sc = showcase.get(it.course);
        out.push({
          id: it.id, slug: it.course, phase: phase.title, phaseCode: phase.code,
          title: sc?.headline || it.title, label: it.title,
          blurb: sc?.description || sc?.blurb || "", why: it.why || "",
          logo: it.logo_url || (it.logo ? `logos/${it.logo}.svg` : "logos/forja.svg"),
          stages: it.stages || [], prereq: it.prereq || [], command: it.command || `forja test ${it.course}`,
          runnable: ws.has(it.course) && (it.stages || []).length > 0,
          showcase: !!sc,
        });
      }
    }
    return out;
  }
  const course = (slug) => CATALOG.find((c) => c.slug === slug);
  const byId = (id) => CATALOG.find((c) => c.id === id);
  const passedCount = (c) => Object.keys(PROG[c.slug]?.passed || {}).length;
  const started = (c) => !!PROG[c.slug]?.at;
  const nextStage = (c) => {
    const p = PROG[c.slug]?.passed || {};
    const s = c.stages.find((st) => !p[st.id]);
    return s ? s.id : c.stages.length;
  };
  const lastRun = (slug, n) => { const r = PROG[slug]?.runs?.[n]; return r?.length ? r[r.length - 1] : null; };

  async function workspace(slug) {
    if (WS.has(slug)) return WS.get(slug);
    const data = await fetchJSON(`workspaces/${slug}.json`, `ws:${slug}`);
    WS.set(slug, data);
    return data;
  }
  const codeKey = (slug, file) => `code:${slug}:${file}`;
  const fileText = (slug, ws, file) => store.get(codeKey(slug, file), null) ?? ws.files[file] ?? "";

  /* ---------------------------------------------------------- python worker */
  let worker = null; let seq = 0; const pending = new Map(); let pyReady = false;
  const killWorker = (detail) => {
    try { worker?.terminate(); } catch { /* ignore */ }
    worker = null; pyReady = false;
    for (const done of pending.values()) done({ status: "ERROR", detail });
    pending.clear();
  };
  function pyRun(payload) {
    if (!worker) {
      worker = new Worker("py-worker.mjs", { type: "module" });
      worker.onmessage = ({ data }) => { pyReady = true; pending.get(data.id)?.(data); pending.delete(data.id); };
      worker.onerror = (e) => killWorker(e.message || "Python worker failed to start (offline?)");
    }
    const id = ++seq;
    const limit = pyReady ? 30000 : 120000;
    return new Promise((resolve) => {
      const timer = setTimeout(() => killWorker("timed out"), limit);
      pending.set(id, (r) => { clearTimeout(timer); resolve(r); });
      worker.postMessage({ id, ...payload });
    });
  }
  // One check at a time: the worker keeps per-run globals, so runs must not overlap.
  let pyQueue = Promise.resolve();
  function py(payload) {
    const p = pyQueue.then(() => pyRun(payload));
    pyQueue = p.catch(() => {});
    return p;
  }
  function filesFor(slug, ws) {
    const files = { ...ws.files };
    for (const f of ws.editable || []) files[f] = fileText(slug, ws, f);
    return files;
  }
  const caseFromStage = (n, title, r) => ({
    id: `stage-${n}`, label: `Stage ${pad2(n)} · ${title}`,
    status: r.status === "PASS" ? "passed" : r.status === "ERROR" ? "error" : "failed",
    error: r.status === "PASS" ? "" : `${r.status}: ${r.detail || ""}${r.check?.expression ? `\n${r.check.expression}` : ""}`,
    line: r.line || 0, file: r.file || "",
  });

  /* Submit: the current stage's cases, then every earlier stage as a regression. */
  async function submit(c, n, onProgress) {
    const ws = await workspace(c.slug);
    const files = filesFor(c.slug, ws);
    const st = c.stages.find((s) => s.id === n);
    const t0 = performance.now();
    onProgress?.("Loading Python…");
    const mine = await py({ files, stage: n, mode: "tests", course: c.slug, entry: ws.entry, label: st.title, input: st.predict || "" });
    let cases = (mine.cases || [caseFromStage(n, st.title, mine)]).map((k) => ({ ...k, own: true }));
    const earlier = c.stages.filter((s) => s.id < n);
    for (const [i, s] of earlier.entries()) {
      onProgress?.(`Regression ${i + 1} / ${earlier.length}`);
      const r = await py({ files, stage: s.id, mode: "stage", course: c.slug, entry: ws.entry });
      cases.push(caseFromStage(s.id, s.title, r));
    }
    const ms = Math.round(performance.now() - t0);
    const own = cases.filter((k) => k.own);
    const run = {
      at: new Date().toISOString(), stage: n, ms, file: st.file,
      sha: hash7(JSON.stringify((ws.editable || []).map((f) => files[f]))),
      cases, passed: cases.filter((k) => k.status === "passed").length, total: cases.length,
      stagePassed: own.length > 0 && own.every((k) => k.status === "passed"),
    };
    const p = courseProg(c.slug);
    const before = new Set(Object.keys(p.passed));
    (p.runs[n] ||= []).push(run);
    if (p.runs[n].length > 20) p.runs[n].splice(0, p.runs[n].length - 20);
    if (run.stagePassed && !p.passed[n]) p.passed[n] = run.at;
    for (const k of cases) {
      const m = /^stage-(\d+)$/.exec(k.id);
      if (m && k.status === "passed" && !p.passed[+m[1]]) p.passed[+m[1]] = run.at;
    }
    p.last = n; p.at = run.at;
    const days = new Set(store.get("days", [])); days.add(today()); store.set("days", [...days].slice(-400));
    store.set("lastPush", { slug: c.slug, stage: n });
    saveProg();
    streakTick();
    announce(c, Object.keys(p.passed).filter((k) => !before.has(k)).map(Number).sort((a, b) => a - b));
    syncNative();
    return run;
  }

  /* ---------------------------------------------------------- native notifications */
  const MILESTONES = new Set([3, 7, 14, 30, 50, 100, 150, 200, 250, 300, 365]);
  const NATIVE = () => window.ForjaNative;
  // Called on every submit: the first submit of a day extends the streak, which can hit a milestone.
  function streakTick() {
    const N = NATIVE(); const t = today();
    if (!N || store.get("streakNotified", "") === t) return;
    store.set("streakNotified", t);
    const k = streak();
    if (PREFS.streakReminder === false || k < 1 || !(MILESTONES.has(k) || (k > 365 && k % 100 === 0))) return;
    try { N.notifyStreak(`🔥 ${k} day streak`, "You have practised every day. Keep it going.", reminderTarget()?.route || ""); } catch { /* best effort */ }
  }
  function announce(c, newly) {
    const N = NATIVE();
    if (!N || !newly.length || PREFS.notify === false) return;
    try {
      const done = passedCount(c) >= c.stages.length;
      const nxt = c.stages.find((s) => s.id === nextStage(c));
      const t = today(); let tag = "";
      if (store.get("streakTagged", "") !== t) {            // first passing run of the day
        store.set("streakTagged", t);
        const k = streak();
        if (k >= 1) tag = ` · 🔥 ${k} day streak`;
      }
      const nextTxt = nxt && !done ? ` — next: Stage ${pad2(nxt.id)} · ${nxt.title}` : "";
      const route = done || !nxt ? `course:${c.slug}` : `problem:${c.slug}:${nxt.id}`;
      let title; let body;
      if (done) { title = "Course complete 🎉" + tag; body = c.title; }
      else if (newly.length === 1) {
        const st = c.stages.find((s) => s.id === newly[0]);
        title = `Stage ${pad2(newly[0])} cleared` + tag; body = `${c.title} · ${st?.title || ""}${nextTxt}`;
      } else { title = `${newly.length} stages cleared in ${c.title}` + tag; body = `${c.title}${nextTxt}`; }
      N.notify(title, body, route);
    } catch { /* notifications are best effort */ }
  }
  // Where the evening reminder should land: the course last worked on, at its next stage.
  function reminderTarget() {
    const lp = store.get("lastPush", null);
    let c = lp && course(lp.slug);
    if (!c || passedCount(c) >= c.stages.length) c = CATALOG.find((x) => started(x) && x.stages.length && passedCount(x) < x.stages.length);
    if (!c) return null;
    const n = nextStage(c); const st = c.stages.find((s) => s.id === n);
    return st ? { route: `problem:${c.slug}:${n}`, label: `Stage ${pad2(n)} · ${st.title}` } : null;
  }
  function syncNative() {
    const N = NATIVE();
    if (!N || !N.syncStreak) return;
    try {
      const days = [...store.get("days", [])].sort(); const tg = reminderTarget();
      N.syncStreak(streak(), days[days.length - 1] || "", tg?.route || "", tg?.label || "");
      N.setStreakReminder(PREFS.streakReminder !== false, +PREFS.reminderHour || 20);
    } catch { /* ignore */ }
  }

  function streak() {
    const days = new Set(store.get("days", []));
    let n = 0; const d = new Date();
    if (!days.has(today())) d.setDate(d.getDate() - 1);
    while (days.has(dayStr(d))) { n += 1; d.setDate(d.getDate() - 1); }
    return n;
  }

  /* ---------------------------------------------------------- router */
  const stack = [{ name: "home" }];
  const ui = {};             // per-screen transient UI state
  const top = () => stack[stack.length - 1];
  function go(name, params = {}) { teardown(); stack.push({ name, ...params }); render(); }
  function replace(name, params = {}) { teardown(); stack[stack.length - 1] = { name, ...params }; render(); }
  function tab(name) { teardown(); stack.length = 0; stack.push({ name }); render(); }
  function back() {
    if (document.querySelector(".scrim")) { closeSheet(); return true; }
    if (stack.length > 1) { teardown(); stack.pop(); render(); return true; }
    if (top().name !== "home") { tab("home"); return true; }
    return false;
  }
  window.forjaBack = back;

  /* Deep links from notifications: "course:<slug>" or "problem:<slug>:<n>". */
  let pendingRoute = null;
  function openRoute(route) {
    const [kind, slug, n] = String(route).split(":");
    const c = slug && course(slug); if (!c) return;
    teardown(); stack.length = 0; stack.push({ name: "home" });
    if (kind === "course") stack.push({ name: "course", slug });
    else if (kind === "problem" && c.stages.some((x) => x.id === +n)) stack.push({ name: "course", slug }, { name: "problem", slug, n: +n });
    else stack.push({ name: "course", slug });
    render();
  }
  window.forjaNotifyPermission = (ok) => { ui.notifyOff = !ok; if (top().name === "profile") render(); };
  window.forjaOpen = (route) => { pendingRoute = route; if (CATALOG.length) { const r = pendingRoute; pendingRoute = null; openRoute(r); } };

  let editor = null;
  function teardown() {
    const sc = $app.querySelector(".scroll"); if (sc && top()) top().sy = sc.scrollTop;
    if (editor) { flushSave(); editor = null; } closeSheet();
  }

  let lastRoute = null;
  function render() {
    const r = top();
    const fn = SCREENS[r.name] || SCREENS.home;
    const prev = lastRoute === r ? $app.querySelector(".scroll")?.scrollTop || 0 : r.sy || 0;
    const html = fn(r);
    if (html != null) $app.innerHTML = html;
    lastRoute = r;
    $app.querySelector(".scroll")?.scrollTo?.(0, prev);
    after[r.name]?.(r);
  }

  $app.addEventListener("click", (e) => {
    const t = e.target.closest("[data-act],[data-tab]");
    if (!t) return;
    if (t.dataset.tab) { tab(t.dataset.tab); return; }
    const fn = ACTS[t.dataset.act];
    if (fn) fn(t.dataset, t, e);
  });

  /* ---------------------------------------------------------- screens */
  const SCREENS = {};
  const after = {};
  const ACTS = {
    back: () => back(),
    course: (d) => go("course", { slug: d.slug }),
    problem: (d) => go("problem", { slug: d.slug, n: +d.n }),
    editor: (d) => go("editor", { slug: d.slug, n: +d.n }),
    results: (d) => go("results", { slug: d.slug, n: +d.n }),
    review: (d) => go("review", { slug: d.slug, n: +d.n }),
  };

  /* 1a Home */
  SCREENS.home = () => {
    const touched = CATALOG.filter(started).sort((a, b) => (PROG[b.slug].at > PROG[a.slug].at ? 1 : -1));
    const nextSlug = STATE.showcase?.next?.slug || STATE.next?.slug;
    const cont = touched[0] || course(nextSlug) || CATALOG.find((c) => c.runnable);
    const s = streak();
    let html = `<div class="screen"><div class="topbar home">
      <img src="logos/forja.svg" width="28" height="28" alt="">
      <span class="brand">forja</span>
      <span class="streak">${s} day streak</span>
      <button type="button" class="avatar" data-tab="profile" aria-label="Profile">${esc(initials())}</button>
    </div><div class="scroll"><div class="pad">`;

    if (cont) {
      const n = nextStage(cont); const st = cont.stages.find((x) => x.id === n) || {};
      const done = passedCount(cont); const total = cont.stages.length;
      const run = lastRun(cont.slug, n);
      html += `<div class="card">
        <div style="display:flex;gap:14px;align-items:center">
          <img class="logo" src="${esc(cont.logo)}" width="56" height="56" alt="">
          <div class="grow"><span class="eyebrow">${started(cont) ? "Continue" : "Start here"}</span>
          <h2 class="serif h2">${esc(cont.title)}</h2></div>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px">
          <div class="row-between" style="font-size:13px;line-height:1.4"><span style="font-weight:500;min-width:0">Stage ${pad2(n)} · ${esc(st.title)}</span><span class="mono" style="color:var(--green);font-weight:600;flex:none">${done} / ${total}</span></div>
          <div class="bar"><i style="width:${total ? (done / total) * 100 : 0}%"></i></div>
          <span class="mono" style="font-size:12px;color:var(--muted)">${run ? `${run.passed}/${run.total} tests passing` : "not run yet"}</span>
        </div>
        <button type="button" class="btn primary" data-act="problem" data-slug="${esc(cont.slug)}" data-n="${esc(n)}">${started(cont) ? "Continue" : "Start"}</button>
      </div>`;
    }

    // Today's stage: rotates daily through the other runnable courses.
    const pool = CATALOG.filter((c) => c.runnable && c !== cont && nextStage(c) && !(c.stages.length && passedCount(c) >= c.stages.length));
    const pick = pool.length ? pool[Math.floor(Date.now() / 86400000) % pool.length] : null;
    if (pick) {
      const n = nextStage(pick); const st = pick.stages.find((x) => x.id === n) || {};
      const runToday = store.get("days", []).includes(today());
      html += `<div class="section"><h3 class="eyebrow">Today's stage</h3>
        <button type="button" class="card sm amber" style="text-align:left;width:100%" data-act="problem" data-slug="${esc(pick.slug)}" data-n="${esc(n)}">
          <img class="logo" src="${esc(pick.logo)}" width="44" height="44" alt="">
          <div class="grow"><span class="t14">${esc(st.title)}</span><span class="sub">${esc(pick.label)} · Stage ${pad2(n)}</span></div>
          <span class="mono" style="font-size:11px;color:var(--amber)">${runToday ? "streak kept" : "+1 day"}</span>
        </button></div>`;
    }

    const others = touched.slice(1, 4);
    if (others.length) {
      html += `<div class="section"><h3 class="eyebrow">Also in progress</h3>${others.map((c) => {
        const d = passedCount(c); const t = c.stages.length;
        return `<button type="button" class="card sm" style="text-align:left;width:100%" data-act="course" data-slug="${esc(c.slug)}">
          <img class="logo" src="${esc(c.logo)}" width="44" height="44" alt="">
          <div class="grow" style="gap:8px"><div class="row-between" style="gap:8px"><span class="t14">${esc(c.title)}</span><span class="meta" style="color:var(--muted)">${d} / ${t}</span></div>
          <div class="bar thin"><i style="width:${t ? (d / t) * 100 : 0}%"></i></div></div></button>`;
      }).join("")}</div>`;
    }

    const lp = store.get("lastPush", null);
    const lc = lp && course(lp.slug); const lr = lc && lastRun(lp.slug, lp.stage);
    if (lr) {
      const fails = lr.total - lr.passed;
      html += `<div class="section"><h3 class="eyebrow">Last push</h3>
        <div class="card sm"><div class="grow"><span class="t14">${fails ? `${fails} thing${fails === 1 ? "" : "s"} to fix` : "All tests passing"}</span>
        <span class="meta">${lr.sha} · ${esc(lr.file)} · ${ago(lr.at)}</span></div>
        <button type="button" class="btn-sm" data-act="review" data-slug="${esc(lc.slug)}" data-n="${esc(lp.stage)}">▶ Review</button></div></div>`;
    }
    html += `</div></div>${nav("home")}</div>`;
    return html;
  };

  /* 1b Challenges */
  SCREENS.challenges = () => {
    ui.filter ||= "All"; ui.q ??= "";
    const phases = [...new Set(CATALOG.map((c) => c.phase))];
    const filters = ["All", "In progress", ...phases];
    return `<div class="screen"><div style="flex:none;padding:14px 16px 12px;display:flex;flex-direction:column;gap:14px">
      <h1 class="serif h1">Challenges</h1>
      <label class="search">${ICON.search}<input id="q" type="search" placeholder="Search ${CATALOG.length} courses" value="${esc(ui.q)}" autocomplete="off"></label>
      <div class="chips">${filters.map((f) => `<button type="button" class="chip${f === ui.filter ? " on" : ""}" data-act="filter" data-f="${esc(f)}">${esc(f)}</button>`).join("")}</div>
    </div><div class="scroll" style="padding:0 16px 16px" id="catalog">${catalogRows()}</div>${nav("challenges")}</div>`;
  };
  function catalogRows() {
    const q = ui.q.trim().toLowerCase();
    const rows = CATALOG.filter((c) =>
      (ui.filter === "All" || (ui.filter === "In progress" ? started(c) : c.phase === ui.filter))
      && (!q || `${c.title} ${c.label} ${c.phase} ${c.slug}`.toLowerCase().includes(q)));
    if (!rows.length) return `<p class="empty">No courses match.</p>`;
    return rows.map((c) => {
      const d = passedCount(c); const n = c.stages.length;
      const label = !c.runnable ? `${c.phase} · coming soon`
        : started(c) ? `${d} / ${n} stages · In progress` : `${c.phase} · ${n} stages`;
      return `<button type="button" class="list-row" data-act="course" data-slug="${esc(c.slug)}">
        <img class="logo" src="${esc(c.logo)}" alt="" width="44" height="44" style="opacity:${c.runnable ? 1 : .45}">
        <div class="grow"><span class="ttl">${esc(c.title)}</span><span style="font-size:12px;color:${started(c) ? "var(--green)" : "var(--faint)"}">${esc(label)}</span></div>
        ${ICON.chev()}</button>`;
    }).join("");
  }
  ACTS.filter = (d) => { ui.filter = d.f; render(); };
  after.challenges = () => {
    const input = document.getElementById("q");
    input.addEventListener("input", () => { ui.q = input.value; document.getElementById("catalog").innerHTML = catalogRows(); });
  };

  /* 1c Course */
  SCREENS.course = (r) => {
    const c = course(r.slug); if (!c) return SCREENS.home();
    ui.ctab ||= {}; const ctab = ui.ctab[c.slug] || "Stages";
    const done = passedCount(c); const total = c.stages.length; const cur = nextStage(c);
    const p = PROG[c.slug]?.passed || {};
    let body;
    if (ctab === "Stages") {
      body = !c.runnable
        ? `<p class="empty">This course has no browser workspace yet. Run it on a computer with <code>${esc(c.command)}</code>.</p>`
        : `<ol class="stages">${c.stages.map((s) => {
          const pass = !!p[s.id]; const isCur = !pass && s.id === cur;
          const run = lastRun(c.slug, s.id);
          const cls = pass ? "pass" : isCur ? "cur" : "open";
          const meta = pass ? "passed" : run ? `${run.passed}/${run.total} tests` : `${s.file} · ready`;
          return `<li><button type="button" class="stage ${cls}" data-act="problem" data-slug="${esc(c.slug)}" data-n="${esc(s.id)}">
            <span class="dot">${pass ? "✓" : isCur ? "●" : ""}</span>
            <span style="display:flex;flex-direction:column;gap:1px;min-width:0"><span class="nm">${pad2(s.id)} · ${esc(s.title)}</span><span class="mt">${esc(meta)}</span></span>
            ${ICON.chev("#6B747C", 16)}</button></li>`;
        }).join("")}</ol>`;
    } else {
      const needs = c.prereq.map(byId).filter(Boolean);
      const unlocks = CATALOG.filter((x) => x.prereq.includes(c.id));
      const item = (x) => `<button type="button" class="list-row" data-act="course" data-slug="${esc(x.slug)}">
        <img class="logo" src="${esc(x.logo)}" alt="" width="36" height="36">
        <div class="grow"><span class="t14">${esc(x.title)}</span><span class="sub">${passedCount(x)} / ${x.stages.length} stages</span></div>${ICON.chev()}</button>`;
      body = `<div class="section">${c.why ? `<p class="lede">${prose(c.why)}</p>` : ""}
        <h3 class="eyebrow">Builds on</h3>${needs.length ? needs.map(item).join("") : `<p class="sub">No prerequisites — start anywhere.</p>`}
        <h3 class="eyebrow" style="margin-top:12px">Unlocks</h3>${unlocks.length ? unlocks.map(item).join("") : `<p class="sub">Nothing depends on this course yet.</p>`}</div>`;
    }
    return `<div class="screen"><div class="topbar">
      <button type="button" class="icon-btn" data-act="back" aria-label="Back">${ICON.back}</button>
      <span style="flex:1"></span><code class="cmd">${esc(c.command)}</code></div>
      <div class="scroll"><div style="padding:4px 16px 20px;display:flex;flex-direction:column;gap:18px">
        <div style="display:flex;gap:14px;align-items:center">
          <img class="logo" src="${esc(c.logo)}" width="64" height="64" alt="">
          <div style="display:flex;flex-direction:column;gap:4px;min-width:0"><h1 class="serif" style="font-size:24px">${esc(c.title)}</h1>
          <span style="font-size:13px;color:var(--muted)">${esc(c.phase)} · ${total} stages · Python</span></div>
        </div>
        ${c.blurb ? `<p class="lede" style="font-size:14px">${prose(c.blurb)}</p>` : ""}
        <div style="display:flex;flex-direction:column;gap:6px">
          <div class="row-between mono" style="font-size:12px"><span style="color:var(--green);font-weight:600">${done} / ${total} stages</span><span style="color:var(--faint)">${total ? Math.round((done / total) * 100) : 0}%</span></div>
          <div class="bar"><i style="width:${total ? (done / total) * 100 : 0}%"></i></div>
        </div>
        <div class="tabs2">${["Stages", "Dependencies"].map((t) => `<button type="button" class="${t === ctab ? "on" : ""}" data-act="courseTab" data-t="${esc(t)}">${t}</button>`).join("")}</div>
        ${body}
      </div></div></div>`;
  };
  ACTS.courseTab = (d) => { (ui.ctab ||= {})[top().slug] = d.t; render(); };

  /* 1d Problem */
  SCREENS.problem = (r) => {
    const c = course(r.slug); const s = c?.stages.find((x) => x.id === r.n);
    if (!c || !s) return SCREENS.home();
    if (ui.probKey !== `${r.slug}:${r.n}`) { ui.probKey = `${r.slug}:${r.n}`; ui.probTab = "Description"; ui.hint = -1; ui.quiz = {}; }
    const total = c.stages.length;
    const tabs = ["Description", "Examples", "Hints", "Submissions"];
    const ws = WS.get(c.slug);
    if (!ws) {
      workspace(c.slug).then(() => top() === r && render()).catch(() => {});
    }
    const learning = ws?.learning?.[s.id] || s.learning || null;
    let body = "";
    if (ui.probTab === "Description") {
      const p = PROG[c.slug]?.passed || {};
      const tags = [`<span class="tag">${esc(s.file)}</span>`];
      if (s.target) tags.push(`<span class="tag">${esc(s.target)}</span>`);
      if (s.id > 1) tags.push(`<span class="tag${p[s.id - 1] ? " ok" : ""}">uses ${pad2(s.id - 1)}${p[s.id - 1] ? " ✓" : ""}</span>`);
      if (s.id < total) tags.push(`<span class="tag">unlocks ${pad2(s.id + 1)}</span>`);
      const iface = s.example || (ws ? signature(fileText(c.slug, ws, s.file), s.target) : "");
      body = `<div style="display:flex;flex-direction:column;gap:10px">
          <h1 class="serif" style="font-size:26px">${esc(s.title)}</h1>
          <div class="tags">${tags.join("")}</div>
          <p class="lede">${prose(s.action)}</p>
          ${s.why ? `<p class="lede" style="font-size:14px">${prose(s.why)}</p>` : ""}
        </div>
        ${iface ? `<div class="section" style="gap:8px"><h2 class="eyebrow">${s.example ? "Example" : "Interface"}</h2><pre class="pre">${esc(iface)}</pre></div>` : ""}
        ${s.requirements?.length ? `<div class="section" style="gap:8px"><h2 class="eyebrow">Requirements</h2><ol class="reqs">${s.requirements.map((q) => `<li>${prose(q)}</li>`).join("")}</ol></div>` : ""}
        ${s.out_of_scope?.length ? `<div class="section" style="gap:8px"><h2 class="eyebrow">Out of scope</h2><ul class="reqs">${s.out_of_scope.map((q) => `<li>${prose(q)}</li>`).join("")}</ul></div>` : ""}
        ${s.predict ? `<div class="budget"><h2 class="eyebrow">Predict before you run</h2><p style="font-size:14px;color:var(--text)">${prose(s.predict)}</p></div>` : ""}`;
    } else if (ui.probTab === "Examples") {
      const parts = [];
      if (learning?.check_case) {
        parts.push(`<div class="section" style="gap:8px"><span style="font-weight:600;font-size:15px">What the checker does</span>
          <div class="example"><p style="color:var(--code);font-size:13.5px">${prose(learning.check_case)}</p>
          ${learning.failure_focus ? `<div style="display:flex;flex-direction:column;gap:2px"><span class="k">If it fails</span><p style="color:var(--muted);font-size:13.5px">${prose(learning.failure_focus)}</p></div>` : ""}</div></div>`);
      }
      if (s.example) {
        parts.push(`<div class="section" style="gap:8px"><span style="font-weight:600;font-size:15px">Example</span>
          <div class="example"><div style="display:flex;flex-direction:column;gap:2px"><span class="k">Code</span><span class="v">${esc(s.example)}</span></div>
          ${s.predict ? `<p style="color:var(--muted);font-size:13.5px">${prose(s.predict)}</p>` : ""}</div></div>`);
      }
      for (const key of ["concept", "transfer"]) {
        const qz = learning?.[key]; if (!qz) continue;
        const pick = ui.quiz[key];
        parts.push(`<div class="section" style="gap:8px"><span style="font-weight:600;font-size:15px">${key === "concept" ? "Check the concept" : "Transfer it"}</span>
          <p style="font-size:14px;color:var(--code)">${prose(qz.prompt)}</p>
          <div class="quiz">${qz.options.map((o, i) => {
            const cls = pick == null ? "" : i === qz.correct ? "right" : i === pick ? "wrong" : "";
            return `<button type="button" class="${cls}" data-act="quiz" data-k="${esc(key)}" data-i="${esc(i)}">${prose(o)}</button>`;
          }).join("")}</div>
          ${pick != null ? `<p class="fb">${prose(qz.feedback?.[pick] || "")}</p>` : ""}</div>`);
      }
      const run = lastRun(c.slug, s.id);
      if (run) {
        parts.push(`<div class="section" style="gap:8px"><span style="font-weight:600;font-size:15px">From your last run</span>${run.cases.filter((k) => k.own).map((k) => `
          <div class="example"><span style="font-weight:600;font-size:13px;color:${k.status === "passed" ? "var(--green)" : "var(--red)"}">${k.status === "passed" ? "✓" : "✗"} ${esc(k.label)}</span>
          ${k.input ? `<div style="display:flex;flex-direction:column;gap:2px"><span class="k">Input</span><span class="v">${esc(k.input)}</span></div>` : ""}
          ${k.expected ? `<div style="display:flex;flex-direction:column;gap:2px"><span class="k">Expected</span><span class="v" style="color:var(--text)">${esc(k.expected)}</span></div>` : ""}
          ${k.actual || k.error ? `<div style="display:flex;flex-direction:column;gap:2px"><span class="k">Got</span><span class="v">${esc(k.actual || k.error)}</span></div>` : ""}</div>`).join("")}</div>`);
      }
      body = parts.join("") || `<p class="empty">No worked examples for this stage. ${s.predict ? `<br><br>${prose(s.predict)}` : ""}</p>`;
    } else if (ui.probTab === "Hints") {
      const hints = [...(s.hints || [])];
      if (learning?.failure_focus && !hints.length) hints.push(learning.failure_focus);
      if (s.why && !hints.length) hints.push(s.why);
      body = hints.length ? hints.map((hnt, i) => {
        const open = ui.hint === i;
        const text = typeof hnt === "string" ? hnt : hnt.body || hnt.text || JSON.stringify(hnt);
        const title = typeof hnt === "object" && hnt.title ? hnt.title : `Hint ${i + 1}`;
        return `<div class="accordion"><button type="button" data-act="hint" data-i="${esc(i)}"><span>${esc(title)}</span><span>${open ? "−" : "+"}</span></button>
          ${open ? `<p>${prose(text)}</p>` : ""}</div>`;
      }).join("") : `<p class="empty">No hints for this stage.</p>`;
    } else {
      const runs = [...(PROG[c.slug]?.runs?.[s.id] || [])].reverse();
      body = runs.length ? `<div>${runs.map((u, i) => `
        <button type="button" class="list-row" data-act="openRun" data-slug="${esc(c.slug)}" data-n="${esc(s.id)}" data-i="${esc(runs.length - 1 - i)}">
          <div class="grow"><span class="t14" style="color:${u.stagePassed ? "var(--green)" : u.passed ? "var(--amber)" : "var(--red)"}">${u.passed} / ${u.total} passing</span>
          <span class="meta">${u.sha} · ${ago(u.at)}</span></div>
          <span class="meta" style="color:var(--muted)">${u.ms} ms</span></button>`).join("")}</div>`
        : `<p class="empty">No submissions yet. Open the editor and submit.</p>`;
    }
    return `<div class="screen"><div class="topbar">
      <button type="button" class="icon-btn" data-act="back" aria-label="Back">${ICON.back}</button>
      <span class="mono" style="flex:1;font-size:13px;color:var(--amber)">Stage ${pad2(s.id)} / ${pad2(total)}</span>
      <button type="button" class="icon-btn" data-act="stageNav" data-d="-1" ${s.id <= 1 ? "disabled" : ""} aria-label="Previous stage">‹</button>
      <button type="button" class="icon-btn" data-act="stageNav" data-d="1" ${s.id >= total ? "disabled" : ""} aria-label="Next stage">›</button></div>
      <div class="tabs">${tabs.map((t) => `<button type="button" class="${t === ui.probTab ? "on" : ""}" data-act="probTab" data-t="${esc(t)}">${t}</button>`).join("")}</div>
      <div class="scroll"><div class="prob">${body}</div></div>
      <div class="footer"><button type="button" class="btn primary flex" data-act="editor" data-slug="${esc(c.slug)}" data-n="${esc(s.id)}" ${c.runnable ? "" : "disabled"}><span class="mono">&lt;/&gt;</span><span>Open editor</span></button></div></div>`;
  };
  function signature(source, target) {
    if (!source || !target) return "";
    const lines = source.split("\n");
    const out = [];
    for (const raw of String(target).split("/")) {
      const name = raw.trim().split(".").pop()?.match(/^[A-Za-z_]\w*/)?.[0];
      if (!name) continue;
      const i = lines.findIndex((l) => new RegExp(`^\\s*(?:async\\s+)?def\\s+${name}\\s*\\(`).test(l));
      if (i < 0) continue;
      let sig = lines[i].trim(); let j = i;
      while (!/:\s*(#.*)?$/.test(sig) && j < i + 8 && j + 1 < lines.length) { j += 1; sig += " " + lines[j].trim(); }
      out.push(sig);
      const doc = lines[j + 1]?.trim();
      if (doc && /^("""|''')/.test(doc)) out.push("    " + doc.replace(/^("""|''')|("""|''')$/g, "").trim().slice(0, 120));
    }
    return out.join("\n");
  }
  ACTS.probTab = (d) => { ui.probTab = d.t; render(); };
  ACTS.hint = (d) => { ui.hint = ui.hint === +d.i ? -1 : +d.i; render(); };
  ACTS.quiz = (d) => { ui.quiz[d.k] = +d.i; render(); };
  ACTS.stageNav = (d) => { const r = top(); replace("problem", { slug: r.slug, n: r.n + +d.d }); };
  ACTS.openRun = (d) => go("results", { slug: d.slug, n: +d.n, i: +d.i });

  /* 1e Editor */
  const SYMBOLS = ["Tab", "esc", "(", ")", ":", "self", ".", "=", "[", "]", '"', "_", "{", "}", "#", ",", "->", "↶", "↷"];
  SCREENS.editor = (r) => {
    const c = course(r.slug); const s = c?.stages.find((x) => x.id === r.n);
    if (!c || !s) return SCREENS.home();
    const ws = WS.get(c.slug);
    if (!ws) {
      workspace(c.slug).then(() => top() === r && render())
        .catch((e) => { if (top() === r) $app.innerHTML = loadingScreen(`Could not load the workspace.<br>${esc(e.message)}`, true); });
      return loadingScreen("Loading workspace…");
    }
    r.file ||= (ws.editable || []).includes(s.file) ? s.file : (ws.editable || [])[0] || s.file;
    const run = lastRun(c.slug, s.id);
    return `<div class="screen editor"><div class="topbar ruled">
      <button type="button" class="icon-btn" data-act="back" aria-label="Back">${ICON.back}</button>
      <button type="button" class="ed-title" data-act="files"><b>${esc(r.file)} ▾</b><span id="saved">Python · saved</span></button>
      <button type="button" class="vim${PREFS.vim ? " on" : ""}" data-act="vim">VIM</button>
      <button type="button" class="icon-btn" data-act="edMenu" style="font-size:20px" aria-label="More">⋮</button></div>
      <div class="ed-wrap" id="ed"></div>
      <div class="statusline"><span class="mode${PREFS.vim ? " normal" : ""}" id="mode">${PREFS.vim ? "NORMAL" : "EDIT"}</span>
        <span id="pos" style="color:var(--faint);flex:1">Ln 1, Col 1</span>
        <span style="color:var(--muted)">${run ? `${run.passed}/${run.total} ${run.stagePassed ? "✓" : "✗"}` : `stage ${pad2(s.id)}`}</span></div>
      <div class="symbar">${SYMBOLS.map((k) => `<button type="button" data-sym="${esc(k)}">${esc(k)}</button>`).join("")}</div>
      <div class="ed-actions">
        <button type="button" class="btn ghost flex" data-act="runEx" id="runEx">▷ Run examples</button>
        <button type="button" class="btn primary flex" data-act="submit" id="submit">Submit</button></div></div>`;
  };
  function loadingScreen(msg, withBack) {
    return `<div class="screen">${withBack !== false ? `<div class="topbar"><button type="button" class="icon-btn" data-act="back" aria-label="Back">${ICON.back}</button></div>` : ""}
      <div class="loading"><div>${withBack ? "" : '<span class="spinner"></span><br><br>'}${msg}</div></div></div>`;
  }
  let saveTimer = 0;
  function flushSave() {
    if (!editor) return;
    clearTimeout(saveTimer);
    const { slug, file } = editor.meta;
    const text = editor.cm.getValue();
    const ws = WS.get(slug);
    if (ws && text === ws.files[file]) store.del(codeKey(slug, file));
    else if (!store.set(codeKey(slug, file), text)) toast("Could not save — storage is full");
    const el = document.getElementById("saved"); if (el) el.textContent = "Python · saved";
  }
  after.editor = (r) => {
    const host = document.getElementById("ed");
    if (!host || !window.CodeMirror) return;
    const ws = WS.get(r.slug);
    const cm = window.CodeMirror(host, {
      value: fileText(r.slug, ws, r.file), mode: "python", indentUnit: 4, tabSize: 4,
      lineNumbers: true, matchBrackets: true, inputStyle: "contenteditable",
      keyMap: PREFS.vim ? "vim" : "default", spellcheck: false, autocorrect: false, autocapitalize: false,
      extraKeys: { Tab: (m) => m.replaceSelection("    ") },
    });
    editor = { cm, meta: { slug: r.slug, file: r.file } };
    let editorTarget = null;
    // Land on the stage target when there is one.
    const s = course(r.slug).stages.find((x) => x.id === r.n);
    const ranges = window.forjaCodeReview?.targetRanges(cm.getValue().split("\n"), s?.target) || [];
    if (ranges[0] && r.file === s.file) {
      cm.setCursor({ line: ranges[0][0] - 1, ch: 0 });
      editorTarget = Math.max(0, ranges[0][0] - 2);
    }
    cm.on("change", () => {
      const el = document.getElementById("saved"); if (el) el.textContent = "Python · editing";
      clearTimeout(saveTimer); saveTimer = setTimeout(flushSave, 600);
    });
    cm.on("cursorActivity", () => {
      const p = cm.getCursor(); const el = document.getElementById("pos");
      if (el) el.textContent = `Ln ${p.line + 1}, Col ${p.ch + 1}`;
    });
    cm.on("vim-mode-change", (e) => {
      const el = document.getElementById("mode"); if (!el) return;
      el.textContent = e.mode.toUpperCase(); el.className = "mode" + (e.mode === "insert" ? "" : " normal");
    });
    document.querySelector(".symbar").addEventListener("pointerdown", (e) => {
      const b = e.target.closest("[data-sym]"); if (!b) return;
      e.preventDefault();
      symbol(cm, b.dataset.sym);
    });
    { const p = cm.getCursor(); const el = document.getElementById("pos"); if (el) el.textContent = `Ln ${p.line + 1}, Col ${p.ch + 1}`; }
    setTimeout(() => {
      cm.refresh();
      if (editorTarget != null) cm.scrollTo(null, Math.max(0, cm.heightAtLine(editorTarget, "local") - 8));
    }, 0);
  };
  function symbol(cm, k) {
    if (k === "↶") return cm.undo();
    if (k === "↷") return cm.redo();
    if (k === "esc") {
      if (PREFS.vim && window.CodeMirror.Vim) window.CodeMirror.Vim.exitInsertMode(cm);
      return;
    }
    if (PREFS.vim && cm.state.vim && !cm.state.vim.insertMode) {
      if (window.CodeMirror.Vim) window.CodeMirror.Vim.handleKey(cm, "i");
    }
    cm.replaceSelection(k === "Tab" ? "    " : k);
    cm.focus();
  }
  ACTS.vim = () => {
    PREFS.vim = !PREFS.vim; savePrefs();
    const r = top(); flushSave(); editor = null; render(); toast(PREFS.vim ? "Vim keys on" : "Vim keys off");
    void r;
  };
  ACTS.files = () => {
    const r = top(); const ws = WS.get(r.slug);
    openSheet(`<h3 class="eyebrow">Files</h3>${(ws.editable || []).map((f) => `
      <button type="button" class="menu-item" data-act="pickFile" data-f="${esc(f)}"><span class="mono" style="font-size:14px">${esc(f)}</span>
      <span class="meta">${store.get(codeKey(r.slug, f), null) != null ? "edited" : ""}${f === r.file ? " · open" : ""}</span></button>`).join("")}`);
  };
  ACTS.pickFile = (d) => { closeSheet(); flushSave(); editor = null; top().file = d.f; render(); };
  ACTS.edMenu = () => {
    openSheet(`<h3 class="eyebrow">Editor</h3>
      <button type="button" class="menu-item" data-act="resetFile">Reset this file to the starter</button>
      <button type="button" class="menu-item" data-act="toProblem">Read the stage again</button>
      <button type="button" class="menu-item" data-act="copyCode">Copy file to clipboard</button>`);
  };
  ACTS.resetFile = () => {
    const r = top(); const ws = WS.get(r.slug);
    if (!confirm(`Discard your changes to ${r.file}?`)) return;
    closeSheet(); store.del(codeKey(r.slug, r.file));
    editor.cm.setValue(ws.files[r.file] || ""); flushSave(); toast("File reset");
  };
  ACTS.toProblem = () => { closeSheet(); back(); };
  ACTS.copyCode = async () => {
    closeSheet();
    try { await navigator.clipboard.writeText(editor.cm.getValue()); toast("Copied"); } catch { toast("Clipboard unavailable"); }
  };
  async function withBusy(btn, label, fn) {
    const other = [...document.querySelectorAll(".ed-actions .btn")];
    other.forEach((b) => { b.disabled = true; });
    const orig = btn.innerHTML;
    const set = (t) => { btn.innerHTML = `<span class="spinner"></span> ${esc(t)}`; };
    set(label);
    try { return await fn(set); }
    finally { if (btn.isConnected) { btn.innerHTML = orig; other.forEach((b) => { b.disabled = false; }); } }
  }
  let running = false;
  ACTS.runEx = async (_d, btn) => {
    if (running) return; running = true;
    try { await runExamples(btn); } finally { running = false; }
  };
  async function runExamples(btn) {
    const r = top(); const c = course(r.slug); const s = c.stages.find((x) => x.id === r.n);
    flushSave();
    const ws = await workspace(c.slug);
    const res = await withBusy(btn, pyReady ? "Running…" : "Loading Python…", () =>
      py({ files: filesFor(c.slug, ws), stage: s.id, mode: "tests", course: c.slug, entry: ws.entry, label: s.title, input: s.predict || "" }));
    if (top() !== r) return;
    const cases = res.cases || [caseFromStage(s.id, s.title, res)];
    const ok = cases.filter((k) => k.status === "passed").length;
    openSheet(`<div class="row-between"><span class="serif" style="font-size:22px;color:${ok === cases.length ? "var(--green)" : "var(--amber)"}">${ok} / ${cases.length} passing</span><span class="meta">examples</span></div>
      ${cases.map((k) => caseRow(k, k.status !== "passed", r.file)).join("")}
      <button type="button" class="btn ghost" data-act="closeSheet">Back to code</button>`);
    const line = cases.find((k) => k.line)?.line;
    if (line && editor && (!cases.find((k) => k.line).file || cases.find((k) => k.line).file === editor.meta.file)) {
      editor.cm.setCursor({ line: line - 1, ch: 0 });
    }
  }
  ACTS.submit = async (_d, btn) => {
    if (running) return; running = true;
    try {
      const r = top(); const c = course(r.slug);
      flushSave();
      const run = await withBusy(btn, pyReady ? "Running…" : "Loading Python…", (set) => submit(c, r.n, set));
      if (top() !== r) return;
      go("results", { slug: c.slug, n: r.n });
      if (run.stagePassed) toast(`Stage ${pad2(r.n)} cleared`);
    } finally { running = false; }
  };
  ACTS.closeSheet = () => closeSheet();

  function openSheet(inner) {
    closeSheet();
    const el = document.createElement("div");
    el.className = "scrim";
    el.innerHTML = `<div class="sheet"><span class="grab"></span>${inner}</div>`;
    el.addEventListener("click", (e) => {
      if (e.target === el) { closeSheet(); return; }
      const t = e.target.closest("[data-act]");
      if (t) ACTS[t.dataset.act]?.(t.dataset, t, e);
      const tc = e.target.closest("[data-case]");
      if (tc) tc.parentElement.classList.toggle("open");
    });
    document.body.appendChild(el);
  }
  function closeSheet() { document.querySelector(".scrim")?.remove(); }

  /* 1f Results */
  function caseRow(k, open, stageFile) {
    const ok = k.status === "passed";
    const detail = [
      k.input ? `<span class="k">input </span><span class="v">${esc(k.input)}</span>` : "",
      k.expected && !ok ? `<span class="k">expected </span><span class="v">${esc(k.expected)}</span>` : "",
      k.actual && !ok ? `<span class="k">got </span><span class="v">${esc(k.actual)}</span>` : "",
      k.error ? esc(k.error) : "",
      k.line ? `<span class="k">${esc(k.file || stageFile || "")} line ${k.line}</span>` : "",
    ].filter(Boolean).join("\n");
    return `<div class="test${open && !ok ? " open" : ""}">
      <button type="button" data-case="1" ${ok ? 'style="cursor:default"' : ""}>
        <span class="sym" style="color:${ok ? "var(--green)" : "var(--red)"}">${ok ? "✓" : "✗"}</span>
        <span class="nm" style="color:${ok ? "var(--muted)" : "var(--text)"}">${esc(k.label)}</span>
        <span style="color:var(--faint);font-size:12px">${ok ? "" : "+"}</span></button>
      ${ok ? "" : `<div class="err">${detail}</div>`}</div>`;
  }
  SCREENS.results = (r) => {
    const c = course(r.slug); const runs = PROG[r.slug]?.runs?.[r.n] || [];
    const run = runs[r.i ?? runs.length - 1];
    if (!c || !run) return SCREENS.home();
    const own = run.cases.filter((k) => k.own); const reg = run.cases.filter((k) => !k.own);
    const ownOk = own.filter((k) => k.status === "passed").length;
    const regOk = reg.filter((k) => k.status === "passed").length;
    const all = run.passed === run.total;
    const color = all ? "var(--green)" : run.passed ? "var(--amber)" : "var(--red)";
    const fails = run.total - run.passed;
    const msg = all ? `Stage ${pad2(r.n)} cleared, and every earlier stage still passes.`
      : run.stagePassed ? `Stage ${pad2(r.n)} passes, but ${reg.length - regOk} earlier stage${reg.length - regOk === 1 ? "" : "s"} broke.`
      : `Fix ${fails} test${fails === 1 ? "" : "s"} to clear Stage ${pad2(r.n)}.`;
    const firstFail = run.cases.findIndex((k) => k.status !== "passed");
    return `<div class="screen"><div class="topbar">
      <button type="button" class="icon-btn" data-act="back" aria-label="Close">${ICON.close}</button>
      <span class="title-sm">Submission</span><span class="meta" style="margin-right:12px">${run.sha}</span></div>
      <div class="scroll" id="results"><div style="padding:8px 16px 20px;display:flex;flex-direction:column;gap:20px">
        <div style="display:flex;flex-direction:column;gap:6px">
          <span class="serif" style="font-size:28px;color:${color}">${run.passed} / ${run.total} passing</span>
          <span style="font-size:14px;color:var(--muted)">${msg}</span></div>
        <div class="tiles">
          <div class="tile"><span class="k">Stage</span><span class="v" style="color:${run.stagePassed ? "var(--green)" : "var(--red)"}">${ownOk} / ${own.length}</span><span class="n">this stage's tests</span></div>
          <div class="tile"><span class="k">Earlier</span><span class="v" style="color:${regOk === reg.length ? "var(--green)" : "var(--amber)"}">${regOk} / ${reg.length}</span><span class="n">regressions</span></div>
          <div class="tile"><span class="k">Time</span><span class="v">${run.ms < 1000 ? `${run.ms} ms` : `${(run.ms / 1000).toFixed(1)} s`}</span><span class="n">${ago(run.at)}</span></div>
        </div>
        <div style="display:flex;flex-direction:column;gap:2px"><h2 class="eyebrow" style="margin-bottom:6px">Tests</h2>
          ${run.cases.map((k, i) => caseRow(k, i === firstFail, run.file)).join("")}</div>
      </div></div>
      <div class="footer"><button type="button" class="btn ghost flex" data-act="backToCode">Back to code</button>
        <button type="button" class="btn light flex" data-act="reviewRun">▶ Code review</button></div></div>`;
  };
  after.results = () => {
    document.getElementById("results")?.addEventListener("click", (e) => {
      const b = e.target.closest("[data-case]"); if (b) b.parentElement.classList.toggle("open");
    });
  };
  ACTS.backToCode = () => {
    const r = top();
    if (stack[stack.length - 2]?.name === "editor") back();
    else replace("editor", { slug: r.slug, n: r.n });
  };
  ACTS.reviewRun = () => { const r = top(); go("review", { slug: r.slug, n: r.n, i: r.i }); };

  /* 1g Code review */
  const KW = new Set(["def", "class", "return", "for", "while", "if", "elif", "else", "not", "in", "is", "try", "except", "finally", "raise", "self", "and", "or", "None", "True", "False", "import", "from", "with", "as", "lambda", "yield", "pass", "break", "continue", "async", "await", "global", "nonlocal"]);
  function tok(line) {
    const out = []; const re = /(#.*$)|([rbfu]*"""[^]*?"""|[rbfu]*'''[^]*?'''|[rbfu]*"(?:\\.|[^"\\])*"?|[rbfu]*'(?:\\.|[^'\\])*'?)|([A-Za-z_]\w*)|(\d[\d_.]*)|(\s+)|(.)/g; let m;
    while ((m = re.exec(line))) {
      const t = m[0]; let c = "#C9CED2";
      if (m[1]) c = "#6B747C"; else if (m[2]) c = "#e0b44e";
      else if (m[3] && KW.has(t)) c = t === "self" ? "#9AA3AB" : "#54d1a4";
      else if (m[4]) c = "#e0b44e";
      else if (m[3] && line.slice(re.lastIndex).startsWith("(")) c = "#F4F4F5";
      out.push(`<span style="color:${c}">${esc(t)}</span>`);
    }
    return out.join("") || " ";
  }
  function findings(c, n, run) {
    const s = c.stages.find((x) => x.id === n); const ws = WS.get(c.slug);
    const file = s.file; const text = fileText(c.slug, ws, file);
    const failing = run?.cases.find((k) => k.status !== "passed" && k.own && k.line);
    const rv = window.forjaCodeReview?.review(text, {
      target: s.target, stage: n, task: s.action,
      failureLine: failing && (!failing.file || failing.file === file) ? failing.line : 0,
      failureDetail: failing?.error,
    }) || { lines: [], ranges: [] };
    const list = [];
    for (const row of rv.lines) {
      for (const cm of row.comments) {
        list.push({
          lines: [row.line, row.line], kind: cm.rule === "target" ? "target" : cm.kind,
          title: { banned: "Banned import", stdlib: "Outside the standard library", clock: "Reads a clock or randomness",
            template: "Leftover TODO", target: "The stage target", checker: "Where the checker stopped", todo: "Still the stub" }[cm.rule] || "Note",
          why: cm.message.replace(/`([^`]+)`/g, "$1"), loc: `${file}:${row.line}`,
        });
      }
    }
    if (run?.stagePassed && rv.ranges[0]) {
      list.unshift({ lines: rv.ranges[0], kind: "pass", title: "Meets the stage", why: `Every test for stage ${pad2(n)} passed on ${run.sha}. This is the code the checker exercised.`, loc: `${file}:${rv.ranges[0][0]}–${rv.ranges[0][1]}` });
    }
    // Rows from the target first, then the rest of the review.
    const tgt = list.findIndex((f) => f.kind === "target");
    if (tgt > 0 && list[0].kind !== "pass") list.unshift(...list.splice(tgt, 1));
    return { list, text, file, ranges: rv.ranges };
  }
  const KIND = {
    pass: ["Meets spec", "#54d1a4", "rgba(84,209,164,.3)", "rgba(84,209,164,.08)"],
    target: ["Stage target", "#54d1a4", "rgba(84,209,164,.3)", "rgba(84,209,164,.08)"],
    error: ["Fix", "#ef6b6b", "rgba(239,107,107,.3)", "rgba(239,107,107,.1)"],
    guideline: ["Guideline", "#e0b44e", "rgba(224,180,78,.3)", "rgba(224,180,78,.08)"],
  };
  SCREENS.review = (r) => {
    const c = course(r.slug);
    if (!c) return SCREENS.home();
    if (!WS.get(c.slug)) {
      workspace(c.slug).then(() => top() === r && render()).catch(() => {});
      return loadingScreen("Loading workspace…");
    }
    const runs = PROG[r.slug]?.runs?.[r.n] || [];
    const run = runs[r.i ?? runs.length - 1] || null;
    const { list, text, file, ranges } = findings(c, r.n, run);
    r.rv = Math.min(r.rv || 0, Math.max(0, list.length - 1));
    const f = list[r.rv];
    const lines = text.split("\n");
    // Whole file, scrolled to the finding.
    const lo = 1; const hi = lines.length; void ranges;
    const [kindLabel, kindColor, border, hitBg] = KIND[f?.kind] || KIND.guideline;
    const last = r.rv >= list.length - 1;
    const code = lines.slice(lo - 1, hi).map((l, i) => {
      const n = lo + i; const hit = f && n >= f.lines[0] && n <= f.lines[1];
      return `<div class="ln" ${hit ? `id="hit" style="background:${hitBg}"` : `style="opacity:${f ? .45 : 1}"`}>
        <span style="background:${hit ? kindColor : "transparent"}"></span><span class="n">${n}</span><span class="s">${tok(l)}</span></div>`;
    }).join("");
    return `<div class="screen"><div class="topbar">
      <button type="button" class="icon-btn" data-act="back" aria-label="Close">${ICON.close}</button>
      <span class="title-sm">Code review</span><span class="meta" style="color:var(--muted);margin-right:12px">${list.length ? `${r.rv + 1} / ${list.length}` : file}</span></div>
      <div class="progress3"><i style="width:${list.length ? ((r.rv + 1) / list.length) * 100 : 0}%"></i></div>
      <div class="scroll" id="code"><div class="code">${code}</div></div>
      ${f ? `<div class="rv-card" style="border-color:${border}">
        <div class="row-between" style="align-items:center"><span style="font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:${kindColor}">${kindLabel}</span><span class="meta" style="font-size:11px">${esc(f.loc)}</span></div>
        <span style="font-weight:600;font-size:16px">${esc(f.title)}</span>
        <p>${esc(f.why)}</p>
        <div style="display:flex;gap:8px;margin-top:4px">
          <button type="button" class="btn ghost" style="width:48px;height:44px;padding:0;border-radius:10px" data-act="rv" data-d="-1">‹</button>
          <button type="button" class="btn light flex" style="height:44px;border-radius:10px;font-size:14px" data-act="rv" data-d="1">${last ? "Replay from start" : "Next finding"}</button>
        </div></div>`
        : `<div class="rv-card"><span style="font-weight:600;font-size:16px">Nothing to flag</span><p>The review found no rule violations in ${esc(file)}.</p></div>`}
      </div>`;
  };
  after.review = () => {
    const hit = document.getElementById("hit"); const sc = document.getElementById("code");
    if (hit && sc) sc.scrollTop = Math.max(0, hit.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - sc.clientHeight / 3);
  };
  ACTS.rv = (d) => {
    const r = top(); const runs = PROG[r.slug]?.runs?.[r.n] || [];
    const run = runs[r.i ?? runs.length - 1] || null;
    const n = findings(course(r.slug), r.n, run).list.length;
    if (!n) return;
    r.rv = +d.d > 0 ? ((r.rv || 0) + 1) % n : Math.max(0, (r.rv || 0) - 1);
    render();
  };

  /* Tree */
  SCREENS.tree = () => {
    const phases = STATE.phases || [];
    const titleOf = {};
    phases.forEach((p) => (p.items || []).forEach((x) => { titleOf[x.id] = x.title; }));
    return `<div class="screen"><div style="flex:none;padding:14px 16px 12px"><h1 class="serif h1">Tree</h1>
      <p class="sub" style="margin-top:4px">${CATALOG.length} courses in ${phases.length} phases. Each builds on the ones it names.</p></div>
      <div class="scroll"><div class="pad" style="padding-top:0">${phases.map((ph) => {
        const items = (ph.items || []).map((it) => { const c = course(it.course); return c && { c, it }; }).filter(Boolean);
        if (!items.length) return "";
        return `<div class="phase"><h3 class="eyebrow">${esc(ph.code)} · ${esc(ph.title)}</h3>${items.map(({ c, it }) => {
          const d = passedCount(c); const t = c.stages.length;
          const cls = t && d >= t ? "done" : d || started(c) ? "doing" : "";
          const needs = (it.prereq || []).map((id) => titleOf[id] || id);
          const shared = c.id !== it.id; // several items can map onto one course
          return `<button type="button" class="node ${cls}" data-act="course" data-slug="${esc(c.slug)}">
            <img class="logo" src="${esc(c.logo)}" width="32" height="32" alt="" style="opacity:${c.runnable ? 1 : .45}">
            <div class="grow"><span class="t14">${esc(it.title || c.label)}</span><span class="meta" style="font-size:11px">${shared ? `part of ${esc(c.label)} · ${d} / ${t}` : needs.length ? `needs ${esc(needs.join(", "))}` : `${d} / ${t} stages`}</span></div>
            ${ICON.chev("#6B747C", 16)}</button>`;
        }).join("")}</div>`;
      }).join("")}</div></div>${nav("tree")}</div>`;
  };

  /* Profile */
  SCREENS.profile = () => {
    const stagesPassed = CATALOG.reduce((a, c) => a + passedCount(c), 0);
    const startedN = CATALOG.filter(started).length;
    const subs = Object.values(PROG).reduce((a, p) => a + Object.values(p.runs || {}).reduce((b, r) => b + r.length, 0), 0);
    const tile = (k, v, n) => `<div class="tile"><span class="k">${k}</span><span class="v">${v}</span><span class="n">${n}</span></div>`;
    return `<div class="screen"><div style="flex:none;padding:14px 16px 12px;display:flex;align-items:center;gap:12px">
      <span class="avatar" style="width:48px;height:48px;font-size:16px">${esc(initials())}</span>
      <h1 class="serif h1" style="flex:1">${esc(PREFS.name || "Profile")}</h1></div>
      <div class="scroll"><div class="pad" style="padding-top:4px">
        <div class="stats">${tile("Streak", `${streak()} d`, "days in a row")}${tile("Stages", stagesPassed, "passed")}${tile("Courses", startedN, "started")}${tile("Runs", subs, "submissions")}</div>
        <label class="field"><span class="eyebrow">Your name</span><input id="name" value="${esc(PREFS.name)}" placeholder="Shown as your initials" autocomplete="name"></label>
        <div><button type="button" class="toggle" data-act="notifyPref"><span>Notify when I clear a stage</span><span class="switch${PREFS.notify !== false ? " on" : ""}"></span></button>
        <button type="button" class="toggle" data-act="streakPref"><span>Streak notifications</span><span class="switch${PREFS.streakReminder !== false ? " on" : ""}"></span></button>
        ${(PREFS.notify !== false || PREFS.streakReminder !== false) && (ui.notifyOff ?? (NATIVE() && !NATIVE().canNotify())) ? `<button type="button" class="toggle" data-act="notifySettings"><span style="color:var(--amber)">Off in system settings</span><span class="meta">fix</span></button>` : ""}
        ${PREFS.streakReminder !== false ? `<label class="toggle"><span>Remind me at</span><select id="remindHour" class="sel">${[18, 19, 20, 21, 22].map((h) => `<option value="${h}"${(+PREFS.reminderHour || 20) === h ? " selected" : ""}>${h}:00</option>`).join("")}</select></label>` : ""}
        <button type="button" class="toggle" data-act="vimPref"><span>Vim keys in the editor</span><span class="switch${PREFS.vim ? " on" : ""}"></span></button>
        <button type="button" class="toggle" data-act="refresh"><span>Refresh course data</span><span class="meta">${esc((STATE.generated_at || "").slice(0, 10))}</span></button>
        <button type="button" class="toggle" data-act="resetAll"><span style="color:var(--red)">Reset progress and code</span><span></span></button></div>
        <p class="sub">Courses come from <a href="https://diegoatencia.dev/forja/" style="color:var(--muted)">diegoatencia.dev/forja</a>. Your code and runs stay on this phone; Python runs in Pyodide inside the app.</p>
      </div></div>${nav("profile")}</div>`;
  };
  after.profile = () => {
    const input = document.getElementById("name");
    document.getElementById("remindHour")?.addEventListener("change", (e) => { PREFS.reminderHour = +e.target.value; savePrefs(); syncNative(); });
    input.addEventListener("change", () => { PREFS.name = input.value.trim().slice(0, 40); savePrefs(); render(); });
  };
  const askNotify = () => { const N = NATIVE(); if (N && !N.canNotify()) N.requestNotify(); };
  ACTS.notifySettings = () => NATIVE()?.requestNotify();
  ACTS.notifyPref = () => { PREFS.notify = PREFS.notify === false; savePrefs(); if (PREFS.notify) askNotify(); render(); };
  ACTS.streakPref = () => { PREFS.streakReminder = PREFS.streakReminder === false; savePrefs(); if (PREFS.streakReminder) askNotify(); syncNative(); render(); };
  ACTS.vimPref = () => { PREFS.vim = !PREFS.vim; savePrefs(); render(); };
  ACTS.refresh = async () => {
    toast("Refreshing…");
    try { STATE = await fetchJSON("state.json", "state"); CATALOG = buildCatalog(STATE); WS.clear(); render(); toast("Course data updated"); }
    catch { toast("Offline — kept the cached courses"); }
  };
  ACTS.resetAll = () => {
    if (!confirm("Erase all progress, runs and edited code on this phone?")) return;
    try {
      for (const k of Object.keys(localStorage)) if (k.startsWith("forja:code:") || ["forja:progress", "forja:days", "forja:lastPush", "forja:streakNotified", "forja:streakTagged"].includes(k)) localStorage.removeItem(k);
    } catch { /* ignore */ }
    PROG = {}; render(); syncNative(); toast("Progress reset");
  };

  /* pinch to zoom: code font in editor/review, text scale on reading screens.
     During the gesture only CSS variables change; CodeMirror is refreshed once at the end,
     because refreshing re-renders its lines and detaches the touch target mid-gesture. */
  {
    let pz = null;
    const dist = (t) => Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
    const onMove = (e) => {
      if (!pz || e.touches.length !== 2) return;
      e.preventDefault();
      if (!pz.kind || !pz.d0) return;
      const ratio = dist(e.touches) / pz.d0;
      if (pz.kind === "code") {
        const v = Math.round(clamp(pz.v0 * ratio, 9, 24) * 2) / 2;
        if (v === PREFS.codePx) return;
        PREFS.codePx = v; applyZoom(); toast(v + " px");
      } else {
        const v = Math.round(clamp(pz.v0 * ratio, 0.8, 1.6) * 20) / 20;
        if (v === PREFS.textScale) return;
        PREFS.textScale = v; applyZoom(); toast(Math.round(v * 100) + "%");
      }
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => document.querySelector(".toast")?.remove(), 900);
    };
    const end = (e) => {
      if (!pz || e.touches.length >= 2) return;
      pz.target?.removeEventListener("touchmove", onMove, true);
      pz.target?.removeEventListener("touchend", end, true);
      pz.target?.removeEventListener("touchcancel", end, true);
      const kind = pz.kind; pz = null; savePrefs();
      if (kind === "code") editor?.cm.refresh();
    };
    window.addEventListener("touchstart", (e) => {
      if (e.touches.length !== 2) return;
      const mx = (e.touches[0].clientX + e.touches[1].clientX) / 2, my = (e.touches[0].clientY + e.touches[1].clientY) / 2;
      const el = document.elementFromPoint(mx, my);
      const kind = el?.closest(".ed-wrap, #code, .code, .symbar, .statusline") ? "code" : el?.closest(".prob, .rv-card, #results") ? "text" : null;
      pz = { d0: dist(e.touches), kind, v0: kind === "code" ? PREFS.codePx : PREFS.textScale, target: e.target };
      e.preventDefault();
      // The original touch target keeps receiving events even if it leaves the DOM.
      for (const t of ["touchmove"]) e.target.addEventListener(t, onMove, { capture: true, passive: false });
      for (const t of ["touchend", "touchcancel"]) e.target.addEventListener(t, end, true);
    }, { capture: true, passive: false });
    window.addEventListener("touchmove", onMove, { capture: true, passive: false });
    window.addEventListener("touchend", end, true);
    window.addEventListener("touchcancel", end, true);
  }

  /* keyboard visibility: compact the editor chrome while typing */
  if (window.visualViewport) {
    let base = window.innerHeight; let baseW = window.innerWidth;
    window.visualViewport.addEventListener("resize", () => {
      if (window.innerWidth !== baseW) { baseW = window.innerWidth; base = Math.max(window.innerHeight, window.visualViewport.height); }
      else if (!document.body.classList.contains("kb")) base = Math.max(base, window.visualViewport.height, window.innerHeight);
      document.body.classList.toggle("kb", window.visualViewport.height < base * 0.75);
      editor?.cm.refresh();
    });
  }
  window.addEventListener("resize", () => editor?.cm.refresh());
  document.addEventListener("visibilitychange", () => { if (document.hidden) flushSave(); });

  /* One-time seed: the learner's finished AWS IAM stages 1-8 (bundled iam.py). */
  async function seedIam() {
    if (store.get("seeded:aws-iam", false)) return;
    const slug = "aws-from-scratch"; const c = course(slug);
    if (!c) return;
    try {
      const r = await fetch("seed/aws-from-scratch/iam.py");
      if (!r.ok) return;
      const text = await r.text();
      if (store.get(codeKey(slug, "iam.py"), null) == null) store.set(codeKey(slug, "iam.py"), text);
      const p = courseProg(slug); const at = new Date().toISOString();
      for (let n = 1; n <= 8; n++) p.passed[n] ||= at;
      p.at ||= at; p.last = Math.max(p.last || 1, 9);
      saveProg();
      store.set("seeded:aws-iam", true);
    } catch { /* retry on next launch */ }
  }

  /* ---------------------------------------------------------- boot */
  async function boot() {
    $app.innerHTML = loadingScreen("Loading courses…", false);
    try {
      STATE = await fetchJSON("state.json", "state");
    } catch (err) {
      $app.innerHTML = `<div class="screen"><div class="loading"><div>
        <img src="logos/forja.svg" width="56" height="56" alt=""><br><br>
        <b>Can't reach forja</b><br><span class="sub">${esc(err.message)}. Connect to the internet once to download the courses.</span><br><br>
        <button type="button" class="btn primary" onclick="location.reload()">Try again</button></div></div></div>`;
      return;
    }
    CATALOG = buildCatalog(STATE);
    migrateCache();
    await seedIam();
    render();
    if (pendingRoute) { const r = pendingRoute; pendingRoute = null; openRoute(r); }
    syncNative();
  }
  boot();
})();
