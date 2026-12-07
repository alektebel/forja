"""One run, start to finish: what `terraform apply` does when you press enter.

Lock, read, refresh, plan, check, apply, write, unlock. Each step protects
the next: the lock makes the read safe, the refresh makes the plan true, the
guard makes the apply allowed, and the write happens even when the apply
failed, because the cloud changed either way.
"""

import copy

from apply import apply
from plan import guard, plan, sequence, summary
from statefile import lock, refresh, save, unlock


def run(cloud, backend, config, schemas, variables, who):
    """Apply a configuration through the backend. Return a report.

    1. lock the backend for `who`. Whatever happens next, unlock it.
    2. Work on a refreshed copy of backend["state"], remembering the
       serial you read.
    3. plan, guard, then sequence against that state.
    4. apply, then save the state with the serial from step 2. Save even
       when apply reported an error.
    The report is {"summary": summary of the plan, "done", "error"} with
    the last two taken from apply.
    """
    lock(backend, who)
    try:
        serial = backend["serial"]
        state = refresh(cloud, copy.deepcopy(backend["state"]))
        steps = plan(config, state, schemas, variables)
        guard(steps, config)
        ops = sequence(steps, config, state)
        result = apply(cloud, state, config, variables, ops)
        save(backend, state, serial)
    finally:
        unlock(backend, who)
    return {"summary": summary(steps), "done": result["done"], "error": result["error"]}
