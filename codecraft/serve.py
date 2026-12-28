#!/usr/bin/env python3
"""codecraft web — the skill tree and the next action, in a browser.

A local view over the same engine the CLI uses. It runs the same checkers,
reads the same curriculum, and shows the exact command to run in your terminal:
the CLI is the interface, this is the map. The local page can also run one
stage from its line; the static mirror only copies that command.

    python3 codecraft/serve.py            # http://127.0.0.1:8766
    python3 codecraft/serve.py --json     # print the state and exit
    python3 codecraft/serve.py --port 9000 --open

Nothing here writes `profile.json` or `history.jsonl`; runs are not recorded.
"""

import argparse
import ast
import datetime
import http.server
import importlib.util
import json
import os
import sys
import threading
import time
import traceback
import webbrowser
from urllib.parse import parse_qs, urlparse

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from codecraft import contract, logos, manifests, progress, showcase, store, workspace
    from codecraft import path as pathmod
else:                                                           # pragma: no cover
    from . import contract, logos, manifests, progress, showcase, store, workspace
    from . import path as pathmod

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")

MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
        ".js": "application/javascript; charset=utf-8", ".mjs": "application/javascript; charset=utf-8", ".svg": "image/svg+xml",
        ".json": "application/json; charset=utf-8", ".ico": "image/x-icon"}

# /api/events answers immediately with the events since a sequence number.
# The page waits a couple of seconds before asking again; a held request would
# occupy the browser's connection slot and delay a stage-run POST behind it.
POLL_TIMEOUT = 25.0
# Events older than this are dropped from the queue: a viewer that reconnects
# wants the current state, not a replay of stale runs.
EVENT_TTL = 120.0

_lock = threading.Lock()
_run_lock = threading.Lock()
_events: list = []          # [{...run event...}], newest last, TTL-pruned
_wake = threading.Condition(_lock)
_seq = 0


def _prune_locked(now: float) -> None:
    global _events
    _events = [e for e in _events if now - e["ts"] <= EVENT_TTL]


def publish_run(event: dict) -> dict:
    """Record one checker run (from `cz publish` or anything else) for the page."""
    global _seq
    now = time.time()
    with _lock:
        _seq += 1
        event = dict(event)
        event["ts"] = now
        event["seq"] = _seq
        _prune_locked(now)
        _events.append(event)
        _wake.notify_all()
    return event


def events_since(since: float, timeout: float = POLL_TIMEOUT) -> list:
    """Run events newer than `since` (a client-visible seq), blocking briefly."""
    deadline = time.monotonic() + timeout
    with _lock:
        while True:
            _prune_locked(time.time())
            fresh = [e for e in _events if e["seq"] > since]
            if fresh or time.monotonic() >= deadline:
                return fresh
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return []
            _wake.wait(remaining)


def recent_events(limit: int = 20) -> list:
    with _lock:
        _prune_locked(time.time())
        return list(_events[-limit:])


def _course(course_name: str) -> dict:
    courses = {c["name"]: c for c in manifests.discover()}
    course = courses.get(course_name)
    if course is None:
        raise KeyError(f"unknown course: {course_name}")
    return course


def _stage(course: dict, stage: int) -> dict:
    if stage not in course["stages"]:
        ids = sorted(course["stages"])
        have = f"{ids[0]}..{ids[-1]}" if ids else "none"
        raise ValueError(f"{course['name']} has stages {have} — no stage {stage}")
    return course["stages"][stage]


def _target_ranges(text: str, target: str) -> list:
    """Line ranges for the function(s) `target` names.

    `lessons.json` uses both plain names (`evaluate`) and dotted methods
    (`S3.put_object`, `S3.put_object / S3.get_object`). The ranges let the
    page point at the exact function a stage asks the learner to edit.
    """
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    ranges = []
    for raw in target.split("/"):
        parts = [part.strip() for part in raw.split(".") if part.strip()]
        if not parts:
            continue
        node = next(
            (child for child in tree.body
             if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
             and child.name == parts[0]), None)
        if node is None:
            continue
        if len(parts) > 1:
            node = next(
                (child for child in getattr(node, "body", [])
                 if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and child.name == parts[1]), None)
        if node is None:
            continue
        ranges.append([node.lineno, node.end_lineno or node.lineno])
    return ranges


