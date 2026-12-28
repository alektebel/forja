"""The mechanical half of the stage critic: gates that no opinion can wave through.

    python3 critic.py <course_dir>              every gate
    python3 critic.py <course_dir> --stage 9    only what concerns stage 9
    python3 critic.py <course_dir> --quick      skip the mutations

Works on check-mode courses: check.py + lessons.json + solutions/ + _build/hints.py
+ _build/mutations.py. Exit code 0 only if there are no BLOCK findings.

Gates
  reference   the solutions pass every stage
  template    shipped templates match what the solutions generate; every stage is TODO
  prefix      with only stages 1..N written, N passes and N+1 is TODO, for every N. This
              proves that a stage needs nothing from a later one, and asks for something new
  mutation    each stage has a planted bug, inside its own function, that its own stage
              catches. No earlier stage can catch it first: `prefix` proved that they
              pass while that function does not exist
  accept      correct code that differs from the solution (ACCEPTED in mutations.py) passes
  page        one target, no answer given away, short enough, hints without code
  speed       no stage takes longer than SLOW seconds, or than "seconds" in its lesson
"""

import argparse
import ast
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SLOW = 10.0
MAX_TASK_WORDS, MAX_CONTEXT_WORDS, MAX_BODY_LINES = 60, 45, 16

# Runs inside a scratch copy; prints one JSON row per stage. check.CHECKS is the contract.
PROBE = r"""
import json, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, ".")
import check
want = json.loads(sys.argv[1])
for i, row in enumerate(check.CHECKS, 1):
    if want and i not in want: continue
    begin = time.time()
    status, detail = check.run_one(row[2])
    print("\x01" + json.dumps([i, status, detail, time.time() - begin]), flush=True)
"""


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def targets(row):
    return [t.strip() for t in re.split(r"[,/]", row["target"]) if t.strip()]


