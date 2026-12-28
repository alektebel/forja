"""Provided, not an exercise: your compiler and your machines, as far as they go.

    python3 run.py

Every group of stages adds lines. It stops at the first function you have not written.
"""

import json
import pathlib

from isa import show

ADD_UP = """
        LI r1, 10       # i = 10
        LI r2, 0        # sum = 0
        LI r3, 1
top:    
        JZ r1, end
        ADD r2, r2, r1
        SUB r1, r1, r3
        JMP top
end:
        ST r0, r2       # memory[0] = sum
        HALT
"""
WIDTH, HEIGHT = 64, 24
PICTURE = """
// One thread for each point of the picture. Numbers count thousandths: 1500 is 1.5
a = tid % 64 * 47 - 2200;
b = tid / 64 * 96 - 1100;
while ((n < 24) * (x * x + y * y < 4 * 1000 * 1000)) {
    old = x;
    x = (x * x - y * y) / 1000 + a;
    y = 2 * old * y / 1000 + b;
    n = n + 1;
}
mem[tid] = n;
"""
UNEVEN = "if (tid % 2 == 0) { x = tid * 3; } else { x = tid - 7; } mem[tid] = x;"
SAME = "mem[tid] = tid * tid + 1;"


def line(label, value):
    print(f"  {label:<12} {value}", flush=True)


def run():
    from bits import decode, encode
    from isa import Ins
    word = encode(Ins("ADD", d=1, a=2, b=3))
    line("one word", f"{show(decode(word))} = {word:032b}")

    from cpu import CPU, run_threads
    squares = [encode(Ins(*ins)) for ins in (("TID", 1), ("MUL", 2, 1, 1), ("ST", 0, 1, 2), ("HALT",))]
    memory = [0] * 8
    run_threads(squares, memory, 8)
    line("8 threads", f"each wrote its square: {memory}")

    from assembler import assemble
    memory = [0]
    cpu = CPU(assemble(ADD_UP), memory)
    cpu.run()
    line("by hand", f"1 + 2 + ... + 10 = {memory[0]}, in {cpu.steps} steps")

    from lexer import tokens
    line("tokens", " | ".join(text for _, text, _ in tokens("x = 1 + 2 * y;")[:-1]))

    from parse import parse
    line("tree", parse("x = 1 + 2 * y;")[0])

    from codegen import Generator
    small = Generator()
    small.statements(parse("x = tid * 2 + y;"))
    line("code", "  ".join(" ".join(map(str, ins)) for ins in small.code))

    from compiler import compile_text, translate
    code = translate(PICTURE, Generator())
    from registers import find_loops, live_ranges, stretch, allocate
    places = allocate(stretch(live_ranges(code), find_loops(code)))
    slots = sum(isinstance(place, int) for place in places.values())
    line("compiled", f"{len(code)} lines, {len(places)} names, of which {slots} found no register")

    memory = [0] * WIDTH * HEIGHT
    steps = run_threads(compile_text(PICTURE), memory, len(memory))
    print()
    for y in range(HEIGHT):
        print("  " + "".join(" .:-=+*#%@"[min(9, n * 10 // 25)] for n in memory[y * WIDTH:(y + 1) * WIDTH]))
    print()
    line("on the CPU", f"{steps} steps, one thread after the other")

    from kernel import GpuGenerator, efficiency, launch
    for name, text, threads in (("no if", SAME, 64), ("an if", UNEVEN, 64), ("the picture", PICTURE, len(memory))):
        one, eight = [0] * threads, [0] * threads
        steps = run_threads(compile_text(text), one, threads)
        issued, worked = launch(compile_text(text, GpuGenerator), eight, threads)
        same = "same result" if one == eight else "ANOTHER RESULT"
        line(name, f"{same}, {steps / issued:.1f} times fewer instructions read, "
                   f"lanes busy {efficiency(issued, worked):.0%}")


def next_stage():
    """The number and the name of the first function that is not written yet."""
    here = pathlib.Path(__file__).resolve().parent
    for lesson in json.loads((here / "lessons.json").read_text(encoding="utf-8")):
        if f'NotImplementedError("{lesson["target"]}")' in (here / lesson["file"]).read_text(encoding="utf-8"):
            return f"stage {lesson['id']}, {lesson['target']} in {lesson['file']}"
    return "the function that is missing"


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError:
        print(f"\n  Next: {next_stage()}. Then run this again.")