def stage_source(course: dict, stage: int):
    """The stage's source file, with the target function's line ranges.

    Only `lessons.json` stages carry a `target`; authored courses and courses
    without a code-editing target return None, so the source panel stays
    hidden instead of pretending the whole file is one requirement.
    """
    meta = _stage(course, stage)
    filename = meta.get("file") or ""
    target = meta.get("target") or ""
    if not filename or not target:
        return None
    root = os.path.abspath(course["dir"])
    path = os.path.abspath(os.path.join(root, filename))
    try:
        if os.path.commonpath([path, root]) != root:
            return None
    except ValueError:
        return None
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return None
    return {
        "file": filename,
        "target": target,
        "lines": text.splitlines(),
        "ranges": _target_ranges(text, target),
        "failure_line": None,
        "failure_kind": None,
    }


def _check_failure_line(course: dict, stage: int, source_path: str):
    """Run one stage check in-process to locate the line it stopped at.

    The subprocess runner only names a source line for ERROR; a FAIL is an
    assertion inside `stage_checks.py`. This second pass traces the stage file
    so a failed behavioural check can still point at the return the learner
    wrote. It is analysis for the page, not the graded result.
    """
    check_path = os.path.join(course["dir"], "stage_checks.py")
    if not os.path.isfile(check_path):
        return None, None
    spec = importlib.util.spec_from_file_location(
        "codecraft_stage_checks_%s" % course["name"].replace("-", "_"), check_path)
    if spec is None or spec.loader is None:
        return None, None
    module = importlib.util.module_from_spec(spec)
    root = os.path.abspath(course["dir"])
    inserted = root not in sys.path
    if inserted:
        sys.path.insert(0, root)
    traced = []
    old_trace = sys.gettrace()

    def tracer(frame, event, arg):
        if event == "line" and os.path.abspath(frame.f_code.co_filename) == source_path:
            traced.append(frame.f_lineno)
        return tracer

    try:
        spec.loader.exec_module(module)
        checks = getattr(module, "CHECKS", [])
        if stage > len(checks):
            return None, None
        sys.settrace(tracer)
        try:
            checks[stage - 1]()
        except BaseException as exc:  # noqa: BLE001 - analysis must not mask the result
            for frame in reversed(traceback.extract_tb(exc.__traceback__)):
                if os.path.abspath(frame.filename) == source_path:
                    return frame.lineno, "stop"
            if traced:
                return traced[-1], "last"
        return None, None
    except Exception:  # noqa: BLE001 - an optional annotation must not fail the run
        return None, None
    finally:
        sys.settrace(old_trace)
        if inserted:
            try:
                sys.path.remove(root)
            except ValueError:
                pass


def run_one_stage(course_name: str, stage: int) -> dict:
    """Run one stage's grader inside the local repo and return its result.

    The static mirror cannot do this: only the local server has the course
    modules and a process in which to run them.  The CLI remains the source
    of truth; this is the same `run_attempt(..., stage=N)` path it uses.
    """
    course = _course(course_name)
    _stage(course, stage)
    with _run_lock:
        return contract.run_attempt(course, stage=stage, echo=False)

_SYMBOL = {"complete": "\u2713", "doing": "\u25cf", "ready": "\u25cb",
           "author": "\u270e", "salvage": "\u21bb", "legacy": "\u00b7",
           "missing": "\u2205"}


# ---------------------------------------------------------------------------
# the state the page renders
# ---------------------------------------------------------------------------

