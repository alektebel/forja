"""How big each stage's tester is: measured, and recorded here on purpose.

`codecraft stage <course> [n]` prints the page a stage deserves before a line of
it is written: the file, what you implement, what the tester will do to it, and
how big that tester is. Two numbers, and only one of them can be recomputed:

  tests    the `assert` statements and explicit `raise`s inside the stage's
           check — the ways that check can reject your file. Always recomputable
           from `<course>/course.py`, which is why it is safe to record it. A
           course whose checks are written around a helper that refuses with an
           `AssertionError` of its own (`tcp-ip-from-scratch`'s `_refuses`) counts
           those calls too: they are the same rejection, spelled once instead of
           twenty times.
  mutants  the planted mistakes the stage's development harness proved the check
           catches. Each one is a wrong implementation the check must notice,
           and for most courses the harness that plants them lived *outside*
           this repository: built while the course was authored and cleaned up
           once it shipped. For the twenty-three courses below the sweep was
           measured and the number is exact; for the other twelve it is
           recoverable nowhere, and `None` says so instead of pretending a
           zero. `infrastructure-from-scratch` is the exception: its batteries
           ship in the course directory (`mutate_NN.py`) and can be re-run at
           any time with `python3 mutate_all.py`.

The pair is the honest answer to "how much does this stage test me": `tests` is
what the check says about itself, `mutants` is what it was proven to catch.

Measured 2026-10-21 against the thirty-five courses that carry a `course.py`,
and 2026-11-08 for `advanced-dsa-from-scratch` (its battery ships as
`_build/mutations.py` + `_build/run_mutations.py`). A check that changes
invalidates its row: re-measure with the course's harness (or
`mutate_all.py <stage>`, which prints the caught and missed counts) and fix the
tuple.
"""

