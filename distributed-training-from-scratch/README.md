# Distributed Training from Scratch

You train one small GPT on many machines. First on one, which is always right. Then with copies,
with shards, with wide layers, in a line, and in a grid. Every way must give the same numbers as
the one machine. At the end machines die in the middle, and nothing is lost:

```
$ python3 run.py
  one machine   time    1804   busy 100%
  copies        time     490   busy  92%  92%  92%  92%   4 machines, each with a quarter of the rows
  shards        time     529   busy  85%  85%  85%  85%   nobody has the whole model
  a line of 3   time    1900   busy  20%  44%  31%        1 batch
  a line of 3   time     944   busy  41%  88%  62%        8 batches
  survive       4 machines go on from step 0; 3 machines go on from step 25; 2 machines go on from step 50
                150 steps later, the largest difference to a run without any death is 3e-13
```

The machines are simulated, so it needs no cluster, and the time is exact. After stage 20,
`python3 real.py` runs the same functions in four real processes that talk through sockets.

Each stage asks for **one function** of at most 12 lines or so, and each one uses those before.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your cluster can do now
```

The pages say `forja …`. That command is `./forja`, in the root of the repository. In place
of `forja test …`, `python3 check.py N` here does the same. You need Python 3.9 or newer, and NumPy.
The page for each stage is in `stages/`.

You should know what a gradient and a transformer layer are. `llm-from-scratch` builds both.

## The path

| Stages | File | When you finish | Its name elsewhere |
|---|---|---|---|
| 1-8 | `talk.py` | Machines add and share arrays, in trees and rings | NCCL, all-reduce |
| 9-16 | `one.py` | **One machine trains**, also with little memory | gradient accumulation, checkpointing |
| 17-18 | `data.py` | Everybody knows which rows to take | DistributedSampler |
| 19-26 | `copies.py` | **Four machines train together**, and send while they compute | DDP |
| 27-36 | `shards.py` | Nobody has the whole model | ZeRO 1, 2 and 3, FSDP |
| 37-46 | `wide.py` | A layer is cut between machines | tensor parallel, Megatron |
| 47-50 | `line.py` | Each machine has some layers | pipeline parallel, 1F1B |
| 51-52 | `grid.py` | Two ways at once | device mesh |
| 53-55 | `experts.py` | Each token visits one expert | mixture of experts |
| 56-57 | `ring.py` | A text that is too long for one machine | ring attention |
| 58-59 | `short.py` | Numbers with 2 bytes | mixed precision, master weights |
| 60-69 | `survive.py` | **A machine dies, and the training goes on** | distributed checkpoints, elastic training |
| 70-71 | `budget.py` | Which way fits? | |

Given, not exercises: `cluster.py` (the machines, the wires and the clock), `model.py` (the GPT
with its gradients), `real.py` and `run.py`.

## Decisions

- **One machine is the truth.** A distributed step that is a little wrong also trains, only
  worse. So each way is compared with one machine, number by number.
- **Every machine runs the same function.** That is how real clusters are programmed. `await`
  marks the places where a machine waits for another one.
- **Time is counted, not measured.** A message costs latency and length, work costs
  multiplications. So "send while you compute" can be checked, and gives the same answer on
  every computer.
- **float64.** So the results agree to 9 digits, and a mistake cannot hide behind rounding.

## Where it stops

- The model has about 2000 weights. You learn who sends what and when, not how to make one GPU fast.
- The wires are simple: each machine has one, and all are equally fast. In real clusters the wires
  inside a computer are much faster than those between them. `interconnects-from-scratch` is about that.
- Data goes through the line with one plan (1F1B). Newer plans have even less waiting.
- The experts have no gradients here, and the ring has no causal mask.
- When a machine dies, the whole run ends and starts again. Nobody is replaced while the others wait.
- A checkpoint is read as a whole by every machine. Large systems read only what they need.
- `write` syncs the file but not the folder, so after a power cut the new name may be missing.
- `budget.py` counts two open layers for shards, and nothing for what the layers save for the
  way back. That is often the largest part.

## Sources

The behaviour follows the documentation of
[DistributedDataParallel](https://docs.pytorch.org/docs/stable/notes/ddp.html) (buckets in reverse
order, and always launched in the same order),
[FSDP](https://docs.pytorch.org/tutorials/intermediate/FSDP_tutorial.html), and the
[Megatron paper](https://arxiv.org/abs/1909.08053). `validate_course.py torch` compares the model,
and five steps in shards, with PyTorch.

## Checking the course itself

```bash
python3 validate_course.py          # random models and clusters, real processes, examples, pages
python3 validate_course.py torch    # needs PyTorch (the version for the CPU is enough)
python3 ../.claude/skills/stage-critic/scripts/critic.py distributed-training-from-scratch   # from the root
```
