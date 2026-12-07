# Docker From Scratch

Take a container apart. There is no container object in the kernel: there is
an image, which is a stack of layers named by their digests, and a process
that was started with a narrowed view of the machine and a budget. Here you
write each piece: how a layer deletes a file, how ten containers share one
copy of an image, why one changed line rebuilds half a Dockerfile, what PID 1
has to do, what a CPU limit really limits, and what `docker run` does with
all of it.

Standard library only and deterministic. Nothing calls the kernel: the
filesystem, the process table, the cgroups and the registry are plain data,
so the course runs anywhere, including the browser and the Android app.

## The mechanisms

| File | Mechanism | The thing people get wrong |
|---|---|---|
| `layers.py` | Whiteouts, applying and flattening layers, chain IDs, diffing | Believing `RUN rm secret` removes the secret from the image |
| `overlay.py` | The overlay mount: read through, copy on write, deletion markers | Expecting a delete in the container to free space in the image |
| `image.py` | Dockerfile parsing, the build cache, the manifest, pull by digest | Putting `COPY . .` before the dependency install |
| `namespaces.py` | PID namespace and PID 1, mount table, published ports, uid maps | Typing `-p` backwards; running an app as PID 1 that never reaps |
| `cgroups.py` | CPU quota and throttling, memory charging, the OOM killer | Reading low average CPU as "not throttled" |
| `security.py` | Capabilities and what a process may do | `--privileged` to fix one permission error |
| `runtime.py` | Health checks, restart policies, stop, `docker run` | A ten-second `docker stop` because PID 1 has no SIGTERM handler |

`world.py` is provided, not an exercise: `digest`, `pack` and `unpack` for
layers, `publish` to put an image into a registry, three small layers that
make one image, the capability tables, an empty `host()` and the
`OutOfMemory` exception. Helpers whose names start with `_` are provided as
well.

A filesystem is a dict `{path: bytes}` with paths like `etc/passwd`.

## The 31 stages

Each stage asks for one function. `python3 check.py` stops at the first stage
that is not done; `python3 check.py --all` shows every stage.

| # | File | Stage | You write |
|---|---|---|---|
| 1 | `layers.py` | How a layer deletes a file | `whiteout_target` |
| 2 | `layers.py` | Apply one layer | `apply_layer` |
| 3 | `layers.py` | Flatten an image | `flatten` |
| 4 | `layers.py` | Chain IDs | `chain_ids` |
| 5 | `layers.py` | Make a layer from a change | `diff_layer` |
| 6 | `overlay.py` | Read through the stack | `read` |
| 7 | `overlay.py` | Write only to the upper directory | `write` |
| 8 | `overlay.py` | Delete without touching the image | `remove` |
| 9 | `overlay.py` | List a merged directory | `listdir` |
| 10 | `image.py` | Read a Dockerfile | `parse_dockerfile` |
| 11 | `image.py` | The cache key of a build step | `step_key` |
| 12 | `image.py` | Why the order of a Dockerfile matters | `build_plan` |
| 13 | `image.py` | The manifest | `make_manifest` |
| 14 | `image.py` | Pull: verify everything, download nothing twice | `pull` |
| 15 | `namespaces.py` | What ps shows | `ps` |
| 16 | `namespaces.py` | Orphans go to init | `reparent` |
| 17 | `namespaces.py` | When PID 1 exits | `exit_process` |
| 18 | `namespaces.py` | Mount parents before children | `mount_order` |
| 19 | `namespaces.py` | Which mount serves a path? | `find_mount` |
| 20 | `namespaces.py` | Publish a port | `parse_publish` |
| 21 | `namespaces.py` | Root that is not root | `map_uid` |
| 22 | `cgroups.py` | A CPU limit is a quota per period | `cpu_quota` |
| 23 | `cgroups.py` | Throttling | `throttle` |
| 24 | `cgroups.py` | Memory is charged all the way up | `charge` |
| 25 | `cgroups.py` | Who the OOM killer picks | `oom_victim` |
| 26 | `security.py` | Capabilities | `effective_caps` |
| 27 | `security.py` | What a process may do | `permitted` |
| 28 | `runtime.py` | Health checks | `health_status` |
| 29 | `runtime.py` | Restart policies | `should_restart` |
| 30 | `runtime.py` | Why docker stop takes ten seconds | `stop_exit_code` |
| 31 | `runtime.py` | docker run | `create_container` |

## How to work

```sh
python3 check.py          # the next stage to write
python3 check.py --all    # every stage
python3 check.py 14       # one stage
```

Open `START.md` first, then the page for each stage in `stages/`. Reference
solutions are in `solutions/`; look only after you have tried.

## Not covered yet

Networking between containers (bridges, DNS), seccomp profiles,
multi-platform manifest lists, and image signing.
