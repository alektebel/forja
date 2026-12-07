# CI/CD From Scratch

Build the machinery between a commit and production. A delivery pipeline is
a chain of decisions: what has to be rebuilt, which bytes were built, whether
they are the bytes that were tested, who sees the change first, and when to
take it back. Here you write each decision as a function, and the last stage
chains them into a release that leaves production alone whenever a link says
no.

Standard library only and deterministic. Time is an integer number of
seconds, rates are `fractions.Fraction`, and everything is named by sha256.
Nothing reads a clock, the network or Python's salted `hash()`, so it runs
in the browser and the Android app.

## The mechanisms

| File | Mechanism | The thing people get wrong |
|---|---|---|
| `pipeline.py` | The job graph: stuck jobs, order, waves, skip-on-failure, critical path, runner queue | Buying runners for a pipeline whose critical path is the limit |
| `cache.py` | Content digests, input selection, cache keys, the build plan | Keying on timestamps, or on files the job never reads |
| `artifact.py` | References, tags and digests, deploy, promote, versioning | Deploying a tag that moved after it was tested |
| `flags.py` | Stable buckets, percentage rollout, rule order | Rolling a die per request; a kill switch the allow list overrides |
| `rollout.py` | Percentiles, canary verdicts, traffic steps, blue-green, burn rate | Comparing the canary with a fixed threshold; deciding on ten requests |
| `migrate.py` | Pending migrations, changes the old version cannot survive | Editing a migration that already ran; dropping a column still in use |
| `release.py` | The gate, and the whole chain | Treating a check that never reported as a pass |

`world.py` is provided, not an exercise: a five-job pipeline, a small
repository at one commit, a deterministic `build()`, an empty registry and
two environments.

## The 32 stages

Each stage asks for one function. `python3 check.py` stops at the first stage
that is not done; `python3 check.py --all` shows every stage.

| # | File | Stage | You write |
|---|---|---|---|
| 1 | `pipeline.py` | A need that does not exist | `unknown_needs` |
| 2 | `pipeline.py` | Jobs that can never start | `stuck_jobs` |
| 3 | `pipeline.py` | An order that respects every need | `topo_order` |
| 4 | `pipeline.py` | What can run in parallel | `waves` |
| 5 | `pipeline.py` | Failure skips what is downstream | `outcomes` |
| 6 | `pipeline.py` | The critical path | `critical_path` |
| 7 | `pipeline.py` | A limited pool of runners | `schedule` |
| 8 | `cache.py` | Content digests | `digest` |
| 9 | `cache.py` | A digest for a set of files | `tree_digest` |
| 10 | `cache.py` | Declare what a job reads | `select_inputs` |
| 11 | `cache.py` | The cache key | `cache_key` |
| 12 | `cache.py` | Run only what changed | `plan` |
| 13 | `artifact.py` | Read an image reference | `parse_ref` |
| 14 | `artifact.py` | Push: tags move, digests do not | `push` |
| 15 | `artifact.py` | Resolve a reference | `resolve` |
| 16 | `artifact.py` | Deploy pins the digest | `deploy` |
| 17 | `artifact.py` | Promote what was tested | `promote` |
| 18 | `artifact.py` | The next version from the commits | `next_version` |
| 19 | `flags.py` | A stable bucket per user | `bucket` |
| 20 | `flags.py` | Percentage rollout | `in_rollout` |
| 21 | `flags.py` | Kill switch, deny, allow, percent | `enabled` |
| 22 | `rollout.py` | p99 by nearest rank | `percentile` |
| 23 | `rollout.py` | Judge a canary | `canary_verdict` |
| 24 | `rollout.py` | Step the traffic | `next_weight` |
| 25 | `rollout.py` | Run the canary to an end | `run_canary` |
| 26 | `rollout.py` | Blue-green cutover | `cutover` |
| 27 | `rollout.py` | Error budget burn rate | `burn_rate` |
| 28 | `rollout.py` | Alert on two windows | `burn_alert` |
| 29 | `migrate.py` | Which migrations are pending | `pending` |
| 30 | `migrate.py` | Changes the old version cannot survive | `unsafe_ops` |
| 31 | `release.py` | The gate before a merge or deploy | `gate` |
| 32 | `release.py` | From commit to production | `release` |

## Where it stops

Not here yet: secrets and how they reach a job, runner isolation, artifact
signing and provenance (SLSA, cosign), GitOps reconciliation, monorepo
affected-target detection, test sharding and flaky-test quarantine, and
early cutoff (a rebuilt job whose output did not change still invalidates
what is downstream of it here).

The canary analysis is the comparison at the core of tools such as Argo
Rollouts and Flagger, reduced to an error-rate margin and a p99 factor. The
burn-rate alert is the two-window form from the SRE Workbook with one pair
of windows.

## Sources

- Humble and Farley, *Continuous Delivery* (2010): build once, promote the same artifact.
- Beyer et al., *The Site Reliability Workbook* (2018), ch. 5: alerting on burn rate with multiple windows.
- The OCI Distribution Specification: tags and digests.
- Conventional Commits 1.0.0 and Semantic Versioning 2.0.0.
- Bazel and Nix documentation: content-addressed, hermetic build caching.
- Sato, "Canary Release" and Fowler, "BlueGreenDeployment" and "Feature Toggles" (martinfowler.com).
