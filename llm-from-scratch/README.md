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
| 117-126 | `experts.py` | Mixture of experts: top-k routing, gates, the load of each expert, Switch's balance loss, DeepSeek V3's bias that only chooses |
| 127-131 | `ahead.py` | Multi-token prediction as in DeepSeek V3: a block that knows the next token and guesses the one after; two tokens from one pass |
| 132-136 | `looped.py` | One block run again and again, every pass readable, and a token that stops when it is sure |
| 137-143 | `positions.py` | No positions, a learned table, sinusoids, RoPE and ALiBi in one model, tested at twice the trained length |
| 144-150 | `scaling.py` | A mini Chinchilla: 6ND, tokens a budget pays for, the best size at the bottom of a parabola, a power law through them |
| 151-156 | `decision.py` | The Decision Transformer: returns to go as tokens, your masked loss, and a model that does what return it is asked for |
| 87-96 | `tune.py` | Supervised fine-tuning: prompt and answer, a loss on the answer only, one step for any loss, greedy answers and accuracy |
| 97-102 | `prefer.py` | Preferences: Bradley-Terry, DPO, pairs from the model's own mistakes, and DPO's failure with its fix (RPO) |
| 103-110 | `reinforce.py` | RLVR with GRPO: a reward a program checks, group advantages, PPO's clip, DeepSeekMath's KL, the loop |
| 111-116 | `whole.py` | **The whole way as one chain**: the refined web, pretraining on it, SFT with replay, GRPO, one scorecard |
| 157 | `perplexity.py` | The loss as a number of choices: e to its power |
| 158-160 | `schedule.py` | Cosine and warmup-stable-decay learning rates, and a train() that takes either |
| 161-165 | `quantize.py` | int8 per column, int4 in groups, a whole model rounded, and its bytes |
| 166-169 | `lora.py` | LoRA: two thin matrices per weight, the base frozen, merged back at the end |
| 170-176 | `rlhf.py` | RLHF as InstructGPT: a reward model by Bradley-Terry, a value head, GAE, PPO with a KL per token |
| 177-180 | `speculate.py` | Speculative decoding: a small model guesses, the big one checks all guesses in one call, the same text |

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

## Experts, a look ahead, a loop

Stages 117 to 136 add three ideas of recent models to the same small model. `llm.py` trains each
200 steps and prints one seed. Four seeds of 600 steps tell more (loss on new stories, lower is better):

| model | seed 0 | 1 | 2 | 3 | mean |
|---|---|---|---|---|---|
| dense, 2 blocks | 0.583 | 0.638 | 0.648 | 0.626 | 0.624 |
| 4 experts, top 1 | 0.609 | 0.670 | 0.721 | 0.626 | 0.656 |
| 4 experts, top 1, DeepSeek's bias | 0.635 | 0.643 | 0.662 | 0.669 | 0.652 |
| dense + MTP (weight 0.3) | 0.631 | 0.606 | 0.731 | 0.637 | 0.651 |
| 1 block | 0.607 | 0.648 | 0.644 | 0.660 | 0.640 |
| 1 block, looped twice | 0.647 | 0.670 | 0.634 | 0.712 | 0.666 |
| 1 block, looped 4 times | 0.657 | 0.623 | 0.652 | 0.678 | 0.652 |

What holds:

- **The balancing works.** Without it the busiest expert takes 32-57% of the tokens (25% is even);
  with the bias of stage 125 it takes 26-34%, with no extra loss.
- **Early exit is nearly free here.** The looped model, stopping when it is 50% sure, uses 1.3-1.4
  of its 2 passes for the same loss to 0.002.
- **The look-ahead learns its task:** it gets the token after next right about 70% of the time,
  as often as the main model gets the next one. It is told the true next token; when writing it
  would get its own guess.