class Critic:
    def __init__(self, root, only=None):
        self.root, self.only = pathlib.Path(root).resolve(), only
        self.lessons = json.loads((self.root / "lessons.json").read_text(encoding="utf-8"))
        self.hints = load(self.root / "_build" / "hints.py", "hints").HINTS
        self.maker = load(HERE.parent.parent / "graded-module" / "scripts" / "make_templates.py",
                          "make_templates")
        self.findings = []

    def say(self, level, stage, gate, text):
        if self.only and stage and stage != self.only:
            return
        self.findings.append((level, stage, gate, text))

    def copy(self, upto):
        """A scratch course where stages 1..upto are solved and the rest are stubs."""
        work = pathlib.Path(tempfile.mkdtemp(prefix="critic-"))
        for path in self.root.iterdir():
            if path.is_file() and path.suffix in {".py", ".json", ".txt"}:
                shutil.copy(path, work)
        done = {(r["file"], t) for r in self.lessons if r["id"] <= upto for t in targets(r)}
        for path in (self.root / "solutions").glob("*.py"):
            left = {fn: hint for fn, hint in self.hints.get(path.name, {}).items()
                    if (path.name, fn) not in done}
            self.maker.make(path, work / path.name, left)
        return work

    def probe(self, work, stages=()):
        try:
            run = subprocess.run([sys.executable, "-c", PROBE, json.dumps(list(stages))], cwd=work,
                                 capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            return {}, "timed out"
        rows = [json.loads(line[1:]) for line in run.stdout.splitlines() if line.startswith("\x01")]
        return {r[0]: r[1:] for r in rows}, run.stderr[-400:]

    # --- gates ----------------------------------------------------------------

    def reference(self):
        work = self.copy(len(self.lessons))
        rows, err = self.probe(work)
        shutil.rmtree(work)
        for row in self.lessons:
            status, detail, took = rows.get(row["id"], ("MISSING", err, 0))
            if status != "PASS":
                self.say("BLOCK", row["id"], "reference", f"solution gives {status}: {detail}")
            elif took > row.get("seconds", SLOW):
                self.say("BLOCK", row["id"], "speed", f"takes {took:.1f}s")

    def template(self):
        work = self.copy(0)
        for name in self.hints:
            if (work / name).read_text() != (self.root / name).read_text():
                self.say("BLOCK", None, "template", f"{name} is not what solutions/ generates: "
                         "run make_templates.py")
        rows, err = self.probe(work)
        shutil.rmtree(work)
        for row in self.lessons:
            status, detail, _ = rows.get(row["id"], ("MISSING", err, 0))
            if status != "TODO":
                self.say("BLOCK", row["id"], "template", f"an empty template gives {status}: {detail}")

    def prefix(self):
        def one(n):
            work = self.copy(n)
            rows, err = self.probe(work, [i for i in (n, n + 1) if i <= len(self.lessons)])
            shutil.rmtree(work)
            return n, rows, err
        span = [self.only] if self.only else range(1, len(self.lessons) + 1)
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            for n, rows, err in pool.map(one, span):
                status, detail = rows.get(n, ("MISSING", err))[:2]
                if status != "PASS":
                    self.say("BLOCK", n, "prefix", f"with stages 1..{n} written it gives {status}: "
                             f"{detail}")
                if n < len(self.lessons) and rows.get(n + 1, ("MISSING",))[0] != "TODO":
                    self.say("BLOCK", n + 1, "prefix", "is not TODO before it is written "
                             f"({rows.get(n + 1, ('MISSING',))[0]}): it asks for nothing new")

    def mutation(self):
        """Every bug sits in its stage's function and turns that stage red."""
        bugs = load(self.root / "_build" / "mutations.py", "mutations").MUTATIONS
        for row in self.lessons:
            if not any(int(b[4]) == row["id"] for b in bugs):
                self.say("BLOCK", row["id"], "mutation", "no planted bug for this stage")

        rows_by_id = {r["id"]: r for r in self.lessons}

        def one(bug):
            name, file, old, new, step = bug
            row = rows_by_id[int(step)]
            if file != row["file"] or not any(old.strip() in self.source(file, t) for t in targets(row)):
                return bug, None, f"the bug is not inside {row['target']}"
            work = self.copy(int(step))
            text = (work / file).read_text()
            if text.count(old) != 1:
                shutil.rmtree(work)
                return bug, None, f"the text to replace appears {text.count(old)} times"
            (work / file).write_text(text.replace(old, new))
            rows, err = self.probe(work, [int(step)])
            shutil.rmtree(work)
            return bug, rows, err
        bugs = [b for b in bugs if not self.only or int(b[4]) == self.only]
        caught = 0
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            for (name, _, _, _, step), rows, err in pool.map(one, bugs):
                step = int(step)
                if rows is None:
                    self.say("BLOCK", step, "mutation", f"{name!r}: {err}")
                    continue
                status, detail = rows.get(step, ("MISSING", err))[:2]
                if status == "PASS":
                    self.say("BLOCK", step, "mutation", f"MISSED {name!r}: the check passes broken code")
                elif status in ("MISSING", "TODO"):
                    self.say("BLOCK", step, "mutation", f"{name!r} gives {status}, not a failure: {detail}")
                else:
                    caught += 1
                    if status == "ERROR":
                        self.say("NOTE", step, "mutation", f"{name!r} crashes instead of being "
                                 f"explained: {detail}")
        return caught, len(bugs)

    def accept(self):
        """A test that refuses correct code is worse than one that misses a bug."""
        rows = getattr(load(self.root / "_build" / "mutations.py", "mutations"), "ACCEPTED", [])
        rows = [r for r in rows if not self.only or int(r[4]) == self.only]
        if not rows and not self.only:
            self.say("NOTE", None, "accept", "no ACCEPTED variants: nothing shows that correct "
                     "code other than the solution passes")

        def one(row):
            name, file, old, new, step = row
            work = self.copy(int(step))
            text = (work / file).read_text()
            if text.count(old) != 1:
                shutil.rmtree(work)
                return row, "ERROR", f"the text to replace appears {text.count(old)} times"
            (work / file).write_text(text.replace(old, new))
            got, err = self.probe(work, [int(step)])
            shutil.rmtree(work)
            return (row, *got.get(int(step), ("MISSING", err))[:2])
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            for (name, _, _, _, step), status, detail in pool.map(one, rows):
                if status != "PASS":
                    self.say("BLOCK", int(step), "accept", f"correct code refused, {name!r}: {detail}")

    def page(self):
        seen = {}
        for row in self.lessons:
            n, own = row["id"], targets(row)
            block = lambda text: self.say("BLOCK", n, "page", text)
            note = lambda text: self.say("NOTE", n, "page", text)
            for field in ("title", "context", "task", "predict", "example", "target", "file"):
                if not row.get(field):
                    block(f"{field} is empty")
            if len(own) != 1:
                block(f"asks for {len(own)} functions: {', '.join(own)}")
            for t in own:
                if (row["file"], t) in seen:
                    note(f"{t} was already stage {seen[(row['file'], t)]}")
                seen[(row["file"], t)] = n
                if t not in self.hints.get(row["file"], {}):
                    block(f"{t} is not a stub in _build/hints.py")
            for field, limit in (("task", MAX_TASK_WORDS), ("context", MAX_CONTEXT_WORDS)):
                words = len(row.get(field, "").split())
                if words > limit:
                    note(f"{field} has {words} words (limit {limit})")
            predict = row.get("predict", "")
            if not predict.rstrip().endswith("?"):
                block("predict is not a question, or answers itself after it")
            hints = row.get("hints") or []
            if len(hints) < 2:
                block("needs at least two hints")
            for hint in hints:
                if re.search(r"`[^`]*[=\[(][^`]*`|\breturn \w+[(\[]|\bdef \w+\(", hint):
                    block(f"a hint contains code: {hint!r}")
            body = self.body(row["file"], own[0]) if own else []
            if len(body) > MAX_BODY_LINES:
                note(f"the solution is {len(body)} lines (limit {MAX_BODY_LINES}): one thing?")
            shown = re.sub(r"\s", "", row.get("example", ""))
            for line in body:
                line = re.sub(r"\s", "", line)
                if len(line) > 12 and line in shown:
                    block("the example shows a line of the solution")
                    break

    def node(self, file, qualname):
        source = (self.root / "solutions" / file).read_text()
        node = ast.parse(source)
        for part in qualname.split("."):
            node = next((c for c in ast.iter_child_nodes(node)
                         if getattr(c, "name", None) == part), None)
            if node is None:
                return source, None
        return source, node

    def source(self, file, qualname):
        source, node = self.node(file, qualname)
        return "\n".join(source.splitlines()[node.lineno - 1:node.end_lineno]) if node else ""

    def body(self, file, qualname):
        source, node = self.node(file, qualname)
        if node is None:
            return []
        start = node.body[1] if ast.get_docstring(node) and len(node.body) > 1 else node.body[0]
        lines = source.splitlines()[start.lineno - 1:node.end_lineno]
        return [l for l in lines if l.strip() and not l.strip().startswith("#")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("course")
    parser.add_argument("--stage", type=int)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    critic = Critic(args.course, args.stage)
    critic.page()
    critic.reference()
    critic.template()
    critic.accept()
    critic.prefix()
    tally = "skipped" if args.quick else "%d/%d caught at their own stage" % critic.mutation()
    for level, stage, gate, text in sorted(critic.findings, key=lambda f: (f[0], f[1] or 0)):
        print(f"{level:5}  {'stage ' + str(stage) if stage else 'course':9} {gate:9}  {text}")
    blocks = sum(f[0] == "BLOCK" for f in critic.findings)
    print(f"\n{len(critic.lessons)} stages · mutations: {tally} · {blocks} blocking, "
          f"{len(critic.findings) - blocks} notes")
    return 1 if blocks else 0


if __name__ == "__main__":
    sys.exit(main())
