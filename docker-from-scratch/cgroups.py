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
    raise NotImplementedError("stage 22")


def throttle(demands, quota):
    """(time granted per period, number of periods that were throttled).

    demands[i] is the CPU time the container wants to start in period i.
    Each period it may run for at most `quota`. Work it could not do is
    carried into the next period, on top of that period's own demand. A
    period is throttled when work is left over at its end.
    """
    raise NotImplementedError("stage 23")


def charge(groups, name, amount):
    """Charge memory to a cgroup and every cgroup above it, or to none.

    groups maps a name to {"parent", "limit", "usage"}; limit None is no
    limit. Walk from `name` up through the parents. If the charge would
    put any of them over its limit, raise OutOfMemory naming the first such
    group found on the way up, and change nothing. Otherwise add the amount
    to the usage of each.
    """
    raise NotImplementedError("stage 24")


def oom_victim(processes, limit):
    """The pid the OOM killer picks, or None if nothing may be killed.

    Each process is {"pid", "rss", "oom_score_adj"}. Its score is
    rss * 1000 // limit + oom_score_adj. A process whose oom_score_adj is
    -1000 is never killed. The highest score dies; on a tie, the lowest
    pid.
    """
    raise NotImplementedError("stage 25")