What does not: none of the three beats the dense model on loss. The seeds spread by about 0.03,
the gaps are 0.02 to 0.04, so it is likely but not proven that they are worse **at this size**.
That is what to expect: MoE pays off when weights are cheap and compute is not, MTP's gain in
DeepSeek V3 is small and at a far larger scale, and looped models are meant for reasoning tasks,
not for stories a bigram half predicts. A loop also does not beat the plain block with its own
weights (0.666 and 0.652 against 0.640): one more pass is not one more block.

MoE here runs every expert on every token (stage 121), so it saves nothing in time. It counts
what a real dispatch would save.

## Positions, scaling, decisions

**Positions** (two seeds, 600 steps; loss on new stories at the 48 tokens trained on, and at 96):

| | at 48, seed 0 | seed 1 | at 96, seed 0 | seed 1 |
|---|---|---|---|---|
| none | 0.76 | 0.82 | 0.85 | 0.84 |
| learned | 0.62 | 0.74 | no row | no row |
| sinusoid | 0.75 | 0.78 | 1.62 | 1.71 |
| RoPE | **0.58** | **0.64** | 1.19 | 1.13 |
| ALiBi | 0.67 | 0.69 | **0.67** | **0.67** |

RoPE is best where it was trained and breaks beyond it; ALiBi loses a little at 48 and nothing
at 96; with no positions at all the model still works, the causal mask is a hint. This is the
pattern of the ALiBi paper. Long-context models today keep RoPE and stretch it (NTK scaling,
YaRN) rather than switch: a trade not tested here.

**Mini Chinchilla.** Budgets of 3e9, 1e10 and 3e10 FLOPs, six widths each, two seeds, on the raw
web of stage 49 (mean loss on held-out web text, weights counted in the blocks only):

| budget | 1,312 | 5,184 | 11,616 | 20,608 | 46,272 | 82,176 | best (parabola through the 3 lowest) |
|---|---|---|---|---|---|---|---|
| 3e9 | 1.22 | **0.89** | 1.38 | 1.97 | 2.75 | 3.68 | 3,553 weights, 40 tokens each |
| 1e10 | 1.00 | **0.56** | 0.59 | 0.67 | 1.00 | 1.55 | 6,865 weights, 35 tokens each |
| 3e10 | 0.88 | 0.47 | **0.44** | 0.47 | 0.55 | 0.72 | 10,174 weights, 48 tokens each |

The best size grows as C^0.46 (Chinchilla: about 0.5), with 35 to 48 tokens per weight
(Chinchilla: about 20). The exponent is close; the ratio is not, and there are reasons enough:
three budgets, a constant learning rate where Chinchilla matched a cosine to each run's length,
the small models see the same web up to 15 times, and the embedding table is left out. Treat
the exponent as a sketch and the ratio as not comparable.

**Decision Transformer.** Walkers who go right with probability 0.3 to 0.9 average -9.7 steps of
cost; 17% of their episodes are the best possible, -5. Trained 300 steps on 400 of them and asked
for -5, -7 and -9, the model gets exactly -5, -7 and -9: it learned what return follows from what
behaviour, and does as it is told. The corridor is easy: the paper's point, that it can beat the
data it learns from, is shown only where the best episodes are in the data.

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

## Perplexity, schedules, fewer bits, LoRA, RLHF, a draft

Stages 157 to 180. `llm.py` prints one seed of each; the tables below have more. Loss is on new
stories, lower is better; "sums" is the share of the 100 sums answered exactly.

```
  perplexity   loss 0.58 on new stories is perplexity 1.79: as unsure as a choice among that many tokens
  schedules    constant  lr 0.03, 300 steps: loss 0.76
               cosine    lr 0.03, 300 steps: loss 0.68
               wsd       lr 0.03, 300 steps: loss 0.71
  quantized    float32    123,520 bytes, loss 0.583
               int8        32,576 bytes, loss 0.583
               int4/col    17,216 bytes, loss 0.594
               int4/8      23,680 bytes, loss 0.600
  LoRA         rank 4, 4,352 weights trained: sums 11%, loss on stories 2.41
               full SFT, 30,880 weights trained: sums 44%, loss on stories 14.61
  RLHF         the reward model prefers the right answer in 77% of pairs it did not see
               PPO, 400 groups: reward model's score -4.44 -> -0.86, sums right 44% -> 20%
  speculative  a draft of 7,728 weights guesses 3: 240 tokens in 104 calls of the big model, not 240; the same text 10 times of 10
```

