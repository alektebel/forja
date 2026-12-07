---
name: forja-course
description: >-
  Design and build (or rebuild) forja graded from-scratch courses in the
  aws-from-scratch style: mechanism table, named DESIGN DECISIONs, limit cases,
  check.py that names causes, provided worlds, multi-session agent plans.
  Use when authoring serving/RAG/inference/kernel modules from TODO.md, porting
  scaffolds (vllm-engine, sgl-lang, diffusion-models), or spanning several
  agent sessions to ship one course.
---

# Forja course (aws-from-scratch style)

Read root `PHILOSOPHY.md` first. Mechanical templates/mutations live in the
**graded-module** skill — invoke that after the design below is settled.

Canonical reference: `aws-from-scratch/` (README voice, one file per mechanism,
`check.py` cause-named asserts, `solutions/` with DESIGN DECISION docstrings).
Also good: `llm-from-scratch/`, `context-caching/`, `dynamo-paper/`.

## When to use this skill

- Building anything on root `TODO.md` (inference, RAG gaps, labml cores)
- Rebuilding a **scaffold** (README + TODOs, no real checker) into a graded course
- Splitting a large course across multiple agent sessions (Qwen / Cursor / Claude)

Do **not** use this for math skill-tree nodes → use **skill-tree-worker**.

## Non-negotiables (aws style)

1. **One mechanism deeply beats nine gestured at.** Cap the course at 6–12
   mechanisms (files or stage groups). Map the rest of the domain onto them in
   the README ("the rest of X and what it is made of").
2. **Every mechanism has one "thing people get wrong"** — that becomes a check
   and a planted mutation.
3. **MVP → limit case → next machinery.** Never introduce complexity without a
   concrete failure of the previous step.
4. **`check.py` never imports `solutions/`.** Assert messages name the likely
   *cause*, not `False is not True`.
5. **Stdlib-first.** No network, no GPU, no wall clock in the grader unless the
   lesson *is* the GPU (then simulate: ticks, bytes, flops as ints — see
   `transformer-inference-physics/`).
6. **Provided world** for anything that is not the lesson (configs, traces,
   toy model, fabric). Mark it *provided, not an exercise*.
7. **Say where it stops** in the README.

## Design before code (session 0)

Produce this brief and stop for approval if the user is present; otherwise write
it to `<module>/DESIGN.md` and continue.

```markdown
# <module> design

## Thesis (one sentence)
What the learner can *do* after that they could not do from a blog post.

## Mechanism table
| File | Mechanism | Thing people get wrong | Source (paper/URL §) |

## Provided world
What is frozen (sha256 if applicable): configs, traces, corpus, fabric…

## Limit-case ladder
v1 … works → limit case → v2 …

## Deliberately out of scope
…

## Session plan (agent chunks)
| Session | Delivers | Exit gate |
| 1 | solutions for mechanisms 1–3 + checks 1–N green on solutions | mutate draft |
| 2 | remaining solutions + full check.py | all PASS in tmp copy |
| 3 | hints, templates, mutations all CAUGHT | templates all TODO |
| 4 | README, solutions/README, root README line, clean pycache | user can `python3 check.py` |

## Resources used
(see resources.md — cite specific pages, not the whole site)
```

Copy the mechanism-table voice from `aws-from-scratch/README.md`.

## Rebuild vs new

| Situation | Action |
|---|---|
| Scaffold (`vllm-engine`, `sgl-lang`, `diffusion-models`, …) | Keep the *topic*; throw away TODO-stub code. Redesign the mechanism table. Port any real algorithms into `solutions/` only after they match the new contracts. |
| Roadmap slot (I3, I8, K4, …) | Name the directory the slot expects; design may refine the one-liner but keep the thesis. |
| Exists as codecraft `stage_NN` + `course.py` | Prefer that shape if already graded. New work: prefer **aws file-per-mechanism + check.py** unless the user asks for codecraft. |

## Multi-session agent protocol

Large courses (serving scheduler, kernels, GraphRAG) **must** span sessions.
One session = one git-committable exit gate.

**Hand-off note** (append to `<module>/SESSION.md` at end of every session):

```markdown
## Session N done
- Files written: …
- Checks green: 1–K (list)
- Next session starts at: mechanism / check M
- Open risks: …
- Do not redo: …
```

**Prompt to paste into the next agent** (also in [session-prompt.md](session-prompt.md)):

1. Read `PHILOSOPHY.md`, this skill, `graded-module`, `<module>/DESIGN.md`, `<module>/SESSION.md`.
2. Do **only** the next session row; do not expand scope.
3. Exit when that row's gate is green; update `SESSION.md`.

Prefer a mid-size coding model for solution+check loops; keep design/session-0
with the stronger model if available.

## Implementation order (after design)

Follow **graded-module** exactly:

1. Solutions first (`DESIGN DECISION — …` in every file docstring; `__main__` prints a measurement).
2. `check.py` (copy runner shape from `aws-from-scratch/check.py` or `llm-from-scratch/check.py`).
3. Run checks against a temp copy of solutions — all PASS.
4. `_build/hints.py` → `make_templates.py`.
5. `_build/mutations.py` → `mutate.py` — every mutation CAUGHT.
6. README (mechanism table + where it stops + mutation table), `solutions/README.md`, root `README.md` one-liner.
7. Delete `__pycache__`.

## Inference / serving specifics

When the topic is continuous batching, PagedAttention, speculative decoding,
kernels, or Triton:

- **Simulate time.** Use integer ticks / ns / bytes / flops. Never `time.time()` in checks.
- **Bit-identical where claimed.** Cache reuse and fused kernels must assert equal outputs, not "close".
- **Starvation and fairness are limit cases**, not features to mention in prose.
- **Measure goodput or cost**, not only throughput (Modular handbook lesson).
- Map resources from [resources.md](resources.md) into the mechanism table's Source column.

## RAG / embeddings / docs specifics

- Golden corpus is **provided** and pinned; graders never call external embedding APIs.
- Neural pieces (bi-encoder, cross-encoder): tiny synthetic tensors + explicit loss; optional hash-pinned fixture vectors.
- Citation offsets must survive the chunking strategy under test (see `rag-from-scratch` limit case).

## Done checklist

- [ ] DESIGN.md mechanism count ≤ 12
- [ ] Every "thing people get wrong" has a check **and** a mutation
- [ ] `python3 check.py --all` on templates → all TODO
- [ ] Solutions temp-copy → all PASS
- [ ] Mutations → all CAUGHT
- [ ] README "where it stops" + resources cited
- [ ] SESSION.md closed or next session queued
- [ ] Root README / TODO.md status updated

## Additional files

- [resources.md](resources.md) — curated URLs mapped to TODO modules
- [session-prompt.md](session-prompt.md) — pasteable multi-session prompt