# course slug -> [(tests, mutants), ...] in stage order, None where unmeasured.
STAGES = {
    "autograd-from-scratch": [
        (119, None), (108, None), (155, None), (68, None), (101, None),
        (95, None), (114, None), (101, None), (46, None), (77, None)],
    "rag-from-scratch": [
        (7, None), (5, None), (4, None), (5, None), (4, None), (5, None),
        (3, None), (5, None), (3, None)],
    "vector-index-from-scratch": [
        (20, None), (14, None), (15, None), (17, None), (18, None),
        (22, None), (13, None), (15, None), (11, None), (15, None)],
    "evals-from-scratch": [
        (16, None), (18, None), (23, None), (17, None), (14, None),
        (14, None), (20, None), (17, None), (16, None), (20, None),
        (17, None), (12, None), (14, None)],
    "agents-from-scratch": [
        (30, None), (40, None), (81, None), (33, None), (38, None),
        (1, None), (2, None), (30, None), (57, None), (37, None)],
    "mcp-from-scratch": [
        (35, None), (46, None), (53, None), (98, None), (44, None),
        (3, None), (2, None), (40, None), (88, None), (58, None)],
    "agent-harness-from-scratch": [
        (17, None), (1, None), (30, None), (3, None), (2, None),
        (38, None), (6, None), (3, None), (29, None), (56, None)],
    "benchmark-from-scratch": [
        (22, None), (38, None), (44, None), (34, None), (27, None),
        (40, None), (24, None), (32, None), (40, None), (22, None)],
    "eval-framework-from-scratch": [
        (27, None), (29, None), (53, None), (34, None), (40, None),
        (51, None), (33, None), (43, None), (44, None), (53, None)],
    "cpu-from-scratch": [
        (66, None), (28, None), (39, None), (30, None), (39, None),
        (85, None), (60, None), (47, None), (50, None), (42, None)],
    "os-from-scratch": [
        (53, 35), (97, 49), (100, 59), (127, 62), (93, 69),
        (116, 81), (103, 62), (103, 60), (177, 113), (141, 51)],
    "distributed-training-from-scratch": [
        (46, 49), (69, 57), (89, 60), (83, 54), (45, 54),
        (50, 46), (41, 46), (88, 59), (39, 45), (114, 84)],
    "interconnects-from-scratch": [
        (47, 46), (37, 40), (83, 37), (27, 42), (66, 47),
        (55, 43), (57, 43), (54, 38), (86, 47), (91, 55)],
    "queue-and-workers-from-scratch": [
        (26, 38), (59, 40), (28, 33), (74, 40), (47, 40),
        (56, 40), (92, 40), (59, 39), (90, 40), (56, 36)],
    "orchestration-from-scratch": [
        (77, 51), (71, 47), (62, 46), (58, 70), (60, 49),
        (54, 40), (45, 48), (78, 49), (34, 64), (84, 62)],
    "durable-execution-from-scratch": [
        (77, 49), (71, 14), (77, 49), (83, 60), (85, 56),
        (52, 55), (66, 62), (102, 83), (58, 55), (97, 47)],
    "sandbox-capabilities-from-scratch": [
        (68, 48), (75, 54), (55, 39), (83, 42), (71, 50),
        (72, 60), (62, 54), (113, 51), (79, 53), (62, 43)],
    "agent-metrics-from-scratch": [
        (75, 43), (50, 40), (51, 45), (47, 47), (43, 49),
        (41, 47), (48, 39), (89, 67), (92, 61), (115, 72)],
    "tcp-ip-from-scratch": [
        (95, 42), (109, 57), (169, 70), (123, 64), (174, 77),
        (112, 57), (65, 43), (82, 46), (129, 58), (71, 40)],
    "concurrent-servers-from-scratch": [
        (133, 64), (72, 60), (138, 89), (88, 61), (110, 70),
        (91, 84), (114, 90), (114, 71), (174, 118), (71, 50)],
    "mqtt-broker-from-scratch": [
        (72, 43), (106, 69), (81, 44), (80, 63), (123, 66),
        (151, 67), (95, 58), (131, 86), (60, 64), (85, 40)],
    # Measured 2026-10-30 from the assembled `course.py` with the same recipe
    # (asserts + explicit raises + `_refuses` calls). The mutation sweep for
    # this course was not run, so the second number is None rather than a zero.
    "websocket-from-scratch": [
        (50, None), (34, None), (29, None), (34, None),
        (32, None), (22, None), (36, None), (57, None)],
    # Measured 2026-10-16 from the assembled `course.py` with the same recipe the
    # rows above follow (asserts + explicit raises + refusal calls + the two
    # rejections inside the shared helper), re-derived against L2's, mqtt's,
    # rag's and agents' recorded rows before it was applied; the mutants are the
    # `.fde-dev` harness's sweep, `mutate_all.py <stage>`, all twelve green.
    # 2026-12-05: the twelve modules were split into 92 one-behaviour stages. Tests
    # are re-counted per stage (asserts + refusal calls in the stage's helpers);
    # mutants were measured per module and are booked on each module's first stage.
    "fde-from-scratch": [
        (20, 87), (23, None), (9, None), (15, None), (7, None),
        (4, None), (4, None), (5, None), (3, None), (3, None),
        (11, None), (17, None), (13, None), (20, None), (43, 78),
        (9, None), (29, None), (8, None), (25, None), (17, 76),
        (7, None), (18, None), (6, None), (10, None), (22, None),
        (22, None), (33, 65), (17, None), (31, None), (15, None),
        (19, None), (11, None), (21, 77), (14, None), (13, None),
        (14, None), (12, None), (7, None), (19, None), (40, None),
        (14, 67), (9, None), (19, None), (14, None), (9, None),
        (11, None), (31, None), (24, 74), (7, None), (2, None),
        (6, None), (3, None), (15, None), (12, None), (24, None),
        (30, 68), (24, None), (6, None), (13, None), (22, None),
        (16, None), (10, 54), (5, None), (8, None), (9, None),
        (4, None), (15, None), (9, None), (20, 75), (7, None),
        (6, None), (9, None), (3, None), (26, None), (23, 79),
        (6, None), (5, None), (5, None), (6, None), (25, None),
        (6, None), (7, None), (27, None), (6, None), (15, 84),
        (12, None), (5, None), (24, None), (21, None), (12, None),
        (3, None), (7, None)],
    "agentic-retrieval-from-scratch": [
        (74, 50), (104, 64), (93, 58), (95, 56), (91, 57),
        (84, 51), (75, 52), (82, 56), (94, 57), (101, 88)],
    # Measured 2026-10-17 from the assembled `course.py` with the same recipe, and
    # the mutants are the `.m1-dev` harness's sweep, `mutate_all.py <stage>`,
    # re-measured from the harness itself after the last check edit.
    "credit-lifecycle-from-scratch": [
        (104, 71), (101, 67), (87, 63), (49, 56), (44, 58),
        (63, 55), (81, 57), (38, 68), (87, 78), (73, 70)],
    # Measured 2026-10-17 from the assembled `course.py` with the same recipe, and
    # the mutants are the `.g7-dev` harness's sweep, `mutate_all.py <stage>`,
    # re-measured from the harness itself after the last check edit.
    "shell-from-scratch": [
        (102, 75), (73, 45), (116, 75), (83, 55), (87, 68),
        (72, 22), (152, 32), (72, 45), (59, 52), (49, 37)],
    # Measured 2026-10-20 from the assembled `course.py` with the same recipe, and
    # the mutants are the `.i2-dev` harness's sweep, `mutate_all.py <stage>`,
    # re-measured from the harness itself after the last check edit.
    "transformer-inference-physics": [
        (17, 15), (13, 12), (17, 14), (18, 16), (12, 11),
        (12, 11), (12, 13), (12, 13), (14, 14), (13, 16)],
    # Measured 2026-10-20 from the assembled `course.py` with the same recipe, and
    # the mutants are the `.h8-dev` harness's sweep, `mutate_all.py <stage>`,
    # re-measured from the harness itself after the last check edit.
    "failover-from-scratch": [
        (15, 13), (17, 13), (18, 12), (13, 13), (14, 13),
        (14, 13), (11, 13), (13, 13), (21, 13), (11, 13)],
    # Measured 2026-10-21 with the same recipe (check_N bodies over the
    # course's own solutions), mutants from each course's own battery:
    # mutate_irb 21/21, mutate_cws 23/23, mutate.py (distressed) 21/21,
    # mutate.py (lbo) 33/33, mutation_battery 37/37, all MISSED: 0. The two
    # unmeasured ones carry None rather than a zero.
    "credit-origination-from-scratch": [
        (78, None), (62, None), (76, None), (66, None), (97, None),
        (63, None), (94, None), (40, None), (34, None), (37, None)],
    "irb-capital-from-scratch": [
        (15, 2), (13, 2), (10, 2), (7, 2), (7, 3),
        (6, 2), (6, 2), (7, 2), (6, 2), (4, 2)],
    "collections-workout-from-scratch": [
        (19, 3), (11, 2), (12, 2), (12, 3), (11, 0),
        (16, 2), (10, 2), (13, 3), (12, 3), (14, 3)],
    "distressed-debt-from-scratch": [
        (42, 3), (24, 2), (22, 2), (22, 2), (20, 2),
        (32, 2), (29, 2), (26, 2), (31, 2), (46, 2)],
    "lbo-model-from-scratch": [
        (25, 4), (22, 4), (17, 4), (18, 3), (23, 3),
        (14, 3), (26, 3), (16, 3), (15, 2), (21, 4)],
    # Measured 2026-11-11: `tests` is the assert/raise count inside each check;
    # `mutants` is the one-per-stage battery in `_build/mutations.py`, run with
    # `python3 _build/run_mutations.py` (MISSED: 0/12).
    "sas-lgd-from-scratch": [
        (3, 1), (3, 1), (3, 1), (2, 1), (2, 1), (2, 1),
        (3, 1), (2, 1), (1, 1), (3, 1), (2, 1), (2, 1)],
    "blockchain-from-scratch": [
        (31, 5), (16, 4), (10, 2), (12, 3), (11, 3),
        (11, 4), (8, 3), (10, 3), (11, 5), (16, 5)],
    "linux-device-driver-from-scratch": [
        (10, None), (11, None), (7, None), (6, None), (7, None), (6, None),
        (5, None), (7, None), (6, None), (6, None), (9, None), (11, None)],
    # Measured 2026-10-21 at graduation. `tests` is the surface/probe rejects in
    # each `check_N` body plus the shared `_tested` surface assert — the module's
    # own `_test()`, which the check also runs, is not counted here (it lives in
    # the template, not the grader). The mutants are this repo's own anchored
    # batteries: `mutate_all.py` → 475/475, every stage MISSED 0, re-measured
    # after the last battery edit.
    "infrastructure-from-scratch": [
        (4, 30), (3, 26), (3, 30), (3, 30), (4, 29),
        (4, 23), (5, 14), (4, 30), (3, 30), (6, 30),
        (5, 18), (5, 30), (3, 24), (3, 21), (5, 30),
        (9, 30), (3, 30), (4, 20)],
    "physics-engine-from-scratch": [
        (53, 35), (26, 36), (20, 36), (8, 36), (10, 36),
        (8, 35), (23, 35), (14, 35), (12, 36), (5, 39)],
    "rasterizer-from-scratch": [
        (39, 36), (22, 35), (24, 35), (38, 35), (35, 37),
        (34, 35), (44, 35), (28, 37), (46, 37), (38, 47)],
    "advanced-dsa-from-scratch": [
        (12, 3), (18, 3), (17, 3), (11, 2), (19, 3),
        (13, 2), (13, 3), (13, 3), (12, 3), (10, 4)],
}


def for_course(name):
    """{stage id: (tests, mutants)} for one course; empty when not measured."""
    return {i + 1: pair for i, pair in enumerate(STAGES.get(name, []))}


def totals(name):
    """(stages, tests, mutants) for one course, mutants summed over measured ones."""
    rows = STAGES.get(name, [])
    return (len(rows),
            sum(pair[0] for pair in rows),
            sum(pair[1] for pair in rows if pair[1] is not None))
