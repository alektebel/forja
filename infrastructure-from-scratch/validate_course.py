"""Check the parts of the course that a learner never edits.

The simulated world must do what its docstrings say, and the stage pages must match
lessons.json. The critic (.claude/skills/stage-critic) does the rest.
"""

import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT.parent), str(ROOT)]


def world():
    from world import Database, Link, Replica, Sim, Stuck, Unavailable
    sim, order = Sim(), []

    async def nap(name, seconds, fails=False):
        await sim.sleep(seconds)
        order.append((name, sim.now))
        if fails:
            raise Unavailable(name)
        return name

    async def two():
        a, b = sim.start(nap("a", 2)), sim.start(nap("b", 1))
        return await a, await b
    assert sim.run(two()) == ("a", "b") and order == [("b", 1.0), ("a", 2.0)], "tasks overlap"

    def error(work, kind):
        try:
            sim.run(work)
        except kind:
            return True
        return False
    start = sim.now
    assert error(sim.within(1, nap("slow", 5)), Unavailable) and sim.now == start + 1, "within"
    start = sim.now
    got = sim.run(sim.first(2, [nap("x", 3), nap("y", 1, True), nap("z", 2)]))
    assert sorted(got) == ["x", "z"] and sim.now == start + 3, "first skips failures"
    assert error(sim.first(2, [nap("x", 1), nap("y", 1, True)]), Unavailable), "first can fail"

    async def forever():
        await sim.event()
    assert error(forever(), Stuck), "a hang is reported"

    database = Database(sim, {"a": Link("u")}, limit=1)
    assert sim.run(database.read("a")) == Link("u") and database.open == 0, "read closes"
    database.down = True
    assert error(database.read("a"), Unavailable), "a dead database fails"
    replica = Replica(sim, "r")
    sim.run(replica.write("k", ((2, "a"), "new")))
    sim.run(replica.write("k", ((1, "a"), "old")))
    assert sim.run(replica.read("k")) == ((2, "a"), "new"), "a replica keeps the newest"
    return 8


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("infrastructure-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


if __name__ == "__main__":
    print(f"{world()} rules of the simulated world hold")
    print(f"{pages()} stage pages match lessons.json")