def _item_view(item, course, checks, repo, dir_exists=False) -> dict:
    kind = item["kind"]
    total = (checks or {}).get("total") or (len(course["stages"]) if course else 0)
    passed = (checks or {}).get("passed") or 0

    if kind == "ready" and course is None:
        state = "legacy" if dir_exists else "missing"
    elif kind == "ready" and checks and total and passed == total:
        state = "complete"
    elif kind == "ready" and ((checks and passed) or
                              (repo and repo["remaining"] < repo["baseline"])):
        state = "doing"
    elif kind == "ready":
        state = "ready"
    else:
        state = kind

    stages = []
    if course:
        stage_rows = (checks or {}).get("stages", {})
        for sid in sorted(course["stages"]):
            meta = course["stages"][sid]
            row = stage_rows.get(str(sid), {})
            stages.append({
                "id": sid, "file": meta.get("file", ""),
                "title": meta.get("title", ""), "tags": list(meta.get("tags", [])),
                "status": row.get("status", "TODO"),
                "action": meta.get("action", ""), "why": meta.get("why", ""),
                "predict": meta.get("predict", ""),
                "example": meta.get("example", ""),
                "target": meta.get("target", ""),
                "requirements": list(meta.get("requirements", [])),
                "out_of_scope": list(meta.get("out_of_scope", [])),
                "hints": meta.get("hints", []),
                "learning": meta.get("learning"),
            })

    return {
        "id": item["id"], "title": item["title"], "kind": kind,
        "why": item["why"], "prereq": item["prereq"], "state": state,
        "symbol": _SYMBOL.get(state, "\u00b7"),
        "course": item["course"],
        "logo": logos.key_for(item["course"]),
        "logo_url": logos.url_for(item["course"]),
            "command": (
                f"./forja test {item['course']}" if (
                    item["course"] and course
                    and showcase.is_showcase(item["course"]))
                else (f"./cz run {item['course']}" if (item["course"] and course)
                      else None)),
            "showcase": bool(item["course"] and showcase.is_showcase(item["course"])),
            "checks": checks and {"passed": passed, "total": total,
                              "fraction": round(passed / total, 4) if total else 0.0},
            "repo": repo,
            "next_step": (checks or {}).get("next_step"),
            "stages": stages,
    }


def _next_action(phases) -> dict:
    """The first ready course in plan order that still has a check to pass."""
    for phase in phases:
        for item in phase["items"]:
            if item["kind"] != "ready" or item["state"] in ("complete", "missing"):
                continue
            course = item["course"]
            step = item["next_step"] or 1
            meta = next((s for s in item["stages"] if s["id"] == step), None)
            cmd = (f"./forja test {course}" if showcase.is_showcase(course)
                   else f"./cz run {course}")
            return {
                "id": item["id"], "title": item["title"], "course": course,
                "command": cmd,
                "showcase": showcase.is_showcase(course),
                "checks": item["checks"], "repo": item["repo"],
                "stage": step, "file": (meta or {}).get("file", ""),
                "stage_title": (meta or {}).get("title", ""),
                "action": (meta or {}).get("action", ""),
                "why": (meta or {}).get("why", ""),
                "predict": (meta or {}).get("predict", ""),
            }
    return None


def _concepts(profile) -> list:
    out = []
    for name, cstate in profile.get("courses", {}).items():
        for tag, row in cstate.get("concepts", {}).items():
            box = row.get("box", 0)
            out.append({"course": name, "tag": tag, "box": box,
                        "fails": row.get("fails", 0),
                        "label": store.BOX_LABELS.get(box, "")})
    out.sort(key=lambda c: (c["box"], -c["fails"], c["tag"]))
    return out


