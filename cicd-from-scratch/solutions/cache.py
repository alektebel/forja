"""Build caching: never do the same work twice, and never skip work that changed.

A cache key is a promise: two runs with the same key would produce the same
output. Put too little in the key and you ship a stale build. Put too much
in and a README edit rebuilds the world.

DESIGN DECISION — why hash content and not timestamps?
A fresh checkout gives every file a new modification time. Content hashes
are the same on every machine, so a cache built on one runner is valid on
all of them.
"""

import fnmatch
import hashlib
import json


def digest(data):
    """"sha256:" followed by the hex sha256 of the bytes."""
    return "sha256:" + hashlib.sha256(data).hexdigest()


def tree_digest(files):
    """One digest for a set of files, {path: bytes}.

    For each path in sorted order, take path + "\\0" + digest(content) +
    "\\n", join them, encode as UTF-8 and digest the result. Renaming a file
    changes the answer; the order the dict was built in does not.
    """
    lines = "".join("%s\0%s\n" % (path, digest(files[path])) for path in sorted(files))
    return digest(lines.encode("utf-8"))


def select_inputs(files, patterns):
    """{path: bytes} for the files matching any pattern.

    Patterns use fnmatch.fnmatchcase, so "src/*" matches "src/a/b.py" as
    well as "src/a.py".
    """
    return {path: content for path, content in files.items()
            if any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)}


def cache_key(job, files, dep_keys):
    """The key under which this job's output is cached.

    digest of json.dumps(..., sort_keys=True, separators=(",", ":")) over
        {"cmd": the command, "env": the env dict,
         "inputs": tree_digest of the job's selected input files,
         "deps": dep_keys}
    where dep_keys maps each needed job to its key. A file the job does not
    declare as an input must not change the key.
    """
    body = {"cmd": job["cmd"], "env": job["env"],
            "inputs": tree_digest(select_inputs(files, job["inputs"])),
            "deps": dep_keys}
    return digest(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def plan(jobs, files, cache):
    """{"keys": {job: key}, "run": [jobs to run]} for one commit.

    Compute every job's key in dependency order, passing the keys of the
    jobs it needs. A job runs when its key is not in `cache`. "run" is
    sorted by name. A job downstream of a changed job has a new key too.
    """
    keys = {}
    remaining = set(jobs)
    while remaining:
        ready = sorted(name for name in remaining
                       if all(need in keys for need in jobs[name]["needs"]))
        if not ready:
            raise ValueError("cycle")
        for name in ready:
            keys[name] = cache_key(jobs[name], files,
                                   {need: keys[need] for need in jobs[name]["needs"]})
            remaining.discard(name)
    return {"keys": keys, "run": sorted(name for name in jobs if keys[name] not in cache)}
