# LLM From Scratch

One program that grows. At stage 1 it splits text into bytes. At stage 18 it writes its
first words, badly. At stage 43 you train a GPT, and at stage 44 it answers you:

```
$ python3 llm.py
  bigram says  '... mia still has the red boat.'       counts pairs, cannot look back
  training     loss on new text 5.92 -> 0.58
  GPT says     '... mia still has the red kite.'       read it two sentences ago
  with cache   19x less work
```

Each stage asks for **one function**. `python3 llm.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 llm.py            # see what your program can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same.

The page for each stage is in `stages/`. You need Python 3 and, from stage 25,
NumPy (`pip install numpy`). In the browser both are already there.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-8 | `tokenizer.py` | Text becomes tokens and back |
| 9-15 | `sampling.py` | Scores become a choice |
| 16-18 | `bigram.py` | **It writes.** One token of memory |
| 19-22 | `attention.py` | A token can look back |
| 23-24 | `rope.py` | It knows how far back |
| 25-33 | `model.py` | A whole transformer, with random weights |
| 34-43 | `train.py` | **It learns**, and beats the bigram on new text |
| 44-48 | `generate.py` | **It answers**, then does so with 19x less work |
| 49-53 | `clean.py` | A page from the web loses its menu, or is thrown away |
| 54-63 | `copies.py` | Copies are found, across pages and inside them, and the test is taken out |
| 64-69 | `judge.py` | A small model grades pages, and keeps the best |
| 70-71 | `refine.py` | **Better data, not more steps**: the loss shows what cleaning is worth |
| 72-86 | `heads.py` | GQA, MQA, MLA, DSA, windows and FlashAttention's tiles, and **what each costs in loss** |

Given, not exercises: `corpus.py` (the text), `web.py` (a small, dirty web around the same
stories), `engine.py` (arrays with gradients) and `llm.py` (the program). To build the engine too, take `autograd-from-scratch`.

## Decisions

- **Lists first, NumPy later.** On lists you can print every number of attention.
  Training on them would take hours, so stage 25 switches to arrays.
- **Gradients are given.** Writing them is a course of its own.
- **A made-up text.** Each scene says who has what and asks again two sentences later.
  You can tell at once if the model looks back, which a loss number does not show.
- **The seed is fixed.** With other seeds training sometimes needs more steps: in our
  runs 9 of 11 learned to look back within 600.

## The data part

Stages 49 to 71 follow [FineWeb](https://arxiv.org/abs/2406.17557),
[DCLM](https://arxiv.org/abs/2406.11794) and [Deduplicating Training Data](https://arxiv.org/abs/2107.06499).
`python3 llm.py` ends with the experiment that those papers repeat thousands of times: the same
model, the same 200 steps, two different texts. On our small web:

```
  the web      1083 pages, 508 of them tidy
  refined      52,396 of 498,847 characters are left
  from the web loss on new text after 200 steps: a quarter of the web as it is 1.19, refined 0.76
```

Some numbers differ from the papers on purpose, and some because the papers disagree:

- FineWeb's text says 0.1 for repeated characters in lines, its table and code say 0.01. We use 0.1.
- Gopher counts the characters of repeated groups of words. We count the words.
- The Bloom filter sees groups of 13 words, as DCLM. MinHash, which FineWeb uses, is in
  `data-curation-from-scratch`.
- The judge reads words and pairs, like DCLM's fastText, not the embeddings of FineWeb-Edu.
- Taking the test lines out makes the test loss go UP. That is the point: the lower number was
  partly memory.

## Where it stops

The model has 30,880 weights and knows one tiny world. It has no chat training, no GPU
and no large text. Next: `context-caching` for caches shared between users,
`distributed-training-from-scratch` for many machines.

## For authors

Text and metadata live in `lessons.json`, code in `solutions/`. Templates and `stages/`
are generated. After any change:

```bash
python3 .claude/skills/graded-module/scripts/make_templates.py llm-from-scratch llm-from-scratch/_build/hints.py
python3 codecraft/cli.py guides --write --force      # then keep only this course's changes
python3 llm-from-scratch/validate_course.py
python3 .claude/skills/stage-critic/scripts/critic.py llm-from-scratch
```

The critic plants 258 bugs, and each must be caught by its own stage. It also writes correct
variants, and each must be accepted.
