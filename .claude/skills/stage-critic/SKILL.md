---
name: stage-critic
description: Run the critic loop over a graded course until every stage is one simple, CodeCrafters-style step whose test catches real bugs. Use after building, splitting or editing a check-mode course (check.py + lessons.json), when asked to critique or simplify stages, or when a learner reports that a stage is unclear, too big, or passes with wrong code.
---

# Stage critic

A loop: **gates → blind learner → hostile reader → fix → again**, at most three rounds.
The order matters. Opinions come after proof, because two models can agree that a broken
test looks fine.

## 1. Gates (a script, no judgement)

```bash
python3 .claude/skills/stage-critic/scripts/critic.py <course>             # all
python3 .claude/skills/stage-critic/scripts/critic.py <course> --stage 9   # after one fix
```

It proves that solutions pass, empty templates are all TODO, stage N passes with only
stages 1..N written, and every planted bug is caught by its own stage. It also refuses
stages with two targets, predictions that answer themselves, and hints with code.

It also runs the `ACCEPTED` variants in `_build/mutations.py`: correct code that is not the
solution. Refusing correct code is worse than missing a bug, because the learner has
nothing to fix. Add one whenever you tighten a check.

`BLOCK` must be fixed. `NOTE` must be read: fix it or say why it stays. **If a bug is
MISSED, strengthen the check. Never delete or soften the bug**, unless you can show that
the changed code is also correct.

When you add bugs to `_build/mutations.py`, plant what a learner would really write:
forgotten scaling, the wrong side of a tie, an argument ignored, a function that does
nothing. "Returns the input unchanged" catches more weak checks than any other.

**Vary the numbers.** A check that always uses the same start time 0, rate 1, window 10 or
alphabetical names cannot see an argument that is ignored or written in. In one course this
alone hid about half of the 17 holes that a second reviewer found after 335 of 335 planted
bugs were caught. The score only counts the bugs that somebody thought of.

Bugs and correct variants that replace a whole function can be written as such: see
`infrastructure-from-scratch/_build/variants.py`.

## 2. Blind learner (a fresh agent)

It tests the pages, which the script cannot. Copy to an empty scratch folder only what a
learner sees: templates, provided files, `check.py`, `stage_checks.py`, `lessons.json`,
`stages/`. **Not** `solutions/` or `_build/`. Then ask an agent, for each stage in order:

1. Read `stages/NN-*.md` and the stub. Write the function from those alone. Do not open
   `stage_checks.py`.
2. Run `python3 check.py NN`. Record the number of attempts.
3. If the first attempt failed, say which sentence was missing or misleading. If you had
   to guess, say what, even if the guess was right.

A stage that a strong model fails at first try is a badly written page, not a hard stage.
A guess that happened to be right is a defect too: the learner may guess differently.

## 3. Hostile reader (a fresh agent, without your opinions)

Give it the pages and the solutions. For each stage it answers with evidence:

- **One thing?** Can the task be said without "and then"? Would half of it be a stage?
- **Too small?** A function that teaches nothing (a plain dot product) belongs inside
  its neighbour. One simple thing is not the same as one trivial thing.
- **Why now?** Does the context name a problem that the learner already has at this point?
- **Visible?** After this stage, what can the program do that it could not do before?
- **Given away?** Does the page, an example, a hint or a docstring contain the answer?
- **Fair?** Write the function another correct way. Does the test refuse it, or ask for
  something the page never said? If so it goes into `ACCEPTED`, then fix the check.
- **Tested?** Name one wrong implementation that would still pass. If there is one, it
  goes into `mutations.py` first, and then the check is fixed.
- **Plain?** Any word a beginner in this subject has not met yet on an earlier page?

It returns `stage · BLOCK or NOTE · quote · problem · proposed fix`. It must check that a
problem exists before reporting it, and may return nothing.

## 4. Fix and repeat

Fix at the source: `lessons.json` and `solutions/`, never the generated templates or
pages. Regenerate, then run the gates again, since a clearer page can break a test.
Repeat steps 2 and 3 **only for the stages that changed**.

Stop when a round brings no BLOCK. If the third round still has some, stop and report
them. Do not lower a gate to finish.

Finally run the course's own program and **read its output**. In `llm-from-scratch` all
gates were green while the trained model still forgot the first sentence, which was the
point of the course. If training or chance is involved, try several seeds before you
trust a threshold.