def build_state(profile=None, courses=None) -> dict:
    profile = store.load_profile() if profile is None else profile
    courses = manifests.discover() if courses is None else courses
    by_name = {c["name"]: c for c in courses}

    rows = progress.build(courses)
    row_by_name = {r["name"]: r for r in rows}
    checks_by_name = {r["name"]: r["checks"] for r in rows}
    repo_by_name = {r["name"]: r["repo"] for r in rows}

    totals = {"courses": 0, "complete": 0, "doing": 0, "ready": 0, "missing": 0,
              "checks_passed": 0, "checks_total": 0,
              "repo_remaining": 0, "repo_baseline": 0}

    phases = []
    for code, title, items in pathmod.PHASES:
        view_items = []
        for item in items:
            name = item["course"]
            course = by_name.get(name) if name else None
            dir_exists = bool(name) and os.path.isdir(os.path.join(manifests.REPO_ROOT, name))
            view = _item_view(item, course, checks_by_name.get(name),
                              repo_by_name.get(name), dir_exists)
            if item["kind"] == "ready":
                state = view["state"]
                if state in ("complete", "doing", "ready"):
                    totals["courses"] += 1
                    totals[state] += 1
                    if view["checks"]:
                        totals["checks_passed"] += view["checks"]["passed"]
                        totals["checks_total"] += view["checks"]["total"]
                    if view["repo"]:
                        totals["repo_remaining"] += view["repo"]["remaining"]
                        totals["repo_baseline"] += view["repo"]["baseline"]
                else:
                    totals[state] = totals.get(state, 0) + 1
            view_items.append(view)
        phases.append({"code": code, "title": title, "items": view_items})

    written = totals["repo_baseline"] - totals["repo_remaining"]
    totals["repo_fraction"] = (round(written / totals["repo_baseline"], 4)
                               if totals["repo_baseline"] else 0.0)

    track_next = showcase.next_on_track(profile)
    item_by_course = {}
    for phase in phases:
        for item in phase["items"]:
            if item.get("course"):
                item_by_course[item["course"]] = item

    showcase_rows = []
    for row in showcase.entries():
        item = item_by_course.get(row["slug"])
        checks = (item or {}).get("checks")
        showcase_rows.append({
            "slug": row["slug"],
            "id": row["id"],
            "label": row["label"],
            "headline": row["headline"],
            "blurb": row["blurb"],
            "description": row["description"],
            "why": row["why"],
            "logo": row["logo"],
            "logo_url": logos.url_for(row["slug"]),
            "stages": row["stages"],
            "ready": row["ready"],
            "state": (item or {}).get("state", "ready" if row["ready"] else "missing"),
            "checks": checks,
            "stages_detail": (item or {}).get("stages") or [],
            "command": f"./forja test {row['slug']}" if row["ready"] else None,
            "smoke": f"forja smoke {row['slug']}" if row["ready"] else None,
            "guide": f"forja guide {row['slug']} 1" if row["ready"] else None,
        })

    return {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "order": ("Anyformat prep track: AWS → infra → LLM → evals → agents; "
                  "then RAG, MCP, harness, the machine stack"),
        "brand": {
            "name": "forja",
            "tagline": "The hardest local challenges in this repo.",
            "loop": (
                "Pick a challenge, open your editor, forja test. That's it."),
        },
        "totals": totals,
        "next": track_next or _next_action(phases),
        "showcase": {"track": showcase_rows, "next": track_next},
        "phases": phases,
        "concepts": _concepts(profile),
        "courses": rows,
        "workspaces": workspace.course_names(),
    }


# ---------------------------------------------------------------------------
# the server
# ---------------------------------------------------------------------------

