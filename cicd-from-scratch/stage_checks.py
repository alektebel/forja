"""One focused acceptance check per CI/CD From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage.
"""

import copy
import hashlib
import json
from fractions import Fraction

import world as w


def _raises(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return True
    return False


def _sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


# --- pipeline.py --------------------------------------------------------------

def s01():
    from pipeline import unknown_needs
    assert unknown_needs(w.JOBS) == []
    jobs = {"b": w.job(["a", "zz"]), "a": w.job(["ghost"]), "c": w.job()}
    assert unknown_needs(jobs) == [("a", "ghost"), ("b", "zz")], (
        "Each (job, need) whose need is not a job, sorted: %r" % (unknown_needs(jobs),))
    assert unknown_needs({}) == []


def s02():
    from pipeline import stuck_jobs
    assert stuck_jobs(w.JOBS) == []
    loop = {"a": w.job(["c"]), "b": w.job(["a"]), "c": w.job(["b"]), "free": w.job()}
    assert stuck_jobs(loop) == ["a", "b", "c"], "Every job on the cycle is stuck."
    assert stuck_jobs({"a": w.job(["a"])}) == ["a"], "A job that needs itself never starts."
    tail = {"a": w.job(["b"]), "b": w.job(["a"]), "deploy": w.job(["a"]), "ok": w.job()}
    assert stuck_jobs(tail) == ["a", "b", "deploy"], (
        "A job that needs a stuck job is stuck too, though it is on no cycle.")
    assert stuck_jobs({}) == []
    assert stuck_jobs({"c": w.job(["b"]), "b": w.job(["a"]), "a": w.job()}) == [], (
        "One pass is not enough when a job is listed before what it needs: repeat until "
        "nothing changes.")


def s03():
    from pipeline import topo_order
    assert topo_order(w.JOBS) == ["docs", "lint", "test", "build", "publish"], (
        "Ready jobs in name order: %r" % (topo_order(w.JOBS),))
    jobs = {"z": w.job(), "a": w.job(["z"]), "m": w.job(["z"]), "b": w.job(["a"])}
    assert topo_order(jobs) == ["z", "a", "b", "m"], (
        "After a, b is ready and sorts before m: %r" % (topo_order(jobs),))
    assert topo_order({}) == []
    assert _raises(ValueError, topo_order, {"a": w.job(["b"]), "b": w.job(["a"])}), (
        "A cycle has no order: raise ValueError.")


def s04():
    from pipeline import waves
    assert waves(w.JOBS) == [["docs", "lint", "test"], ["build"], ["publish"]]
    jobs = {"a": w.job(), "b": w.job(["a"]), "c": w.job(["b"]), "d": w.job(["a", "c"]),
            "e": w.job()}
    assert waves(jobs) == [["a", "e"], ["b"], ["c"], ["d"]], (
        "d needs a (wave 0) and c (wave 2): it is one wave after the latest. Got %r"
        % (waves(jobs),))
    assert waves({}) == []


def s05():
    from pipeline import outcomes
    everything = {name: True for name in w.JOBS}
    assert set(outcomes(w.JOBS, everything).values()) == {"success"}
    got = outcomes(w.JOBS, dict(everything, test=False))
    assert got == {"docs": "success", "lint": "success", "test": "failed",
                   "build": "skipped", "publish": "skipped"}, (
        "A failed job skips everything downstream, and only that: %r" % (got,))
    got = outcomes(w.JOBS, dict(everything, test=False, build=False))
    assert got["build"] == "skipped", (
        "A skipped job never ran, so it cannot be reported as failed.")
    assert outcomes(w.JOBS, dict(everything, publish=False))["publish"] == "failed"
    assert outcomes(w.JOBS, dict(everything, docs=False))["build"] == "success", (
        "docs is not needed by build.")


def s06():
    from pipeline import critical_path
    assert critical_path(w.JOBS) == (10, ["test", "build", "publish"]), (
        "test (6) then build (3) then publish (1). Got %r" % (critical_path(w.JOBS),))
    assert critical_path({"only": w.job(duration=7)}) == (7, ["only"])
    assert critical_path({}) == (0, [])
    tie = {"b": w.job(duration=5), "a": w.job(duration=5), "end": w.job(["a", "b"], 1)}
    assert critical_path(tie) == (6, ["a", "end"]), "Equal chains: the list that sorts first."
    wide = {"long": w.job(duration=50), "x": w.job(duration=1), "y": w.job(["x"], 1),
            "z": w.job(["y"], 1)}
    assert critical_path(wide) == (50, ["long"]), "Longest by seconds, not by number of jobs."


def s07():
    from pipeline import schedule
    assert schedule(w.JOBS, 5) == {"docs": (0, 4), "lint": (0, 2), "test": (0, 6),
                                   "build": (6, 9), "publish": (9, 10)}, (
        "With enough runners the pipeline ends at the critical path, 10s.")
    one = schedule(w.JOBS, 1)
    assert one == {"docs": (0, 4), "lint": (4, 6), "test": (6, 12), "build": (12, 15),
                   "publish": (15, 16)}, "One runner: jobs run one by one in name order: %r" % (one,)
    two = schedule(w.JOBS, 2)
    assert two == {"docs": (0, 4), "lint": (0, 2), "test": (2, 8), "build": (8, 11),
                   "publish": (11, 12)}, (
        "Two runners: test waits for the runner lint frees at second 2. Got %r" % (two,))
    assert max(end for _, end in schedule(w.JOBS, 3).values()) == 10, (
        "A third runner is enough; more would not help.")
    assert _raises(ValueError, schedule, {"a": w.job(["a"])}, 2)
    mixed = {"a": w.job(duration=1), "b": w.job(duration=10), "c": w.job(duration=1),
             "d": w.job(duration=1)}
    assert schedule(mixed, 2) == {"a": (0, 1), "b": (0, 10), "c": (1, 2), "d": (2, 3)}, (
        "b holds one runner for 10s, so c and d take turns on the other: %r"
        % (schedule(mixed, 2),))
    assert schedule({}, 2) == {}


# --- cache.py -----------------------------------------------------------------

def s08():
    from cache import digest
    assert digest(b"hello") == _sha(b"hello")
    assert digest(b"") == "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert digest(b"hello") != digest(b"hello\n"), "One byte changes the whole digest."
    assert digest(b"x").startswith("sha256:") and len(digest(b"x")) == 71


def s09():
    from cache import tree_digest
    files = {"b.py": b"two", "a.py": b"one"}
    want = _sha(("a.py\0%s\nb.py\0%s\n" % (_sha(b"one"), _sha(b"two"))).encode("utf-8"))
    assert tree_digest(files) == want, (
        "Sorted paths; each line is path + NUL + digest(content) + newline.")
    assert tree_digest({"a.py": b"one", "b.py": b"two"}) == want, "Dict order must not matter."
    assert tree_digest({"a.py": b"two", "b.py": b"one"}) != want, (
        "Swapping two files' contents is a different tree.")
    assert tree_digest({"c.py": b"one", "b.py": b"two"}) != want, "A rename changes the tree."
    assert tree_digest({}) == _sha(b"")
    assert tree_digest({"ab": b"", "c": b"x"}) != tree_digest({"a": b"", "bc": b"x"})


def s10():
    from cache import select_inputs
    got = select_inputs(w.FILES, ["src/*", "pyproject.toml"])
    assert sorted(got) == ["pyproject.toml", "src/app.py", "src/util.py"], sorted(got)
    assert got["src/app.py"] == w.FILES["src/app.py"], "Keep the contents."
    assert select_inputs(w.FILES, []) == {}, "No patterns selects nothing."
    assert sorted(select_inputs(w.FILES, ["*.md"])) == ["README.md", "docs/index.md"], (
        "fnmatch's * crosses slashes: *.md matches docs/index.md too.")
    assert sorted(select_inputs({"src/a/b.py": b"", "SRC/x.py": b""}, ["src/*"])) == ["src/a/b.py"], (
        "Matching is case-sensitive on every platform: use fnmatchcase.")
    assert sorted(select_inputs(w.FILES, ["docs/*", "docs/index.md"])) == ["docs/index.md"]


def s11():
    from cache import cache_key, tree_digest
    job = w.JOBS["test"]
    key = cache_key(job, w.FILES, {})
    inputs = {p: c for p, c in w.FILES.items() if p.startswith(("src/", "tests/"))}
    body = {"cmd": "pytest", "env": {"PYTHONHASHSEED": "0"},
            "inputs": tree_digest(inputs), "deps": {}}
    assert key == _sha(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")), (
        "digest of the JSON body described in the docstring.")
    assert cache_key(job, dict(w.FILES, **{"README.md": b"changed"}), {}) == key, (
        "A file the job does not declare must not change its key, or a README edit "
        "reruns the tests.")
    assert cache_key(job, dict(w.FILES, **{"src/app.py": b"changed"}), {}) != key
    assert cache_key(dict(job, cmd="pytest -x"), w.FILES, {}) != key, "The command is in the key."
    assert cache_key(dict(job, env={"PYTHONHASHSEED": "1"}), w.FILES, {}) != key, (
        "So is the environment.")
    two = dict(job, env={"A": "1", "B": "2"})
    assert cache_key(two, w.FILES, {}) == cache_key(dict(job, env={"B": "2", "A": "1"}), w.FILES, {})
    assert cache_key(job, w.FILES, {"lint": "sha256:aa"}) != key, (
        "The keys of the jobs it needs are in the key.")
    assert cache_key(job, w.FILES, {"a": "1", "b": "2"}) == cache_key(job, w.FILES, {"b": "2", "a": "1"})


def s12():
    from cache import plan
    first = plan(w.JOBS, w.FILES, {})
    assert first["run"] == ["build", "docs", "lint", "publish", "test"], "A cold cache runs everything."
    assert sorted(first["keys"]) == sorted(w.JOBS)
    warm = {key: True for key in first["keys"].values()}
    assert plan(w.JOBS, w.FILES, warm)["run"] == [], "The same commit again runs nothing."
    docs = plan(w.JOBS, dict(w.FILES, **{"docs/index.md": b"# New\n"}), warm)
    assert docs["run"] == ["docs"], "A docs change rebuilds docs only: %r" % (docs["run"],)
    readme = plan(w.JOBS, dict(w.FILES, **{"README.md": b"hi\n"}), warm)
    assert readme["run"] == [], "No job reads README.md."
    tests = plan(w.JOBS, dict(w.FILES, **{"tests/test_app.py": b"assert 1\n"}), warm)
    assert tests["run"] == ["build", "publish", "test"], (
        "build does not read tests/, but it needs test, so its key changes too, and "
        "publish after it. Got %r" % (tests["run"],))
    assert tests["keys"]["lint"] == first["keys"]["lint"]
    assert plan(w.JOBS, w.FILES, {first["keys"]["build"]: True})["run"] == [
        "docs", "lint", "publish", "test"]
    assert _raises(ValueError, plan, {"a": w.job(["b"]), "b": w.job(["a"])}, w.FILES, {}), (
        "A cycle has no keys: raise ValueError.")


# --- artifact.py --------------------------------------------------------------

def s13():
    from artifact import parse_ref
    assert parse_ref("app") == ("app", "latest", None), "No tag means latest."
    assert parse_ref("app:1.2") == ("app", "1.2", None)
    assert parse_ref("team/app:1.2") == ("team/app", "1.2", None)
    assert parse_ref("app@sha256:ab") == ("app", None, "sha256:ab"), (
        "A digest reference has no tag, and does not get latest.")
    assert parse_ref("app:1.2@sha256:ab") == ("app", "1.2", "sha256:ab")
    assert parse_ref("localhost:5000/app") == ("localhost:5000/app", "latest", None), (
        "The colon in localhost:5000 is a port. Only a colon after the last slash is a tag.")
    assert parse_ref("localhost:5000/app:1.2") == ("localhost:5000/app", "1.2", None)
    assert parse_ref("localhost:5000/app@sha256:ab") == ("localhost:5000/app", None, "sha256:ab")
    assert _raises(ValueError, parse_ref, ""), "An empty reference is an error."
    assert _raises(ValueError, parse_ref, ":1.2")


def s14():
    from artifact import push
    reg = w.registry()
    first = push(reg, "app", "release", b"build-1")
    assert first == _sha(b"build-1"), "Return the content's digest."
    assert reg["blobs"] == {first: b"build-1"} and reg["tags"] == {("app", "release"): first}
    second = push(reg, "app", "release", b"build-2")
    assert reg["tags"][("app", "release")] == second, "Pushing the tag again moves it."
    assert reg["blobs"][first] == b"build-1", (
        "The old content is still there under its digest. Tags move; digests never do.")
    assert push(reg, "app", "other", b"build-1") == first and len(reg["blobs"]) == 2, (
        "The same bytes have the same digest and are stored once.")
    push(reg, "api", "release", b"api-1")
    assert reg["tags"][("app", "release")] == second, "Tags belong to a repository."


def s15():
    from artifact import push, resolve
    reg = w.registry()
    one = push(reg, "app", "1.0", b"one")
    two = push(reg, "app", "latest", b"two")
    assert resolve(reg, "app:1.0") == one and resolve(reg, "app") == two
    assert resolve(reg, "app@" + one) == one
    assert resolve(reg, "app:latest@" + one) == one, (
        "When a reference has a digest, the digest wins and the tag is ignored.")
    assert _raises(LookupError, resolve, reg, "app:9.9"), "An unknown tag is a LookupError."
    assert _raises(LookupError, resolve, reg, "app@sha256:" + "0" * 64), (
        "A digest the registry does not hold is a LookupError too.")
    assert _raises(LookupError, resolve, reg, "api:1.0")


def s16():
    from artifact import deploy, push
    reg, envs = w.registry(), w.envs()
    one = push(reg, "app", "release", b"one")
    assert deploy(envs, reg, "staging", "app:release") == one, "Return the digest now running."
    assert envs["staging"] == {"ref": "app:release", "digest": one, "verified": False}
    assert envs["prod"]["digest"] is None, "Only the named environment changes."
    push(reg, "app", "release", b"two")
    assert envs["staging"]["digest"] == one, (
        "Moving the tag afterwards does not change what staging runs: the digest was "
        "pinned when it was deployed.")
    envs["staging"]["verified"] = True
    deploy(envs, reg, "staging", "app:release")
    assert envs["staging"]["verified"] is False, "A new deployment has not been verified yet."
    assert _raises(LookupError, deploy, envs, reg, "prod", "app:missing")
    assert envs["prod"]["digest"] is None, "A failed deploy leaves the environment alone."


def s17():
    from artifact import deploy, promote, push, resolve
    reg, envs = w.registry(), w.envs()
    tested = push(reg, "app", "release", b"tested")
    deploy(envs, reg, "staging", "app:release")
    assert _raises(ValueError, promote, envs, "staging", "prod"), (
        "Staging has not been verified: there is nothing to promote.")
    envs["staging"]["verified"] = True
    moved = push(reg, "app", "release", b"pushed-later")
    assert resolve(reg, "app:release") == moved != tested
    before = copy.deepcopy(envs)
    after = promote(envs, "staging", "prod")
    assert after["prod"]["digest"] == tested, (
        "Production gets the digest staging verified, not whatever the tag points at now.")
    assert after["prod"] == {"ref": "app:release", "digest": tested, "verified": False}, (
        "Verified in staging is not verified in prod.")
    assert envs == before, "Return a copy; do not change envs."
    assert after["staging"] == envs["staging"]
    assert _raises(ValueError, promote, w.envs(), "staging", "prod"), "Nothing deployed."


def s18():
    from artifact import next_version
    assert next_version("1.4.2", ["fix: handle empty body"]) == "1.4.3"
    assert next_version("1.4.2", ["feat: add export"]) == "1.5.0", "A minor bump resets patch."
    assert next_version("1.4.2", ["feat!: drop v1 API"]) == "2.0.0", "A major bump resets both."
    assert next_version("1.4.2", ["fix(api)!: rename field"]) == "2.0.0", "! works with a scope."
    assert next_version("1.4.2", ["fix: a", "feat(ui): b", "fix: c"]) == "1.5.0", (
        "Apply the largest bump once, not one bump per commit.")
    assert next_version("1.4.2", ["docs: typo", "chore: bump deps", "refactor: tidy"]) == "1.4.2", (
        "Commits that change no behaviour release nothing.")
    assert next_version("1.4.2", ["perf: cache lookups"]) == "1.4.3"
    assert next_version("1.4.2", ["feat: add export\n\nfix: mentioned in the body"]) == "1.5.0", (
        "The type is read from the first line only.")
    assert next_version("1.4.2", ["fix: x\n\nBREAKING CHANGE: config moved"]) == "2.0.0"
    assert next_version("1.4.2", ["docs: explain the BREAKING CHANGE: rule"]) == "1.4.2", (
        "BREAKING CHANGE: counts only at the start of a line.")
    assert next_version("1.4.2", ["feature: not a type"]) == "1.4.2", "Match the type exactly."
    assert next_version("0.9.9", ["fix: x"]) == "0.9.10", "Parts are numbers, not digits."
    assert next_version("1.4.2", []) == "1.4.2"


# --- flags.py -----------------------------------------------------------------

def _bucket(key, salt):
    return int(hashlib.sha256(("%s:%s" % (salt, key)).encode("utf-8")).hexdigest()[:8], 16) % 10000


def s19():
    from flags import bucket
    assert bucket("user-1", "checkout") == _bucket("user-1", "checkout"), (
        "sha256 of salt + ':' + key, first 8 hex digits as an int, modulo 10000.")
    assert all(0 <= bucket("u%d" % i, "s") < 10000 for i in range(200))
    assert bucket("user-1", "checkout") != bucket("user-1", "search"), (
        "The salt changes the bucket.")
    assert len({bucket("u%d" % i, "s") for i in range(200)}) > 150, "Buckets spread out."


def s20():
    from flags import in_rollout
    users = ["u%d" % i for i in range(2000)]
    assert not any(in_rollout(u, "f", 0) for u in users), "0% is nobody."
    assert all(in_rollout(u, "f", 100) for u in users), "100% is everybody."
    ten = {u for u in users if in_rollout(u, "f", 10)}
    twenty = {u for u in users if in_rollout(u, "f", 20)}
    assert len(ten) == sum(1 for u in users if _bucket(u, "f") < 1000), (
        "In when the bucket is below percent * 100.")
    assert ten < twenty, "Raising the percentage never removes a user who was already in."
    assert 150 < len(ten) < 250, "About a tenth of the users: %d" % len(ten)
    assert in_rollout("u1", "f", 50) == in_rollout("u1", "f", 50), "The same answer every time."


def s21():
    from flags import enabled
    flag = {"key": "checkout", "on": True, "deny": ["mallory"], "allow": ["alice"], "percent": 0}
    assert enabled(flag, "alice"), "An allowed user is in even at 0%."
    assert not enabled(flag, "bob")
    assert not enabled(dict(flag, percent=100), "mallory"), "A denied user is out even at 100%."
    assert enabled(dict(flag, percent=100), "bob")
    assert not enabled(dict(flag, on=False, percent=100), "alice"), (
        "The kill switch beats everything, the allow list included.")
    assert not enabled(dict(flag, allow=["mallory"], percent=100), "mallory"), (
        "Deny is checked before allow.")
    users = ["u%d" % i for i in range(2000)]
    half = dict(flag, percent=50)
    mine = {u for u in users if enabled(half, u)}
    assert mine == {u for u in users if _bucket(u, "checkout") < 5000}, (
        "The rollout is salted with the flag's key.")
    other = {u for u in users if enabled(dict(half, key="search"), u)}
    assert mine != other, "Two flags at 50% must not pick the same half of the users."


# --- rollout.py ---------------------------------------------------------------

def s22():
    from rollout import percentile
    values = list(range(1, 101))
    assert percentile(values, 99) == 99 and percentile(values, 50) == 50
    assert percentile(values, 100) == 100 and percentile(values, 1) == 1
    assert percentile(list(range(1, 201)), 100) == 200, "p100 is the maximum."
    assert percentile([30, 10, 20, 40], 50) == 20, "Sort first; rank ceil(0.5 * 4) is 2."
    assert percentile([30, 10, 20, 40], 51) == 30, "ceil(2.04) is rank 3."
    assert percentile([10, 20, 30], 99) == 30, "With 3 samples the p99 is the maximum."
    assert percentile([7], 50) == 7
    values = [5, 1, 3]
    percentile(values, 50)
    assert values == [5, 1, 3], "Do not sort the caller's list in place."
    assert _raises(ValueError, percentile, [], 99)
    assert percentile([1, 2, 3, 4], 75) == 3, "Exact arithmetic: rank 3, not a float's 4."


POLICY = {"min_requests": 100, "error_margin": Fraction(1, 100), "latency_factor": 2}


def s23():
    from rollout import canary_verdict
    base = w.window(10000, 100, [100] * 98 + [200, 200])
    assert canary_verdict(base, w.window(99, 0), POLICY) == "wait", (
        "Fewer than min_requests: no verdict yet, however good it looks.")
    assert canary_verdict(base, w.window(99, 99), POLICY) == "wait", (
        "And however bad: 99 requests are not evidence.")
    assert canary_verdict(base, w.window(100, 1), POLICY) == "promote"
    assert canary_verdict(base, w.window(1000, 20), POLICY) == "promote", (
        "2% against a baseline of 1% is exactly the 1% margin: not more than it.")
    assert canary_verdict(base, w.window(1000, 21), POLICY) == "rollback"
    assert canary_verdict(w.window(10000, 500), w.window(1000, 55), POLICY) == "promote", (
        "The site is having a bad hour (5%) and the canary is at 5.5%: compare with the "
        "baseline, not with a fixed number.")
    assert canary_verdict(w.window(0, 0), w.window(1000, 10), POLICY) == "promote", (
        "A baseline with no requests has an error rate of 0.")
    assert canary_verdict(w.window(0, 0), w.window(1000, 11), POLICY) == "rollback"
    slow = w.window(1000, 0, [100] * 98 + [401, 401])
    assert canary_verdict(base, slow, POLICY) == "rollback", (
        "p99 of 401 against a baseline p99 of 200 is more than twice.")
    edge = w.window(1000, 0, [100] * 98 + [400, 400])
    assert canary_verdict(base, edge, POLICY) == "promote", "Exactly twice is allowed."
    assert canary_verdict(w.window(10000, 100), slow, POLICY) == "promote", (
        "No baseline latencies: skip the latency rule.")
    outlier = w.window(1000, 0, [100] * 99 + [10000])
    assert canary_verdict(base, outlier, POLICY) == "promote", (
        "One slow request in a hundred is the maximum, not the p99.")
    assert canary_verdict(w.window(10000, 100, [100] * 99 + [10000]),
                          w.window(1000, 0, [100] * 98 + [250, 250]), POLICY) == "rollback", (
        "The baseline's p99 is 100, not its one outlier: 250 is more than twice that.")


def s24():
    from rollout import next_weight
    steps = [5, 25, 50, 100]
    assert next_weight(steps, 5, "promote") == 25 and next_weight(steps, 50, "promote") == 100
    assert next_weight(steps, 100, "promote") == 100, "The last step stays."
    assert next_weight(steps, 25, "wait") == 25
    assert next_weight(steps, 50, "rollback") == 0, "Rollback is to 0, not one step back."
    assert next_weight(steps, 0, "promote") == 5
    assert next_weight(steps, 10, "promote") == 25, "From an off-ladder weight, the next step up."


def s25():
    from rollout import run_canary
    steps = [5, 25, 50, 100]
    base = w.window(10000, 100)

    def healthy(weight):
        return base, w.window(weight * 100, weight)

    got = run_canary(steps, healthy, POLICY)
    assert got == {"result": "promoted", "history": [
        (5, "promote"), (25, "promote"), (50, "promote"), (100, "promote")]}, got

    def breaks_at_half(weight):
        return base, w.window(weight * 100, weight * (10 if weight >= 50 else 1))

    got = run_canary(steps, breaks_at_half, POLICY)
    assert got == {"result": "rolled-back", "history": [
        (5, "promote"), (25, "promote"), (50, "rollback")]}, (
        "Stop at the first rollback verdict: %r" % (got,))

    calls = []

    def quiet(weight):
        calls.append(weight)
        return base, w.window(10, 0)

    got = run_canary(steps, quiet, POLICY, max_checks=4)
    assert got == {"result": "timed-out", "history": [(5, "wait")] * 4}, got
    assert calls == [5, 5, 5, 5], "Observe once per check, at the current weight."
    assert len(run_canary(steps, quiet, POLICY)["history"]) == 20, "max_checks defaults to 20."

    seen = []

    def slow_start(weight):
        seen.append(weight)
        return base, w.window(10 if len(seen) < 3 else 1000, 0)

    got = run_canary([50, 100], slow_start, POLICY)
    assert got["history"] == [(50, "wait"), (50, "wait"), (50, "promote"), (100, "promote")]
    assert got["result"] == "promoted", "Promoted only after a promote verdict at the last step."


def s26():
    from rollout import cutover
    start = {"live": "blue", "idle": "green", "previous": None}
    switched = cutover(start, "switch")
    assert switched == {"live": "green", "idle": "blue", "previous": "blue"}
    assert start == {"live": "blue", "idle": "green", "previous": None}, "Return a new dict."
    assert cutover(start, "switch", healthy=False) == start, (
        "Never switch traffic to a colour that is not healthy.")
    assert cutover(switched, "rollback") == {"live": "blue", "idle": "green", "previous": None}, (
        "Rollback is instant because blue was never stopped.")
    assert cutover(start, "rollback") == start, "Nothing to roll back to."
    assert cutover(switched, "rollback", healthy=False)["live"] == "blue", (
        "healthy describes the idle colour on a switch; a rollback does not wait for it.")
    again = cutover(switched, "switch")
    assert again == {"live": "blue", "idle": "green", "previous": "green"}


def s27():
    from rollout import burn_rate
    slo = Fraction(999, 1000)
    assert burn_rate(slo, 1, 1000) == 1, "Errors at exactly the budget: burn rate 1."
    assert burn_rate(slo, 144, 10000) == Fraction(144, 10)
    assert burn_rate(slo, 0, 5000) == 0
    assert burn_rate(slo, 0, 0) == 0, "No traffic burns nothing; do not divide by zero."
    assert burn_rate(Fraction(99, 100), 1, 1000) == Fraction(1, 10), (
        "A looser SLO has a bigger budget, so the same errors burn it slower.")
    assert isinstance(burn_rate(slo, 1, 3), Fraction)


def s28():
    from rollout import burn_alert
    slo = Fraction(999, 1000)
    assert burn_alert(slo, (150, 10000), (15, 1000))
    assert not burn_alert(slo, (150, 10000), (0, 1000)), (
        "The last hour burned fast but the last five minutes are clean: it is over.")
    assert not burn_alert(slo, (10, 10000), (50, 1000)), (
        "A short spike with a quiet hour behind it is not yet worth a page.")
    assert not burn_alert(slo, (144, 10000), (144, 10000)), (
        "Exactly at the threshold is not above it.")
    assert not burn_alert(slo, (144, 10000), (150, 10000)), "The long window must be above too."
    assert not burn_alert(slo, (150, 10000), (144, 10000)), "And the short one."
    assert burn_alert(slo, (1449, 100000), (1449, 100000)), (
        "The default threshold is 14.4: a burn rate of 14.49 is above it.")
    assert burn_alert(slo, (7, 1000), (7, 1000), threshold=6)
    assert not burn_alert(slo, (0, 0), (0, 0))


# --- migrate.py ---------------------------------------------------------------

def _m(*ids):
    return [{"id": i, "checksum": "c" + i} for i in ids]


def s29():
    from migrate import pending
    assert pending(_m("001", "002", "003"), _m("001")) == ["002", "003"]
    assert pending(_m("001", "002"), _m("001", "002")) == []
    assert pending(_m("001", "002"), []) == ["001", "002"]
    assert pending([], []) == []
    edited = [{"id": "001", "checksum": "different"}]
    assert _raises(ValueError, pending, _m("001", "002"), edited), (
        "001 ran with another checksum: the file was edited after it was applied.")
    assert _raises(ValueError, pending, _m("002"), _m("001", "002")), (
        "001 was applied but its file is gone.")
    assert _raises(ValueError, pending, _m("001", "002", "003"), _m("001", "003")), (
        "002 was merged after 003 ran. Running it now would be out of order.")
    assert _raises(ValueError, pending, _m("001", "002", "003", "004"), _m("001", "003")), (
        "Still out of order when a later migration is pending as well.")
    assert pending(_m("001", "002", "003"), _m("002", "001")) == ["003"], (
        "The order of the applied list does not matter.")


def s30():
    from migrate import unsafe_ops
    in_use = {("users", "email"), ("users", "name")}
    ops = [
        {"op": "add_column", "table": "users", "column": "phone", "nullable": True},
        {"op": "drop_column", "table": "users", "column": "email"},
        {"op": "drop_column", "table": "users", "column": "legacy"},
        {"op": "rename_column", "table": "users", "column": "name", "to": "full_name"},
        {"op": "add_column", "table": "users", "column": "plan", "nullable": False},
        {"op": "add_column", "table": "users", "column": "tier", "nullable": False,
         "default": "free"},
        {"op": "add_index", "table": "users", "column": "email"},
        {"op": "drop_column", "table": "orders", "column": "email"},
    ]
    assert unsafe_ops(ops, in_use) == [1, 3, 4], (
        "Unsafe: dropping email and renaming name (the running code uses them), and a "
        "NOT NULL column with no default (old code inserts rows without it). Got %r"
        % (unsafe_ops(ops, in_use),))
    assert unsafe_ops(ops, set()) == [4], "With no column in use only the NOT NULL add is left."
    assert unsafe_ops([{"op": "add_column", "table": "t", "column": "c"}], in_use) == [], (
        "A column is nullable unless it says otherwise.")
    assert unsafe_ops([{"op": "add_column", "table": "t", "column": "c", "nullable": False,
                        "default": 0}], in_use) == [], "A default of 0 is a default."
    assert unsafe_ops([], in_use) == []


# --- release.py ---------------------------------------------------------------

def s31():
    from release import gate
    required = ["test", "lint"]
    assert gate(required, {"test": "success", "lint": "success"}) == "ready"
    assert gate(required, {"test": "success", "lint": "failed"}) == "blocked"
    assert gate(required, {"test": "success", "lint": "pending"}) == "pending"
    assert gate(required, {"test": "success"}) == "pending", (
        "A required check that never reported is not a pass.")
    assert gate(required, {"test": "failed"}) == "blocked", "Failed beats pending."
    assert gate(required, {"test": "success", "lint": "success", "docs": "failed"}) == "ready", (
        "A check that is not required cannot block.")
    assert gate([], {"docs": "failed"}) == "ready"


def s32():
    from release import release
    steps = [10, 50, 100]
    base = w.window(10000, 100)

    def good(weight):
        return base, w.window(weight * 100, weight)

    def bad(weight):
        return base, w.window(weight * 100, weight * 20)

    def setup():
        return {}, w.registry(), w.envs()

    cache, reg, envs = setup()
    first = release(w.JOBS, w.FILES, cache, reg, envs, "v1", w.build, lambda d: True,
                    good, POLICY, steps)
    want = _sha(w.build(w.FILES))
    assert first == {"ran": ["build", "docs", "lint", "publish", "test"], "digest": want,
                     "result": "released", "prod": want}, first
    assert envs["staging"]["verified"] is True and envs["prod"]["digest"] == want
    assert reg["tags"][("app", "v1")] == want

    again = release(w.JOBS, w.FILES, cache, reg, envs, "v1", w.build, lambda d: True,
                    good, POLICY, steps)
    assert again["ran"] == [], "The same commit again builds nothing: the cache was filled."

    files2 = dict(w.FILES, **{"src/app.py": b"def handler(event):\n    return 500\n"})
    second = release(w.JOBS, files2, cache, reg, envs, "v2", w.build, lambda d: True,
                     bad, POLICY, steps)
    assert second["ran"] == ["build", "lint", "publish", "test"], (
        "A source change does not rebuild the docs: %r" % (second["ran"],))
    assert second["result"] == "rolled-back" and second["prod"] == want, (
        "A canary that fails leaves production on the old digest: %r" % (second,))
    assert envs["prod"]["digest"] == want and envs["staging"]["digest"] == second["digest"]

    third = release(w.JOBS, files2, cache, reg, envs, "v2", w.build, lambda d: False,
                    good, POLICY, steps)
    assert third["result"] == "failed-staging" and third["prod"] == want, (
        "A failed smoke test stops before the canary.")
    assert envs["staging"]["verified"] is False

    seen = []

    def spy(digest):
        seen.append(digest)
        return True

    cache, reg, envs = setup()

    def moving(weight):
        reg["tags"][("app", "v3")] = _sha(b"someone-else")
        reg["blobs"][_sha(b"someone-else")] = b"someone-else"
        return base, w.window(weight * 100, weight)

    fourth = release(w.JOBS, w.FILES, cache, reg, envs, "v3", w.build, spy, moving,
                     POLICY, steps)
    assert seen == [want], "Smoke-test the digest that was pushed."
    assert fourth["prod"] == want, (
        "Someone moved the tag during the canary. Production must still get the digest "
        "that staging verified.")

    cache, reg, envs = setup()
    quiet = release(w.JOBS, w.FILES, cache, reg, envs, "v4", w.build, lambda d: True,
                    lambda weight: (base, w.window(1, 0)), POLICY, steps)
    assert quiet["result"] == "timed-out" and quiet["prod"] is None


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16,
          s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32]