**Perplexity.** The trained model's loss 0.58 is perplexity 1.79. It is the same number said
another way, and like the loss it depends on the tokenizer: it compares models with the same
vocabulary only.

**Learning-rate schedules** (four seeds, mean loss; the seeds spread by about 0.05):

| steps, peak lr | constant after warmup (train) | cosine to 10% | WSD, last 20% down |
|---|---|---|---|
| 200, 0.01 | **0.703** | 0.725 | **0.700** |
| 300, 0.01 | 0.663 | 0.669 | **0.655** |
| 600, 0.003 | 0.633 | 0.648 | **0.620** |
| 600, 0.01 | **0.624** | 0.636 | **0.624** |
| 300, 0.03 | 0.746 | **0.700** | 0.707 |
| 600, 0.03 | 0.707 | **0.627** | 0.647 |

What holds: a schedule matters when the peak rate is too high. At 0.03 the constant rate stays
noisy to the end and both decays fix most of it; the cosine's best (0.627) is as good as the
constant rate at its best lr. What does not: at a good lr (0.01) no schedule beats the constant
one here, and WSD against the cosine is within the noise. One caveat in the other direction:
1,500 steps over-fit the small story text (0.745 constant, 0.910 cosine, 0.770 WSD), so longer
runs are not a fair test at this size. WSD's real selling point, cooling one long run at many
lengths, is not measured.

**Quantization** (three trained models; loss before and after rounding every matrix):

| | bytes | seed 0 | seed 1 | seed 2 |
|---|---|---|---|---|
| float32 | 123,520 | 0.583 | 0.638 | 0.648 |
| int8, one scale per column | 32,576 | 0.583 | 0.639 | 0.647 |
| int4, one scale per column | 17,216 | 0.594 | 0.658 | 0.670 |
| int4, groups of 16 rows | 19,840 | 0.601 | 0.640 | 0.651 |
| int4, groups of 8 rows | 23,680 | 0.600 | 0.649 | 0.647 |
| int4, one scale per matrix | 16,030 | 0.626 | 0.671 | 0.679 |
| int3, one scale per column | | 0.666 | 0.736 | 0.770 |
| int3, one scale per matrix | | 0.843 | 0.957 | 0.977 |
| int3, groups of 8 rows | | 0.599 | 0.706 | 0.676 |

int8 costs nothing. At 4 bits groups help on two of three models and not on seed 0: these
weights are small Gaussians with no outliers, which is what groups are for. Where steps are few
the scale matters clearly: at 3 bits one scale per matrix loses 0.26-0.33, per column 0.08-0.12,
per group of 8 0.02-0.07. Bytes count scales as 2 bytes each and keep the norms in float32; the
model still computes in float here, so nothing is faster.

**LoRA against full SFT** on the 100 sums (Adam, 400 or 1,000 steps from the story model; LoRA
lr 0.003 and scale 4, full SFT lr 0.01; story loss was 0.58, 0.64, 0.65 before):

| trained weights | steps | seed 0: sums, story loss | seed 1 | seed 2 |
|---|---|---|---|---|
| full SFT, 30,880 | 400 | 44%, 14.6 | 96%, 15.4 | 88%, 16.0 |
| full SFT, 30,880 | 1000 | 91%, 18.9 | 97%, 23.4 | 86%, 17.9 |
| LoRA r 1, all 7 matrices, 1,088 | 1000 | 14%, 2.2 | 12%, 2.6 | 12%, 4.1 |
| LoRA r 4, all 7 matrices, 4,352 | 400 | 11%, 2.4 | 26%, 3.4 | 14%, 4.0 |
| LoRA r 4, all 7 matrices, 4,352 | 1000 | 53%, 4.8 | 47%, 5.3 | 18%, 7.9 |
| LoRA r 16, all 7 matrices, 17,408 | 1000 | 55%, 11.1 | 26%, 9.3 | 27%, 9.5 |
| LoRA r 4, query and value only, 1,024 | 1000 | 6%, 3.6 | 7%, 6.0 | 9%, 4.2 |

