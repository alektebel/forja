"""The release, end to end: from a commit to production, or safely not.

Every piece you wrote has one job in this chain. The cache decides what to
build, the registry pins what was built, staging verifies it, the canary
lets production traffic judge it, and promotion moves the digest that
passed. If any link says no, production keeps running what it had.
"""

from artifact import deploy, promote, push
from cache import plan
from rollout import run_canary


def gate(required, statuses):
    """"ready", "pending" or "blocked" for a merge or deploy gate.

    required is a list of check names. statuses maps a check name to
    "success", "failed" or "pending". Blocked when any required check
    failed. Otherwise pending when any required check is pending or has not
    reported at all. Ready only when every required check succeeded. Checks
    that are not required never matter.
    """
    seen = [statuses.get(name, "pending") for name in required]
    if "failed" in seen:
        return "blocked"
    if "pending" in seen:
        return "pending"
    return "ready"


def release(jobs, files, cache, registry, envs, tag, build, smoke, observe,
            policy, steps):
    """Take one commit to production. Return a report dict.

    1. plan(jobs, files, cache); add every key to `cache` (as True). The
       report's "ran" is the plan's "run" list.
    2. push(registry, "app", tag, build(files)); the report's "digest".
    3. deploy to "staging" by "app:" + tag, then set its verified to
       smoke(digest). If the smoke test fails the result is
       "failed-staging" and nothing else happens.
    4. run_canary(steps, observe, policy). If it is promoted, promote
       staging to prod in `envs` and the result is "released". Otherwise
       the result is the canary's result and prod is untouched.
    The report is {"ran", "digest", "result", "prod"}, where "prod" is the
    digest production runs afterwards.
    """
    step = plan(jobs, files, cache)
    for key in step["keys"].values():
        cache[key] = True
    pinned = push(registry, "app", tag, build(files))
    deploy(envs, registry, "staging", "app:" + tag)
    envs["staging"]["verified"] = bool(smoke(pinned))
    if not envs["staging"]["verified"]:
        result = "failed-staging"
    else:
        canary = run_canary(steps, observe, policy)
        if canary["result"] == "promoted":
            envs.update(promote(envs, "staging", "prod"))
            result = "released"
        else:
            result = canary["result"]
    return {"ran": step["run"], "digest": pinned, "result": result,
            "prod": envs["prod"]["digest"]}
