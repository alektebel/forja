"""Check the parts of the course that a learner never edits.

    python3 validate_course.py          # pages, examples, the checks on the solutions
    python3 validate_course.py torch    # also bench.py --quick in two real processes

The critic (.claude/skills/stage-critic) plants bugs and does the rest.
"""

import doctest
import importlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
LESSONS = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))


def _solved():
    """A copy of the course with the solutions over the templates."""
    where = pathlib.Path(tempfile.mkdtemp())
    for path in ROOT.glob("*.py"):
        shutil.copy(path, where)
    shutil.copy(ROOT / "lessons.json", where)
    for path in (ROOT / "solutions").glob("*.py"):
        shutil.copy(path, where)
    return where


def pages():
    sys.path.insert(0, str(ROOT.parent))
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    course = load(ROOT.name)
    assert len(LESSONS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(LESSONS)
    return len(LESSONS)


def examples(where):
    sys.path.insert(0, str(where))
    import devices
    for lesson in LESSONS:
        names = {"FakeGPU": devices.FakeGPU, **vars(importlib.import_module(lesson["file"][:-3]))}
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", names, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(LESSONS)


def checks(where):
    done = subprocess.run([sys.executable, "check.py", "--all"], cwd=where, capture_output=True, text=True)
    assert done.returncode == 0 and f"{len(LESSONS)}/{len(LESSONS)} passing" in done.stdout, done.stdout
    fresh = subprocess.run([sys.executable, "check.py"], cwd=ROOT, capture_output=True, text=True)
    assert "not implemented yet" in fresh.stdout and "Next: stage 1 " in fresh.stdout, fresh.stdout
    return len(LESSONS)


def bench(where):
    done = subprocess.run([sys.executable, "bench.py", "--quick"], cwd=where, capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = [line for line in done.stdout.splitlines() if line.strip()]
    for needed in ("one way, GPU 0 -> GPU 1", "all-reduce", "24 layers by speed"):
        assert any(needed in line for line in lines), f"bench.py printed no line with {needed!r}"
    fresh = subprocess.run([sys.executable, "bench.py", "--quick"], cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert "Not yet: stage 1, elapsed in timing.py" in fresh.stdout, fresh.stdout + fresh.stderr
    return "\n".join(lines)


if __name__ == "__main__":
    where = _solved()
    print(f"{pages()} stage pages match lessons.json")
    print(f"{examples(where)} examples are true")
    print(f"{checks(where)} checks pass on the solutions, and the templates start at stage 1")
    if "torch" in sys.argv:
        print("bench.py --quick runs in two processes:\n" + bench(where))
