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
    raise NotImplementedError("stage 1")


def stuck_jobs(jobs):
    """Sorted names of the jobs that can never start.

    A job is stuck when it is on a cycle, including needing itself, or when
    it needs a stuck job. Repeatedly release every job whose needs are all
    released; whatever is left is stuck.
    """
    raise NotImplementedError("stage 2")


def topo_order(jobs):
    """Every job once, each after all the jobs it needs.

    Among the jobs that are ready, take the name that sorts first. Raise
    ValueError if any job is stuck.
    """
    raise NotImplementedError("stage 3")


def waves(jobs):
    """Lists of jobs that can run at the same time, in order.

    A job with no needs is in wave 0. Any other job is one wave after the
    latest wave among its needs. Each wave is sorted by name.
    """
    raise NotImplementedError("stage 4")


def outcomes(jobs, passes):
    """{job: "success" | "failed" | "skipped"} for one pipeline run.

    passes[job] says whether the job would pass if it ran. A job runs only
    when every job it needs succeeded; otherwise it is skipped and never
    gets the chance to fail.
    """
    raise NotImplementedError("stage 5")


def critical_path(jobs):
    """(seconds, [job names]) for the longest chain of needs.

    With unlimited runners the pipeline takes exactly this long: the sum of
    the durations along the slowest chain. Between chains of equal length
    take the one whose list of names sorts first.
    """
    raise NotImplementedError("stage 6")


def schedule(jobs, runners):
    """{job: (start, end)} when only `runners` jobs can run at once.

    Start at second 0. Whenever a runner is free, give it the ready job
    whose name sorts first; a job is ready when everything it needs has
    ended. Then jump to the next second at which a job ends.
    """
    raise NotImplementedError("stage 7")
