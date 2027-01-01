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
| 87-96 | `tune.py` | Supervised fine-tuning: prompt and answer, a loss on the answer only, one step for any loss, greedy answers and accuracy |
| 97-102 | `prefer.py` | Preferences: Bradley-Terry, DPO, pairs from the model's own mistakes, and DPO's failure with its fix (RPO) |
| 103-110 | `reinforce.py` | RLVR with GRPO: a reward a program checks, group advantages, PPO's clip, DeepSeekMath's KL, the loop |
| 111-116 | `whole.py` | **The whole way as one chain**: the refined web, pretraining on it, SFT with replay, GRPO, one scorecard |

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
`python3 llm.py` ends with an experiment of the kind those papers run: the same model, the same
200 steps (the same number of tokens seen), two different texts. On our small web:

```
  the web      1083 pages, 508 of them tidy
  refined      52,238 of 498,847 characters are left
  from the web loss on new text after 200 steps: a quarter of the web as it is 1.19, refined 0.75
```

Read it with care, because it flatters the pipeline:

- The judge's good pages, the stories of `web.py` and the test text come from the same
  generator. The judge learns "story, not chatter", and so picks the test's own kind of text. The
  papers measure on benchmarks that were made apart from the data. Here the gap is mostly domain.
- The refined text is about 11,000 tokens, seen some 7 times; the raw one is 65,000, seen once.
- Taking the test lines out does not show memory here: the pages full of test lines already
  fail `tidy` (their template repeats itself), and removing as many random lines raises the loss
  by about as much. It is hygiene, not a measured effect.

Some numbers differ from the papers on purpose, and some because the papers disagree:

- FineWeb's text says 0.1 for repeated characters in lines, its table and code say 0.01. We use 0.1.
  Gopher itself has 0.3 of lines and 0.2 of characters.
- C4's line and sentence counts are those of FineWeb's code (datatrove).
- Gopher counts the characters of repeated groups of words. We count the words.
- The Bloom filter sees groups of 13 words, as DCLM. MinHash, which FineWeb uses, is in
  `data-curation-from-scratch`.
- The judge reads words and pairs, like DCLM's fastText, not the embeddings of FineWeb-Edu.

## The heads

Stages 72 to 86 build the ways to keep less than every key and value: GQA, MQA, MLA (with the
absorbed query that DeepSeek uses when it writes), DSA's indexer and top-k, sliding windows, and
FlashAttention's tiles, which change no number, only where they live. Each is checked against
plain NumPy. `llm.py` trains each for 200 steps:

```
  heads        mha     keeps 64            numbers per token and layer, loss 0.66
               gqa     keeps 32            numbers per token and layer, loss 0.76
               mqa     keeps 16            numbers per token and layer, loss 0.79
               mla     keeps 12            numbers per token and layer, loss 0.84
               window  keeps 64, 8 tokens  numbers per token and layer, loss 0.81
```

One seed, a tiny model, few steps. Between seeds MHA moves by about 0.05, so GQA against MQA is
not settled here; MHA against MLA is. At this size every number of the cache matters; DeepSeek
reports MLA as good as MHA at 236 billion weights, which this does not test. DSA is not in the
table: at 48 tokens, choosing 8 of them saves nothing and the indexer learns nothing (it gets no
gradient here; in DeepSeek V3.2 it learns from the main attention).

## After pretraining

Stages 87 to 110 take the story model and teach it the 100 sums of two digits from `tasks.py`,
three ways. `llm.py` prints:

```
  sums         the story model answers 0% of the 100 sums of two digits
  fine-tuned   after 400 steps on the answers: 44%
  then         100 more of the same     63%
               DPO on its mistakes      7%
               DPO + the right answer   49%
               GRPO, 800 groups         49%
  no signal    12% of GRPO's groups were all right or all wrong
```

One run is not enough to rank them. Four runs (two seeds, 300 and 400 steps of SFT):

| start (SFT) | 100 more SFT | DPO | DPO + NLL | GRPO, 800 groups |
|---|---|---|---|---|
| 23% | 47% | 10% | 31% | 28% |
| 57% | 68% | 7% | 48% | 70% |
| 44% | 60% | 7% | 49% | 49% |
| 76% | 69% | 12% | 62% | 93% |

What holds in all four:

- **DPO alone breaks the model.** Its loss falls close to 0, but it gets there by pushing down
  both answers: the chosen ones lose likelihood too, and the sums it already knew lose the most.
  It ends up saying the same answer to everything. This is known (likelihood displacement); the
  SFT term on the chosen answers (RPO, stage 101) stops it, but here it does not help either.
- **With the right answers at hand, copying them is hard to beat.** DPO and GRPO exist for when
  you can compare or check answers but cannot write them. Here a program writes them.
- **GRPO against more SFT is not settled:** it wins twice and loses twice. It needs a model that
  already gets some right: from 23% it barely moves.

What does not hold: this is memory, not arithmetic. 100 facts, 30,880 weights, and the same sums
for training and grading. Nothing here says the model can add numbers it has not seen.

DPO and GRPO need smaller steps than SFT (0.001 and 0.0001 against 0.01): with Adam every weight
moves about lr per step, and with noisy RL gradients a large lr is a random walk. At 0.003,
GRPO made the model worse.

## The whole way

Until stage 110 each part trains its own small model. Stages 111 to 116 chain them: the web,
refined as in stage 70 (with the test lines kept out), pretrains a new model; it is tuned on the
sums and reinforced with GRPO. `llm.py` ends with:

```
  end to end   the web, refined -> pretrained: loss on stories 0.62, sums 0%
               tuned with replay, then GRPO:  loss on stories 1.19, sums 86%
```

Without replay the same chain gets 98% of the sums, and its loss on stories goes to 17.5: it
forgot the language. The forgetting comes from SFT; GRPO, held near its reference by the KL term,
barely moves the loss:

| pieces of the web mixed into SFT | loss on stories (0.62 before) | sums after SFT | after GRPO |
|---|---|---|---|
| none | 17.2 | 80% | 98% |
| 100 | 1.91 | 62% | 92% |
| 300 | 1.17 | 53% | 86% |

Replay keeps much of the language, not all of it, and costs sums. One seed; the same caution as
above.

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
