"""Check the parts of the course that a learner never edits.

    python3 validate_course.py      # pages match lessons.json, examples are true, checks pass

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
    """Each example runs with the names of every course file, as the page assumes."""
    sys.path.insert(0, str(where))
    given = {}
    for file in dict.fromkeys(lesson["file"][:-3] for lesson in LESSONS):
        given.update({k: v for k, v in vars(importlib.import_module(file)).items() if not k.startswith("_")})
    for lesson in LESSONS:
        names = {**given, **vars(importlib.import_module(lesson["file"][:-3]))}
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


def program(where):
    done = subprocess.run([sys.executable, "rag.py"], cwd=where, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    for needed in ("Chunking", "hybrid + reranker", "Tenants", "not in collection"):
        assert needed in done.stdout, f"rag.py printed no line with {needed!r}"
    fresh = subprocess.run([sys.executable, "rag.py"], cwd=ROOT, capture_output=True, text=True)
    assert "Not yet: stage 1" in fresh.stdout, fresh.stdout + fresh.stderr
    return done.stdout


if __name__ == "__main__":
    where = _solved()
    print(f"{pages()} stage pages match lessons.json")
    print(f"{examples(where)} examples are true")
    print(f"{checks(where)} checks pass on the solutions, and the templates start at stage 1")
    print("rag.py runs on the solutions:\n" + program(where))
    shutil.rmtree(where)
