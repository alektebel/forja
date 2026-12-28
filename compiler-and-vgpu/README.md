# Compiler and Virtual GPU

You build two machines and a compiler. At the end, this program draws a picture on both:

```
a = tid % 64 * 47 - 2200;
b = tid / 64 * 96 - 1100;
while ((n < 24) * (x * x + y * y < 4 * 1000 * 1000)) {
    old = x;
    x = (x * x - y * y) / 1000 + a;
    y = 2 * old * y / 1000 + b;
    n = n + 1;
}
mem[tid] = n;
```

It runs once for each point. The CPU runs one after the other and does 633216 steps. The GPU
runs eight together, so it should read 8 times fewer instructions. It reads 6.8 times
fewer, and the last stages show where the rest goes.

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your machines can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same. You need Python 3 and nothing else. The page
for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-6 | `bits.py` | An instruction is a number, and back |
| 7-14 | `cpu.py` | **A program runs**, also in many threads |
| 15-19 | `assembler.py` | You can write programs by hand |
| 20-22 | `lexer.py` | Text becomes words |
| 23-30 | `parse.py` | Words become a tree |
| 31-32 | `tree.py` | The tree is smaller and simpler |
| 33-39 | `codegen.py` | The tree becomes code, with as many registers as it likes |
| 40-47 | `registers.py` | It fits into 8 registers |
| 48 | `compiler.py` | **The picture appears** |
| 49-53 | `gpu.py` | Eight threads share one program counter |
| 54-56 | `kernel.py` | **The same picture, with 6.8 times fewer instructions** |

Given, not exercises: `isa.py` (the instructions that both machines know) and `run.py`.

## What the parts are worth

Steps on the CPU for the picture, with one part changed:

| Change | Steps |
|---|---|
| nothing | 633216 |
| moves stay (39) | 678480 |
| 3 registers in place of 6 (46) | 783072 |
| the name that ends *first* goes to a slot (44) | 1183824 |
| constants are not folded (32) | 633216 |

The last row is not a mistake. 4 * 1000 * 1000 becomes 4000000, and that is too large for
one LI: it takes five instructions again. Folding helps when the result is small.

And the same picture with more lanes:

| Lanes | Times fewer instructions read | Lanes busy |
|---|---|---|
| 2 | 1.9 | 96% |
| 8 | 6.8 | 85% |
| 32 | 19.4 | 61% |
| 64 | 29.6 | 46% |

All lanes wait for the slowest. The wider the group, the more of them wait.

## Decisions

- **One language for both machines.** Only `if` and `while` become other code. So you see
  exactly what a GPU changes, and nothing else.
- **8 registers, two of them for moving things in and out.** Real machines have 16, 32 or,
  on a GPU, hundreds. With few, you need the hard part of a compiler from the first picture on.
- **The checks run your code.** They do not compare it with the official code, except where
  the page asks for an exact answer.

## Where it stops

The numbers count instructions, not seconds. A real GPU often waits for its memory, and here
the memory is free. There is one core, and no barrier or shared memory for a group. The
language has no functions, no types and no arrays of its own. Next: `cpu-from-scratch` builds
the machine from gates and a pipeline, `c-compiler` has a real language, and
`cuda-from-scratch` needs a real GPU.

`python3 validate_course.py` compares the official compiler with a small interpreter that
shares only the parser with it, on random programs and on both machines.
