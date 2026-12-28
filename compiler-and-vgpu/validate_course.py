"""Check the parts of the course that a learner never edits.

The official compiler must agree with a small interpreter that shares only the parser with
it, on random programs and both machines. And the stage pages must match lessons.json. The critic
(.claude/skills/stage-critic) does the rest.

    python3 validate_course.py [programs]
"""

import json
import pathlib
import random
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT.parent), str(ROOT)]
THREADS, CELLS = 11, 40
NAMES = [f"v{i}" for i in range(9)]


def expression(rng, depth):
    if depth == 0 or rng.random() < 0.25:
        return rng.choice([str(rng.randrange(12)), "tid", rng.choice(NAMES), rng.choice(NAMES),
                           str(rng.randrange(2 ** 33))])
    if rng.random() < 0.08:
        return f"mem[tid + {THREADS * rng.randrange(3)}]"
    if rng.random() < 0.08:
        return f"-({expression(rng, depth - 1)})"
    if rng.random() < 0.15:
        return f"({expression(rng, depth - 1)}) {rng.choice('/%')} {rng.choice([1, 3, 7, 5000])}"
    op = rng.choice(["+", "-", "*", "<", ">", "<=", ">=", "==", "!="])
    return f"({expression(rng, depth - 1)} {op} {expression(rng, depth - 1)})"


def block(rng, depth, loops):
    lines = []
    for _ in range(rng.randrange(1, 5)):
        kind = rng.random()
        if kind < 0.2 and depth:
            lines.append(f"if ({expression(rng, 2)}) {{ {block(rng, depth - 1, loops)} }}")
            if rng.random() < 0.6:
                lines[-1] += f" else {{ {block(rng, depth - 1, loops)} }}"
        elif kind < 0.35 and depth and len(loops) < 6:
            count = f"loop{len(loops)}"
            loops.append(count)
            lines.append(f"{count} = 0; while ({count} < {rng.choice(['3', 'tid % 5'])}) "
                         f"{{ {block(rng, depth - 1, loops)} {count} = {count} + 1; }}")
        elif kind < 0.45:
            lines.append(f"mem[tid + {THREADS * rng.randrange(3)}] = {expression(rng, 2)};")
        else:
            lines.append(f"{rng.choice(NAMES)} = {expression(rng, rng.randrange(1, 5))};")
    return " ".join(lines)


def interpret(program, memory, tid):
    """Runs the tree as it comes from the parser."""
    def cut(n):
        n &= 0xFFFFFFFF
        return n - (1 << 32) if n >> 31 else n

    def value(node):
        kind = node[0]
        if kind == "num":
            return cut(node[1])
        if kind == "var":
            return names.get(node[1], 0)
        if kind == "tid":
            return tid
        if kind == "mem":
            return memory[value(node[1])]
        a, b = value(node[1]), value(node[2])
        if kind in "/%":
            whole = int(a / b)              # exact enough: 32-bit numbers in a 64-bit float
            return cut(whole if kind == "/" else a - b * whole)
        return cut(int({"+": a + b, "-": a - b, "*": a * b, "<": a < b, ">": a > b, "<=": a <= b,
                        ">=": a >= b, "==": a == b, "!=": a != b}[kind]))

    def do(statements):
        for kind, *parts in statements:
            if kind == "set":
                names[parts[0]] = value(parts[1])
            elif kind == "store":
                memory[value(parts[0])] = value(parts[1])
            elif kind == "if":
                do(parts[1] if value(parts[0]) else parts[2])
            else:
                while value(parts[0]):
                    do(parts[1])
    names = {}
    do(program)


def programs(first, last):
    from compiler import compile_text
    from cpu import run_threads
    from kernel import GpuGenerator, launch
    from parse import parse
    for seed in range(first, last):
        rng = random.Random(seed)
        # Only some variables are read at the end. The others may die inside a loop.
        ends = rng.sample(NAMES, rng.randrange(1, 5))
        text = block(rng, 3, []) + " " + " ".join(f"mem[tid] = mem[tid] * 3 + {name};" for name in ends)
        start = [rng.randrange(-99, 99) for _ in range(CELLS)]
        want, cpu, gpu = list(start), list(start), list(start)
        for tid in range(THREADS):
            interpret(parse(text), want, tid)
        words = compile_text(text)
        run_threads(words, cpu, THREADS)
        launch(compile_text(text, GpuGenerator), gpu, THREADS)
        assert cpu == want, f"CPU, seed {seed}: {text}"
        assert gpu == want, f"GPU, seed {seed}: {text}"
    return last - first


# What the examples on the pages need before they begin. {stage: code}
BEFORE = {
    8: "t = Thread(0); t.registers[1:3] = 6, 7", 9: "t = Thread(0)", 12: "cpu = CPU([encode(Ins('LI', d=1)), encode(Ins('HALT'))], [])",
    11: "cpu = CPU([], [])", 13: "cpu = CPU([encode(Ins('HALT'))], [])",
    14: "words = [encode(Ins(*i)) for i in (('TID', 1), ('ST', 0, 1, 1), ('HALT',))]",
    49: "gpu = GPU([], [], range(3))", 50: "gpu = GPU([], [], range(2)); gpu.pc = 4; [l.registers.__setitem__(1, 1) for l in gpu.lanes]",
    51: "gpu = GPU([], [], range(3)); gpu.lanes[0].registers[1] = gpu.lanes[2].registers[1] = 1",
    52: "gpu = GPU([], [], range(3)); gpu.active = {0, 2}; gpu.stack = [({0, 1, 2}, {1})]",
    53: "gpu = GPU([], [], range(3)); gpu.lanes[2].registers[1] = 1",
    54: "g = GpuGenerator()", 55: "g = GpuGenerator()",
}


def examples():
    """The examples on the pages say what the official code really does."""
    import doctest
    import importlib
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = {}
    for file in ("isa", *dict.fromkeys(lesson["file"][:-3] for lesson in lessons)):
        names.update(vars(importlib.import_module(file)))
    for lesson in lessons:
        own = {**names, "g": names["Generator"]()}
        exec(BEFORE.get(lesson["id"], ""), own)
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", own, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons)


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("compiler-and-vgpu")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    print(f"{programs(0, count)} random programs give the same result three ways")
    print(f"{examples()} examples are true")
    print(f"{pages()} stage pages match lessons.json")
