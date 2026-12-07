"""A pipeline is a graph of jobs, and the graph decides everything.

Each job names the jobs it needs. From that alone you can tell whether the
pipeline can run at all, what may run at the same time, what must be skipped
after a failure, and how long the whole thing takes however many runners you
buy.

DESIGN DECISION — why sort every tie by name?
Two jobs are often ready at the same moment. If the order depended on how a
dict happened to be built, the same commit would produce different logs on
different days. Every choice here is broken by job name.
"""


def unknown_needs(jobs):
    """Sorted (job, need) pairs where a job needs a job that does not exist."""
    return sorted((name, need) for name, spec in jobs.items()
                  for need in spec["needs"] if need not in jobs)


def stuck_jobs(jobs):
    """Sorted names of the jobs that can never start.

    A job is stuck when it is on a cycle, including needing itself, or when
    it needs a stuck job. Repeatedly release every job whose needs are all
    released; whatever is left is stuck.
    """
    released = set()
    changed = True
    while changed:
        changed = False
        for name, spec in jobs.items():
            if name not in released and all(need in released for need in spec["needs"]):
                released.add(name)
                changed = True
    return sorted(set(jobs) - released)


def topo_order(jobs):
    """Every job once, each after all the jobs it needs.

    Among the jobs that are ready, take the name that sorts first. Raise
    ValueError if any job is stuck.
    """
    if stuck_jobs(jobs):
        raise ValueError("cycle through %s" % ", ".join(stuck_jobs(jobs)))
    order = []
    while len(order) < len(jobs):
        ready = sorted(name for name, spec in jobs.items()
                       if name not in order and all(need in order for need in spec["needs"]))
        order.append(ready[0])
    return order


def waves(jobs):
    """Lists of jobs that can run at the same time, in order.

    A job with no needs is in wave 0. Any other job is one wave after the
    latest wave among its needs. Each wave is sorted by name.
    """
    level = {}
    for name in topo_order(jobs):
        level[name] = 1 + max((level[need] for need in jobs[name]["needs"]), default=-1)
    result = [[] for _ in range(max(level.values(), default=-1) + 1)]
    for name in sorted(level):
        result[level[name]].append(name)
    return result


def outcomes(jobs, passes):
    """{job: "success" | "failed" | "skipped"} for one pipeline run.

    passes[job] says whether the job would pass if it ran. A job runs only
    when every job it needs succeeded; otherwise it is skipped and never
    gets the chance to fail.
    """
    result = {}
    for name in topo_order(jobs):
        if any(result[need] != "success" for need in jobs[name]["needs"]):
            result[name] = "skipped"
        else:
            result[name] = "success" if passes[name] else "failed"
    return result


def critical_path(jobs):
    """(seconds, [job names]) for the longest chain of needs.

    With unlimited runners the pipeline takes exactly this long: the sum of
    the durations along the slowest chain. Between chains of equal length
    take the one whose list of names sorts first.
    """
    best = {}
    for name in topo_order(jobs):
        before = min(((-best[need][0], best[need][1]) for need in jobs[name]["needs"]),
                     default=(0, []))
        best[name] = (-before[0] + jobs[name]["duration"], before[1] + [name])
    if not best:
        return (0, [])
    total, path = min((-total, path) for total, path in best.values())
    return (-total, path)


def schedule(jobs, runners):
    """{job: (start, end)} when only `runners` jobs can run at once.

    Start at second 0. Whenever a runner is free, give it the ready job
    whose name sorts first; a job is ready when everything it needs has
    ended. Then jump to the next second at which a job ends.
    """
    if stuck_jobs(jobs):
        raise ValueError("stuck jobs")
    times = {}
    now = 0
    while len(times) < len(jobs):
        running = sum(1 for _, end in times.values() if end > now)
        ready = sorted(name for name, spec in jobs.items() if name not in times
                       and all(need in times and times[need][1] <= now
                               for need in spec["needs"]))
        for name in ready[:runners - running]:
            times[name] = (now, now + jobs[name]["duration"])
        now = min(end for _, end in times.values() if end > now)
    return times
