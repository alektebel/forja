"""Checks the course itself, not your code:

    python3 validate_course.py

1. the solution passes every stage, and the template stops at stage 1;
2. every planted bug in _build/bugs.py is caught, at its own stage; every accepted variant passes;
3. the stage pages match lessons.json, and lessons.json matches the functions of gemm.c.
"""

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "_build"))
SOLUTION = (ROOT / "solutions" / "gemm.c").read_text()


def run(source, stages=None):
    """check.py on this gemm.c: the (first stage not passing, its line) or (None, "")."""
    with tempfile.TemporaryDirectory() as work:
        work = pathlib.Path(work)
        for name in ("check.py", "stage_checks.py", "build.py", "harness.c", "gemm.h", "lessons.json"):
            shutil.copy(ROOT / name, work / name)
        (work / "gemm.c").write_text(source)
        out = subprocess.run([sys.executable, "check.py", *map(str, stages or [])], cwd=work,
                             capture_output=True, text=True, timeout=300).stdout
    out = re.sub(r"\x1b\[[0-9;]*m", "", out)
    bad = re.search(r"[✗·]\s+(\d+)\.", out)
    return (int(bad.group(1)), out) if bad else (None, out)


def ladder():
    first, out = run(SOLUTION)
    assert first is None and "16/16 passing" in out, "the solution does not pass:\n" + out
    first, out = run((ROOT / "gemm.c").read_text())
    assert first == 1 and "not implemented yet" in out, "the template should stop at stage 1:\n" + out


def bugs():
    from bugs import ACCEPTED, BUGS

    def one(row, wrong):
        stage, about, old, new = row
        assert SOLUTION.count(old) == 1, f"bug {about!r}: its text is not in the solution once"
        first, out = run(SOLUTION.replace(old, new), range(1, stage + 1))
        if wrong and first != stage:
            return f"stage {stage}: {about!r} " + ("is not caught" if first is None else f"is caught at {first}")
        if not wrong and first is not None:
            return f"stage {stage}: the correct {about!r} fails at {first}"
        return None
    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(lambda r: one(r, True), BUGS)) + list(pool.map(lambda r: one(r, False), ACCEPTED))
    problems = [f for f in found if f]
    assert not problems, "\n".join(problems)
    return len(BUGS), len(ACCEPTED)


def pages():
    sys.path.insert(0, str(ROOT.parent))
    from codecraft.guide import guide_path, render_stage
    from codecraft.manifests import load
    course = load("gemm-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = re.findall(r"^\w[\w ]*?\s+(\w+)\([^)]*\)\s*\{", SOLUTION, re.M)
    assert names == [lesson["target"] for lesson in lessons], f"functions {names} and lessons differ"
    for n in range(1, len(lessons) + 1):
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale; run _build/make.sh")
    return len(lessons)


if __name__ == "__main__":
    ladder()
    print("the solution passes all 16 stages; the template stops at stage 1")
    print("%d planted bugs caught at their own stage, %d correct variants accepted" % bugs())
    print(f"{pages()} stage pages match lessons.json")