At the same number of steps LoRA learns less and forgets less, in every run: the finding of
Biderman et al. (2024). Query
and value alone, the original paper's choice, learn almost nothing here; all seven matrices do
better. The merged model is exact (stage 169 checks it). Full SFT also trains the embedding
table, which holds the digits; LoRA here never touches it. At lr 0.01 LoRA was worse (seed 0: 7%, story loss 9.6); scale 8 in place of 4 changed little.

**RLHF with a reward model** (three seeds; SFT 400 steps, then 800 groups of 8; the reward model
is the SFT model with a head, trained on the right answer against the SFT model's own wrong
samples):

| | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| after SFT | 44% | 96% | 88% |
| GRPO, the checker as reward | 49% | 100% | 100% |
| PPO with critic, the checker as reward | 52% | 100% | 100% |
| reward model right on unseen pairs, 300 steps | 69% | 89% | 83% |
| PPO against it | **11%** | **18%** | **22%** |
| reward model right on unseen pairs, 2,000 steps | 91% | 87% | 88% |
| PPO against it | **35%** | **21%** | **13%** |

What holds: PPO works, its critic in place of GRPO's group mean changes little, when the
reward is the checker. Against a learned reward it always gets worse, while the reward model's
score goes up: in seed 2, from the first 200 groups to the last, the mean score of the samples went from
-4.2 to 8.2 and the share that is really right from 64% to 13%. The policy finds answers that the reward model likes and the
checker does not ("5+3=" -> "5." scored 9.4, "8." -3.4). This is reward over-optimisation
(Gao et al., 2022), and it is why InstructGPT keeps a KL term and stops early. A larger KL or a
smaller lr only slows it (seed 0, the 83% reward model: KL 0.1 gives 23%, 0.5 gives 21%, lr
0.00003 gives 28%). A reward model also trained on all 1,800 wrong sums (92% right on unseen
pairs) did better: 37% with KL 0.1, 43% with 0.3, still not above the 44% it started from.

Caveats: the reward model sees 100 facts and a few hundred pairs; a real one sees far more
comparisons, though it is also wrong often. No reward normalisation and no advantage
whitening, which real PPO code adds; with them (tried: whitening) it still fell. The value head
shares the policy's weights. On sums an exact checker exists, so none of this is the way to
teach sums: it shows the mechanism, and what goes wrong with it.

**Speculative decoding** (10 prompts, 24 tokens each, greedy; the big model is the trained
30,880-weight model):

| draft | its loss | k = 1 | k = 2 | k = 4 | k = 8 |
|---|---|---|---|---|---|
| width 16, 1 block, 600 steps | 0.71 | 1.76 | 2.38 | 3.00 | 3.75 |
| width 8, 1 block, 600 steps | 0.84 | 1.75 | 2.16 | 2.79 | 3.12 |
| width 16, 1 block, 100 steps | 0.88 | 1.73 | 2.31 | 2.86 | 3.12 |

(tokens per call of the big model; plain decoding is 1.00.) The text was the big model's own in
all 120 runs, which is the point: a draft cannot change it, only the number of calls. How much
the calls cost is another matter. Here the model has no cache and every call rereads the text,
so counted in multiply-adds the saving is smaller (0.6x to 1.2x of plain decoding, the draft
included) and with k = 8 it can cost more. On a GPU a call of the big model costs about as much
for 1 token as for 5, which is why it pays there. Sampling needs the paper's accept-with-
probability rule, which is not built.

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

The critic plants 569 bugs, and each must be caught by its own stage. It also writes correct
variants, and each must be accepted.