class Handler(http.server.BaseHTTPRequestHandler):
    state = None

    def log_message(self, fmt, *args):
        sys.stderr.write("  %s\n" % (fmt % args))

    def _send(self, code, body, content_type):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)
        self.wfile.flush()

    def _json(self, payload, code=200):
        self._send(code, json.dumps(payload), MIME[".json"])

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self._file("index.html")
        if path == "/api/workspace/aws-from-scratch":
            return self._json(workspace.aws_bundle())
        if path.startswith("/api/workspace/"):
            name = path.rsplit("/", 1)[-1]
            try:
                return self._json(workspace.bundle(name))
            except (FileNotFoundError, ValueError):
                return self._json({"error": "unknown course"}, 404)
        if path == "/api/state":
            Handler.state = build_state()
            return self._json(Handler.state)
        if path == "/api/health":
            return self._json({"ok": True})
        if path == "/api/events":
            query = urlparse(self.path).query
            since = 0.0
            for part in query.split("&"):
                if part.startswith("since="):
                    try:
                        since = float(part[6:])
                    except ValueError:
                        since = 0.0
            got = events_since(since, timeout=0)
            return self._json({"events": got, "now": time.time()})
        if path == "/api/runs":
            return self._json({"events": recent_events()})
        if path == "/api/stage-source":
            params = parse_qs(urlparse(self.path).query)
            course_name = (params.get("course") or [""])[0]
            try:
                stage = int((params.get("stage") or ["0"])[0])
            except ValueError:
                return self._json({"ok": False, "error": "stage must be an integer"}, code=422)
            if not course_name or stage < 1:
                return self._json({"ok": False, "error": "course and stage required"}, code=422)
            try:
                course = _course(course_name)
            except KeyError as exc:
                return self._json({"ok": False, "error": str(exc)}, code=422)
            try:
                source = stage_source(course, stage)
            except ValueError as exc:
                return self._json({"ok": False, "error": str(exc)}, code=422)
            if source is None:
                return self._json(
                    {"ok": False, "error": "no source target for this stage"}, code=422)
            return self._json({"ok": True, "source": source})
        return self._file(path.lstrip("/"))

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in ("/api/run", "/api/run-stage"):
            return self._send(404, "not found", "text/plain; charset=utf-8")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            event = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        except (ValueError, UnicodeDecodeError):
            return self._send(400, "bad json", "text/plain; charset=utf-8")

        if path == "/api/run-stage":
            course = event.get("course")
            stage = event.get("stage")
            if not isinstance(course, str) or type(stage) is not int or stage < 1:
                return self._json({"ok": False, "error": "course and stage required"}, code=422)
            try:
                result = run_one_stage(course, stage)
            except (KeyError, ValueError) as exc:
                return self._json({"ok": False, "error": str(exc)}, code=422)
            except Exception as exc:                           # noqa: BLE001
                return self._json(
                    {"ok": False, "error": f"{type(exc).__name__}: {exc}"}, code=500)
            # A stage run is a button-local result, not a whole-course live
            # event: publishing it would duplicate the toast in every open tab.
            source = None
            try:
                course_data = _course(course)
                source = stage_source(course_data, stage)
            except Exception:                                  # noqa: BLE001
                source = None
            if source is not None:
                try:
                    row = next((s for s in result.get("stages", [])
                                if s.get("id") == stage), {})
                    status = row.get("status", "")
                    source["status"] = status
                    source["detail"] = row.get("detail", "")
                    if status and status != "PASS":
                        path = os.path.abspath(os.path.join(course_data["dir"], source["file"]))
                        line, kind = _check_failure_line(course_data, stage, path)
                        source["failure_line"] = line
                        source["failure_kind"] = kind
                except Exception:                              # noqa: BLE001
                    pass
            return self._json({"ok": True, "result": result, "source": source})

        # Only accept runs whose course the local repo actually knows; anything
        # else is a typo or an attack, and either way it renders as nothing.
        allowed = {c["name"] for c in manifests.discover()}
        if event.get("course") not in allowed:
            return self._json({"ok": False, "error": "unknown course"}, code=422)
        stored = publish_run({
            "course": event["course"],
            "title": str(event.get("title") or event["course"])[:120],
            "passed": int(event.get("passed") or 0),
            "total": int(event.get("total") or 0),
            "failed": int(event.get("failed") or 0),
            "todo": int(event.get("todo") or 0),
            "next_step": event.get("next_step"),
            "stages": [
                {"id": int(s.get("id") or 0), "file": str(s.get("file") or "")[:80],
                 "title": str(s.get("title") or "")[:160],
                 "status": s.get("status") if s.get("status") in ("PASS", "FAIL", "ERROR", "TODO") else "TODO"}
                for s in (event.get("stages") or [])
            ][:400],
        })
        return self._json({"ok": True, "seq": stored["seq"]})

    def _file(self, rel):
        target = os.path.normpath(os.path.join(WEB, rel))
        if not target.startswith(WEB) or not os.path.isfile(target):
            return self._send(404, "not found", "text/plain; charset=utf-8")
        with open(target, "rb") as fh:
            body = fh.read()
        ext = os.path.splitext(target)[1]
        self._send(200, body, MIME.get(ext, "application/octet-stream"))


def serve(argv) -> int:
    parser = argparse.ArgumentParser(prog="codecraft web", add_help=True)
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--open", action="store_true", help="open a browser")
    parser.add_argument("--json", action="store_true",
                        help="print the state as JSON and exit")
    args = parser.parse_args(argv)

    if args.json:
        print(json.dumps(build_state(), indent=2))
        return 0

    Handler.state = build_state()
    httpd = http.server.ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}"
    print(f"\n  codecraft web \u2014 {url}")
    print("  live: every `cz publish` updates the page. Ctrl-C to stop.")
    if args.open:
        try:
            webbrowser.open(url)
        except Exception:                                      # noqa: BLE001
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(serve(sys.argv[1:]))
