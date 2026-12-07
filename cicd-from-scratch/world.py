"""The provided repository, pipeline and registry. Nothing here is an exercise.

    JOBS      a small pipeline: lint and test feed build, docs stands alone
    FILES     the repository at one commit, path -> bytes
    build()   the "compiler": turns the source files into one artifact
    registry()  an empty image registry
    envs()    staging and prod, with nothing deployed

Time is an integer number of seconds. Nothing reads a clock or the network.
"""

import hashlib

JOBS = {
    "lint": {"needs": [], "duration": 2, "cmd": "ruff check src",
             "env": {}, "inputs": ["src/*", "ruff.toml"]},
    "test": {"needs": [], "duration": 6, "cmd": "pytest",
             "env": {"PYTHONHASHSEED": "0"}, "inputs": ["src/*", "tests/*"]},
    "build": {"needs": ["lint", "test"], "duration": 3, "cmd": "python -m build",
              "env": {}, "inputs": ["src/*", "pyproject.toml"]},
    "docs": {"needs": [], "duration": 4, "cmd": "mkdocs build",
             "env": {}, "inputs": ["docs/*", "mkdocs.yml"]},
    "publish": {"needs": ["build"], "duration": 1, "cmd": "twine upload",
                "env": {}, "inputs": []},
}

FILES = {
    "src/app.py": b"def handler(event):\n    return 200\n",
    "src/util.py": b"def clamp(x, lo, hi):\n    return max(lo, min(hi, x))\n",
    "tests/test_app.py": b"def test_handler():\n    assert True\n",
    "docs/index.md": b"# App\n",
    "mkdocs.yml": b"site_name: app\n",
    "pyproject.toml": b"[project]\nname = 'app'\n",
    "ruff.toml": b"line-length = 100\n",
    "README.md": b"An app.\n",
}


def job(needs=(), duration=1, cmd="true", env=None, inputs=()):
    return {"needs": list(needs), "duration": duration, "cmd": cmd,
            "env": dict(env or {}), "inputs": list(inputs)}


def build(files):
    """The artifact for a set of source files: deterministic bytes."""
    hasher = hashlib.sha256()
    for path in sorted(files):
        if path.startswith("src/") or path == "pyproject.toml":
            hasher.update(path.encode("utf-8") + b"\0" + files[path] + b"\0")
    return b"artifact:" + hasher.hexdigest().encode("ascii")


def registry():
    """An empty registry: blobs by digest, and tags that point at digests."""
    return {"blobs": {}, "tags": {}}


def envs():
    """Two environments with nothing deployed."""
    return {"staging": {"ref": None, "digest": None, "verified": False},
            "prod": {"ref": None, "digest": None, "verified": False}}


def window(requests, errors, latencies=()):
    """What a monitoring system reports for one group of servers."""
    return {"requests": requests, "errors": errors, "latencies": list(latencies)}
