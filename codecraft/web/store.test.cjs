const test = require("node:test");
const assert = require("node:assert/strict");
const store = require("./store.js");

function storage(items = {}) {
  const map = new Map(Object.entries(items));
  return {
    get length() { return map.size; },
    key: (i) => [...map.keys()][i] ?? null,
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => map.set(k, String(v)),
    removeItem: (k) => map.delete(k),
  };
}
const PASSED = "forja.browser.passed.v1";
const layout = JSON.stringify(store.COURSE_LAYOUT);

test("a renumbered course drops old passes and keeps old drafts aside", () => {
  const s = storage({
    [PASSED]: '{"llm-from-scratch":[1,2],"aws-from-scratch":[1]}',
    "forja.code.llm-from-scratch.attention.py": "mine",
    "forja.code.aws-from-scratch.iam.py": "aws",
  });
  store.migrate(s);
  assert.deepEqual(JSON.parse(s.getItem(PASSED)), { "aws-from-scratch": [1] });
  assert.equal(s.getItem("forja.code.llm-from-scratch.attention.py"), null);
  assert.equal(s.getItem("forja.old.1.llm-from-scratch.attention.py"), "mine");
  assert.equal(s.getItem("forja.code.aws-from-scratch.iam.py"), "aws");
  s.setItem(PASSED, '{"llm-from-scratch":[1]}');
  s.setItem("forja.code.llm-from-scratch.attention.py", "new");
  assert.deepEqual(store.migrate(s), [], "the second visit changes nothing");
  assert.equal(s.getItem("forja.code.llm-from-scratch.attention.py"), "new");
  assert.equal(s.getItem(PASSED), '{"llm-from-scratch":[1]}');
});

test("a backup restores in an empty browser and never carries the GitHub account", () => {
  const a = storage({
    [PASSED]: '{"llm-from-scratch":[1,2]}', "forja.layout.v1": layout,
    "forja.code.llm-from-scratch.rope.py": "code", "forja.github": '{"login":"x"}', other: "y",
  });
  const text = store.backup(a);
  assert.ok(!text.includes("forja.github") && !text.includes("other"));
  const b = storage({ "forja.layout.v1": layout });
  const plan = store.inspect(b, text);
  assert.equal(plan.stages, 2);
  assert.deepEqual(plan.replaces, []);
  store.restore(b, plan);
  assert.equal(b.getItem("forja.code.llm-from-scratch.rope.py"), "code");
  assert.deepEqual(JSON.parse(b.getItem(PASSED)), { "llm-from-scratch": [1, 2] });
});

test("restoring adds passes and names the drafts it would replace", () => {
  const key = "forja.code.aws-from-scratch.iam.py";
  const text = store.backup(storage({ [PASSED]: '{"aws-from-scratch":[2]}', [key]: "backup" }));
  const mine = storage({ [PASSED]: '{"aws-from-scratch":[1]}', [key]: "newer" });
  const plan = store.inspect(mine, text);
  assert.deepEqual(plan.replaces, [key]);
  assert.equal(mine.getItem(key), "newer", "inspect must not write");
  store.restore(mine, plan);
  assert.deepEqual(JSON.parse(mine.getItem(PASSED)), { "aws-from-scratch": [1, 2] });
});

test("a backup from before the renumbering brings no stale stages or files", () => {
  const text = store.backup(storage({
    [PASSED]: '{"llm-from-scratch":[13]}', "forja.code.llm-from-scratch.attention.py": "old",
  }));
  const plan = store.inspect(storage(), text);
  assert.equal(plan.stages, 0);
  assert.deepEqual(plan.drafts, {});
});

test("files that are not backups are refused, and odd entries are ignored", () => {
  const s = storage();
  for (const bad of ["", "[]", "null", "{}", '{"format":"forja-progress"}', "not json"]) {
    assert.throws(() => store.inspect(s, bad), /not a forja backup/);
  }
  assert.throws(() => store.inspect(s, "x".repeat(5_000_001)), /too large/);
  const plan = store.inspect(s, JSON.stringify({ format: "forja-progress", version: 1, items: {
    "forja.github": '{"login":"evil"}', "forja.code.aws-from-scratch.../../x": "x",
    "forja.code.aws-from-scratch.iam.py": 7,
    [PASSED]: '{"aws-from-scratch":["<img>",1.5,-1,4],"__proto__":[1],"Bad Name":[1]}',
  } }));
  assert.deepEqual(plan.drafts, {});
  assert.deepEqual(plan.passed[PASSED], { "aws-from-scratch": [4] });
});
