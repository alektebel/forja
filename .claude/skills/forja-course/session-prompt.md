# Pasteable multi-session prompt

Copy into a new agent chat (Qwen / Cursor / Claude) when continuing a course.

---

You are building a forja graded course in **aws-from-scratch style**.

## Required reading (in order)

1. `/home/diego/Desarrollo/forja/PHILOSOPHY.md`
2. `/home/diego/Desarrollo/forja/.claude/skills/forja-course/SKILL.md`
3. `/home/diego/Desarrollo/forja/.claude/skills/forja-course/resources.md`
4. `/home/diego/Desarrollo/forja/.claude/skills/graded-module/SKILL.md`
5. `/home/diego/Desarrollo/forja/aws-from-scratch/README.md` (voice + shape)
6. The module's `DESIGN.md` and `SESSION.md` (create DESIGN in session 0 if missing)

## This session

- Module path: `<MODULE>`
- Session number: `<N>`
- Deliver **only** the row for session N in `DESIGN.md` / `SESSION.md`
- Do not expand the mechanism table
- Do not start unrelated TODO items

## Exit gate

Stop when the session's exit gate is green. Then:

1. Append a "Session N done" block to `SESSION.md`
2. List exact next-session start point
3. Do not commit unless the user asked

## Hard rules

- `check.py` never imports `solutions/`
- Stdlib-first; simulate time/GPU with ints
- Assertion messages name the likely cause
- Every "thing people get wrong" needs a check and later a mutation
- Cite specific resource URLs from `resources.md` in docstrings

---

## Session 0 only (design)

If `DESIGN.md` is missing: write the design brief from the forja-course skill,
pick resources from `resources.md`, propose the session plan, and **stop for
approval** before writing solutions.
