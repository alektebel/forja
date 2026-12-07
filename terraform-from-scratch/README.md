# Terraform From Scratch

Build the core of an infrastructure-as-code tool. You write a configuration
that says what should exist; the tool works out what does exist, what the
difference is, and in what order to close it. Here you write each of those
steps: reading the dependency graph out of the references, carrying values
that are not known yet, deciding between an update and a replacement,
applying one operation at a time, and keeping a state file that two people
cannot corrupt.

Standard library only and deterministic. The cloud is provided: it hands out
predictable ids and refuses to delete a resource another one still points
at, which is what makes the order matter. It runs in the browser and the
Android app.

## The mechanisms

| File | Mechanism | The thing people get wrong |
|---|---|---|
| `refs.py` | References, the dependency graph, creation order | Writing the order by hand in place of letting references give it |
| `values.py` | Variables, interpolation, known-after-apply | Building a string out of a value that does not exist yet |
| `plan.py` | What changed, update against replace, the ripple, deletes, `prevent_destroy`, `create_before_destroy`, the summary | Not reading "1 to destroy"; believing `prevent_destroy` survives deleting the block |
| `apply.py` | Create, update, delete, replacement, stopping at a failure | Forgetting a resource in the state before the cloud agreed to delete it |
| `statefile.py` | Lock, serial, drift, refresh, import, move | Applying from a stale copy; renaming a block and letting it destroy and recreate |
| `run.py` | One whole run | Not saving the state after a failed apply |

`world.py` is provided, not an exercise: the `Cloud`, the schema of five
resource types (which attributes force a replacement, which are computed),
the `UNKNOWN` value, and a five-resource `stack()` that the checks plan and
apply. Helpers whose names start with `_` are provided as well.

## The 29 stages

Each stage asks for one function. `python3 check.py` stops at the first stage
that is not done; `python3 check.py --all` shows every stage.

| # | File | Stage | You write |
|---|---|---|---|
| 1 | `refs.py` | Find the references in a string | `find_refs` |
| 2 | `refs.py` | Which resources does a value mention? | `resource_refs` |
| 3 | `refs.py` | The dependency graph | `dependencies` |
| 4 | `refs.py` | The order to create things in | `order` |
| 5 | `values.py` | Input variables | `resolve_vars` |
| 6 | `values.py` | Known after apply | `interpolate` |
| 7 | `values.py` | Resolve a whole block | `resolve` |
| 8 | `plan.py` | What changed? | `changed` |
| 9 | `plan.py` | Update or replace? | `action` |
| 10 | `plan.py` | Changes ripple downstream | `plan_changes` |
| 11 | `plan.py` | Delete in reverse | `delete_order` |
| 12 | `plan.py` | The whole plan, orphans included | `plan` |
| 13 | `plan.py` | prevent_destroy | `guard` |
| 14 | `plan.py` | Order the operations | `sequence` |
| 15 | `plan.py` | The line to read before yes | `summary` |
| 16 | `apply.py` | Create and record | `create` |
| 17 | `apply.py` | Update in place | `update` |
| 18 | `apply.py` | Delete, then forget | `delete` |
| 19 | `apply.py` | Create before destroy | `create_replacement` |
| 20 | `apply.py` | Remove the deposed copy | `delete_deposed` |
| 21 | `apply.py` | Apply stops at the first failure | `apply` |
| 22 | `statefile.py` | Lock the state | `lock` |
| 23 | `statefile.py` | Unlock, and force-unlock | `unlock` |
| 24 | `statefile.py` | A serial against stale writes | `save` |
| 25 | `statefile.py` | Detect drift | `drift` |
| 26 | `statefile.py` | Refresh the state | `refresh` |
| 27 | `statefile.py` | Import an existing resource | `import_resource` |
| 28 | `statefile.py` | Rename without destroying | `move` |
| 29 | `run.py` | One run, start to finish | `run` |

## Where it stops

Not here yet: modules and outputs, `count` and `for_each` (and the index
shift that makes `for_each` the safer one), data sources, provisioners and
tainting, workspaces, targeted plans, sensitive values, and the provider
plugin protocol. The configuration is Python dicts, not HCL, and
interpolation covers references only, not functions or expressions.

The plan here is recomputed by `run()` and applied at once. Real Terraform
can save a plan to a file and refuses to apply it if the state has moved on;
the serial check in `save()` is the same idea at a smaller scale.

## Sources

- Terraform documentation: Resource Graph, Resource Behavior, the `lifecycle` meta-argument, State (purpose, locking, `import`, `moved`), and Manage Resource Drift.
- Brikman, *Terraform: Up & Running* (3rd ed., 2022): state, locking, and zero-downtime replacement.
- `hashicorp/terraform`: `internal/terraform` (graph builders, `create_before_destroy` ordering) and `internal/states`.
- Morris, *Infrastructure as Code* (2nd ed., 2020): drift and the reconciliation model.
