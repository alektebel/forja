# Kubernetes From Scratch

Build the control plane as functions. Kubernetes is a set of loops that each
compare what was asked for with what exists and act on the difference. Here
you write those loops: the scheduler that places a pod, the ReplicaSet
controller that keeps copies alive, the Deployment controller that replaces
them without dropping traffic, the autoscaler, and the drain that respects a
disruption budget. The last stage runs them together against a cluster where
a node dies and nobody tells your code.

Standard library only and deterministic. Time is an integer number of seconds
that the checks advance by hand, CPU is integer millicores, memory is integer
bytes, and ratios are `fractions.Fraction`. Nothing reads a clock or the
network, so it runs in the browser and the Android app.

## The mechanisms

| File | Mechanism | The thing people get wrong |
|---|---|---|
| `quantity.py` | CPU and memory quantities, pod requests, QoS class | Writing `128m` for memory (one byte), and summing init containers |
| `labels.py` | matchLabels, matchExpressions, selectors | `NotIn` matches a missing key; an empty selector matches everything |
| `scheduler.py` | Free capacity, fit, taints, filter, score, bind | Thinking the scheduler looks at usage or limits; it only adds up requests |
| `probes.py` | Probe thresholds, CrashLoopBackOff, the three probes, ready and available | A liveness probe that checks a dependency restarts every pod when it blinks |
| `service.py` | Endpoints | Sending traffic to a pod that matches but is not ready |
| `replicaset.py` | Ownership, status, deletion order, the reconcile loop | Claiming pods by label alone; keeping a counter in place of recounting |
| `deployment.py` | Template hash, maxSurge and maxUnavailable, the rolling update, status, rollback, history | Counting created pods when the rule is about available ones |
| `hpa.py` | Utilization, the formula, tolerance, unready pods, stabilization | Averaging percentages; scaling up again while the last scale-up is still starting |
| `disruption.py` | Disruption budgets, drain | Checking the budget once and then evicting everything |
| `controller.py` | One level-triggered pass over all of it | Writing on every pass when nothing has changed |

`world.py` is provided, not an exercise. It builds pods, nodes, Deployments
and ReplicaSets as plain dicts, and its `Cluster` class plays the API server
and the kubelets for the last stage: pods become ready a fixed number of
seconds after they are bound, unless their image is one that never gets
ready. Small helpers whose names start with `_` are provided as well.

## The 45 stages

Each stage asks for one function. `python3 check.py` stops at the first stage
that is not done; `python3 check.py --all` shows every stage.

| # | File | Stage | You write |
|---|---|---|---|
| 1 | `quantity.py` | CPU is counted in millicores | `parse_cpu` |
| 2 | `quantity.py` | Mi is not M | `parse_memory` |
| 3 | `quantity.py` | A limit with no request | `container_requests` |
| 4 | `quantity.py` | What a whole pod asks for | `pod_requests` |
| 5 | `quantity.py` | QoS class | `qos_class` |
| 6 | `labels.py` | Match labels | `match_labels` |
| 7 | `labels.py` | Set-based expressions | `match_expression` |
| 8 | `labels.py` | A full selector | `selects` |
| 9 | `scheduler.py` | What a node has left | `node_free` |
| 10 | `scheduler.py` | Does the pod fit? | `fits` |
| 11 | `scheduler.py` | Taints and tolerations | `tolerates` |
| 12 | `scheduler.py` | Filter the nodes | `feasible` |
| 13 | `scheduler.py` | Score a node | `score` |
| 14 | `scheduler.py` | Pick the node | `schedule` |
| 15 | `probes.py` | Probe thresholds | `probe_state` |
| 16 | `probes.py` | CrashLoopBackOff | `backoff` |
| 17 | `probes.py` | Three probes, three questions | `probe_plan` |
| 18 | `probes.py` | When is a pod ready? | `pod_ready` |
| 19 | `probes.py` | Available is ready for long enough | `available` |
| 20 | `service.py` | Endpoints of a Service | `endpoints` |
| 21 | `replicaset.py` | Which pods are mine? | `claim` |
| 22 | `replicaset.py` | Which pods count? | `active` |
| 23 | `replicaset.py` | Status is counted, never remembered | `rs_status` |
| 24 | `replicaset.py` | Which pod dies first? | `deletion_order` |
| 25 | `replicaset.py` | The reconcile loop | `reconcile_rs` |
| 26 | `deployment.py` | Name a pod template | `template_hash` |
| 27 | `deployment.py` | Find the new ReplicaSet | `find_new_rs` |
| 28 | `deployment.py` | maxSurge and maxUnavailable | `surge_and_unavailable` |
| 29 | `deployment.py` | Scale up the new ReplicaSet | `new_rs_replicas` |
| 30 | `deployment.py` | Remove unhealthy old pods first | `cleanup_unhealthy` |
| 31 | `deployment.py` | Scale down the old ReplicaSets | `scale_down_old` |
| 32 | `deployment.py` | One step of a rolling update | `rollout_step` |
| 33 | `deployment.py` | Run a rollout to rest | `run_rollout` |
| 34 | `deployment.py` | Is the rollout done? | `rollout_status` |
| 35 | `deployment.py` | Rollback is a roll forward | `rollback` |
| 36 | `deployment.py` | Prune old ReplicaSets | `prune_history` |
| 37 | `hpa.py` | Utilization is measured against requests | `utilization` |
| 38 | `hpa.py` | The autoscaler formula | `desired_replicas` |
| 39 | `hpa.py` | The tolerance band | `recommend` |
| 40 | `hpa.py` | Pods that are still starting | `recommend_with_unready` |
| 41 | `hpa.py` | Scale down slowly | `stabilize` |
| 42 | `hpa.py` | One autoscaler pass | `autoscale` |
| 43 | `disruption.py` | A disruption budget | `disruptions_allowed` |
| 44 | `disruption.py` | Drain a node | `drain` |
| 45 | `controller.py` | The whole control plane in one pass | `sync` |

## Where it stops

Not here yet: StatefulSets, DaemonSets and Jobs, the Recreate strategy,
networking (kube-proxy, CNI, Ingress, NetworkPolicy), storage, RBAC and
admission, pod affinity and topology spread, preemption by priority, and GPU
scheduling. etcd, watches and leader election are replaced by a dict and a
loop: the course teaches what the controllers decide, not how the API server
stores it.

The rolling-update arithmetic follows the Deployment controller's own
(`NewRSNewReplicas`, `cleanupUnhealthyReplicas` and
`scaleDownOldReplicaSetsForRollingUpdate`), and the autoscaler follows the
replica calculator's handling of unready pods. Missing-metrics handling and
scaling policies are left out.

## Sources

- Kubernetes documentation: Concepts (Workloads, Scheduling and Eviction, Services) and the Horizontal Pod Autoscaling algorithm details.
- `kubernetes/kubernetes`: `pkg/controller/deployment/rolling.go` and `util/deployment_util.go`, `pkg/controller/replicaset`, `pkg/controller/podautoscaler/replica_calculator.go`.
- Burns, Grant, Oppenheimer, Brewer, Wilkes, "Borg, Omega, and Kubernetes" (2016): why the system is built from reconciling loops.
- Hausenblas and Schimanski, *Programming Kubernetes* (2019): level-triggered controllers.
