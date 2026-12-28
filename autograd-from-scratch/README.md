# Autograd from Scratch

A network learns by asking each of its weights: does the error grow if you grow? You build
the engine that answers for all of them at once. At the end it trains a small GPT:

```
a network      25 weights, 300 steps, 2.3 seconds: error 1.70 -> 0.08, 100 of 100 points right
the same net   300 steps with arrays: 29 times faster
a GPT          17056 weights. It should sort 5 digits that it never saw. At first 0% are right
               after 400 steps: loss 0.008, 100% right
               95754=45579
memory         873641 numbers wait for the way back. With checkpoints 144037
```

PyTorch does the same with the same idea. The engine has about 300 lines. The third of them that
matters is yours, and the rest is given.

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your engine can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same. You need Python 3 and, from stage 14, NumPy
(`pip install numpy`). The page for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-2 | `slope.py` | You find slopes by trying. Slow, but it will check all the rest |
| 3-9 | `value.py` | Numbers remember how they were made, and **one walk gives all slopes** |
| 10-13 | `net.py` | **A network learns a circle** |
| 14-26 | `tensor.py` | The same for whole arrays |
| 27-32 | `layers.py` | **A GPT learns to sort**, and keeps a sixth of its results if you like |

Given, not exercises: `gpt.py` (the model, made only of your operations) and `run.py`.

## Decisions

- **Numbers first, arrays later.** With single numbers a slope is a number that you can print.
  Arrays only change how it is written down, and make it fast.
- **Trying checks everything.** `largest_gap` and `worst_gap` compare your slopes with those
  that you find by moving a number a little. That shows that the way back belongs to the result.
  It does not show that the result is the one you wanted.
- **Each walk begins with 0.** In PyTorch the grads of two walks add up until you clear them,
  and forgetting it is a common mistake.
- **`back` returns grads and changes nothing.** So each operation can be checked alone.

## Where it stops

No GPU, no slopes of slopes, and few operations. All results stay in memory until the end,
also those that are not needed. And exactly where a function has a corner, as `relu` has at 0,
trying gives another slope, although yours is not wrong. The times above are from one computer.
The memory counts results that wait. In bytes, the highest
point of the whole step only falls to about 70%. And a function in a checkpoint may use nothing
but its inputs.

`python3 validate_course.py` builds random calculations and compares their slopes, also those of
the GPT. Next: `llm-from-scratch` builds a larger GPT on such an engine.
