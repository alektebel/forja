/* What a visitor owns lives in their browser: drafts, passed stages, answers.
   This file moves it (backup and restore) and keeps it valid when a course is
   renumbered. No network, no DOM, so node can test it. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.forjaStore = api;
})(globalThis, function () {
  const FORMAT = "forja-progress";
  const PASSED = ["forja.browser.passed.v1", "forja.personal.completed.v1"];
  const EVENTS = "forja.learning.events.v1";
  const LAYOUT = "forja.layout.v1";
  const DRAFT = /^forja\.code\.[a-z0-9-]+\.[A-Za-z0-9_][A-Za-z0-9_./-]*$/;
  const MAX_BYTES = 5_000_000;

  /* Raise a course's number when its stages are renumbered or its files replaced.
     Old passes would mark the wrong stages, and old drafts would shadow new files. */
  const COURSE_LAYOUT = { "llm-from-scratch": 2, "infrastructure-from-scratch": 2,
                          "compiler-and-vgpu": 2, "blockchain-from-scratch": 2,
                          "autograd-from-scratch": 2, "tcp-ip-from-scratch": 2,
                          "concurrent-servers-from-scratch": 2,
                          "distributed-training-from-scratch": 2 };

  function keys(storage) {
    return Array.from({ length: storage.length }, (_, i) => storage.key(i));
  }
  function parse(text, fallback) {
    try { return JSON.parse(text ?? "") ?? fallback; } catch { return fallback; }
  }
  const isRecord = (value) => !!value && typeof value === "object" && !Array.isArray(value);

  /* {course: [1, 2, 3]} and nothing else, whatever came in. */
  function cleanPassed(value) {
    const out = {};
    if (!isRecord(value)) return out;
    for (const [course, ids] of Object.entries(value)) {
      if (!/^[a-z0-9][a-z0-9-]*$/.test(course) || !Array.isArray(ids)) continue;
      const good = ids.filter((id) => Number.isInteger(id) && id > 0 && id < 1000);
      if (good.length) out[course] = [...new Set(good)].sort((a, b) => a - b);
    }
    return out;
  }

  /* Old passes are dropped. Old drafts are the visitor's work: moved, never deleted. */
  function migrate(storage) {
    const layout = parse(storage.getItem(LAYOUT), {});
    const moved = [];
    for (const [course, version] of Object.entries(COURSE_LAYOUT)) {
      if (layout[course] === version) continue;
      const prefix = `forja.code.${course}.`;
      for (const key of keys(storage).filter((name) => name.startsWith(prefix))) {
        const old = `forja.old.${layout[course] || 1}.${course}.${key.slice(prefix.length)}`;
        storage.setItem(old, storage.getItem(key));
        storage.removeItem(key);
        moved.push(old);
      }
      for (const key of PASSED) {
        const passed = parse(storage.getItem(key), null);
        if (!isRecord(passed) || !(course in passed)) continue;
        delete passed[course];
        storage.setItem(key, JSON.stringify(passed));
      }
      layout[course] = version;
      storage.setItem(LAYOUT, JSON.stringify(layout));
    }
    return moved;
  }

  function backup(storage, now = new Date()) {
    const items = {};
    for (const key of keys(storage)) {
      if (PASSED.includes(key) || key === EVENTS || key === LAYOUT || DRAFT.test(key)) {
        items[key] = storage.getItem(key);
      }
    }
    return JSON.stringify({ format: FORMAT, version: 1, saved_at: now.toISOString(), items }, null, 1);
  }

  /* Read a backup without touching storage. Throws a message fit to show. */
  function inspect(storage, text) {
    if (text.length > MAX_BYTES) throw new Error("This file is too large to be a forja backup.");
    const data = parse(text, null);
    if (!isRecord(data) || data.format !== FORMAT || !isRecord(data.items)) {
      throw new Error("This is not a forja backup file.");
    }
    if (data.version !== 1) throw new Error("This backup comes from a newer forja. Reload the page and try again.");
    const layout = parse(data.items[LAYOUT], {});
    const stale = (course) => course in COURSE_LAYOUT && layout[course] !== COURSE_LAYOUT[course];
    const drafts = {}, passed = {};
    for (const [key, value] of Object.entries(data.items)) {
      if (typeof value !== "string" || !DRAFT.test(key) || stale(key.split(".")[2])) continue;
      drafts[key] = value;
    }
    for (const key of PASSED) {
      passed[key] = cleanPassed(parse(data.items[key], {}));
      for (const course of Object.keys(passed[key])) if (stale(course)) delete passed[key][course];
    }
    const events = parse(data.items[EVENTS], []);
    const replaces = Object.keys(drafts).filter((key) => {
      const mine = storage.getItem(key);
      return mine !== null && mine !== drafts[key];
    });
    return {
      drafts, passed, replaces,
      events: Array.isArray(events) ? events.filter(isRecord) : [],
      stages: new Set(PASSED.flatMap((key) => Object.entries(passed[key])
        .flatMap(([course, ids]) => ids.map((id) => `${course}:${id}`)))).size,
    };
  }

  /* Passed stages add up. Drafts in the backup win; ask first if `replaces` has any. */
  function restore(storage, plan) {
    for (const [key, value] of Object.entries(plan.drafts)) storage.setItem(key, value);
    for (const key of PASSED) {
      const mine = cleanPassed(parse(storage.getItem(key), {}));
      for (const [course, ids] of Object.entries(plan.passed[key])) {
        mine[course] = [...new Set([...(mine[course] || []), ...ids])].sort((a, b) => a - b);
      }
      storage.setItem(key, JSON.stringify(mine));
    }
    if (plan.events.length) {
      const seen = new Set(), all = [];
      for (const event of [...parse(storage.getItem(EVENTS), []), ...plan.events]) {
        const id = JSON.stringify(event);
        if (!seen.has(id)) { seen.add(id); all.push(event); }
      }
      all.sort((a, b) => (a.ts || 0) - (b.ts || 0));
      storage.setItem(EVENTS, JSON.stringify(all.slice(-400)));
    }
  }

  return { COURSE_LAYOUT, migrate, backup, inspect, restore };
});
