"""Cgroups: how much of the machine a container may use.

Namespaces decide what a process can see. Cgroups decide how much it can
take. CPU is rationed in time slices, so going over the limit means being
paused. Memory cannot be taken back once given, so going over the limit
means being killed.

DESIGN DECISION — why is a CPU limit a quota per period?
The kernel cannot give a process "half a core". It can let it run 50ms out
of every 100ms. A request that needs 60ms of CPU then takes 110ms of wall
time, which is the latency spike a CPU limit causes with no warning in the
usage graph.
"""

from fractions import Fraction

from world import OutOfMemory


def cpu_quota(cpus, period=100000):
    """Microseconds of CPU allowed per period for a --cpus value.

    cpus is a string such as "1.5" or "0.5". The quota is cpus * period,
    exactly, rounded down. Raise ValueError when cpus is not a positive
    number.
    """
    try:
        amount = Fraction(cpus)
    except (ValueError, ZeroDivisionError):
        raise ValueError("bad --cpus %r" % (cpus,))
    if amount <= 0:
        raise ValueError("--cpus must be positive")
    return int(amount * period)


def throttle(demands, quota):
    """(time granted per period, number of periods that were throttled).

    demands[i] is the CPU time the container wants to start in period i.
    Each period it may run for at most `quota`. Work it could not do is
    carried into the next period, on top of that period's own demand. A
    period is throttled when work is left over at its end.
    """
    granted = []
    throttled = 0
    backlog = 0
    for demand in demands:
        want = demand + backlog
        ran = min(want, quota)
        backlog = want - ran
        granted.append(ran)
        if backlog > 0:
            throttled += 1
    return granted, throttled


def charge(groups, name, amount):
    """Charge memory to a cgroup and every cgroup above it, or to none.

    groups maps a name to {"parent", "limit", "usage"}; limit None is no
    limit. Walk from `name` up through the parents. If the charge would
    put any of them over its limit, raise OutOfMemory naming the first such
    group found on the way up, and change nothing. Otherwise add the amount
    to the usage of each.
    """
    chain = []
    current = name
    while current is not None:
        chain.append(current)
        current = groups[current]["parent"]
    for item in chain:
        group = groups[item]
        if group["limit"] is not None and group["usage"] + amount > group["limit"]:
            raise OutOfMemory(item)
    for item in chain:
        groups[item]["usage"] += amount


def oom_victim(processes, limit):
    """The pid the OOM killer picks, or None if nothing may be killed.

    Each process is {"pid", "rss", "oom_score_adj"}. Its score is
    rss * 1000 // limit + oom_score_adj. A process whose oom_score_adj is
    -1000 is never killed. The highest score dies; on a tie, the lowest
    pid.
    """
    best = None
    for item in processes:
        if item["oom_score_adj"] == -1000:
            continue
        score = item["rss"] * 1000 // limit + item["oom_score_adj"]
        if best is None or (score, -item["pid"]) > (best[0], -best[1]):
            best = (score, item["pid"])
    return best[1] if best else None
