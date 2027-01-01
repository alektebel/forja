"""Provided, not an exercise: your language model, as far as you have built it.

    python3 llm.py                     # runs everything you have written so far
    python3 llm.py "leo has the"      # with your own prompt (use words from corpus.py)

Every group of stages adds a line. It stops at the first function you have not written.
"""

import sys
from random import Random

import corpus

MERGES = 64
VOCAB = 256 + MERGES


def show(label, value):
    print(f"  {label:<12} {value}", flush=True)


def run(prompt):
    from tokenizer import decode, encode, text_to_ids, train_bpe
    show("bytes", text_to_ids(prompt))
    merges = train_bpe(corpus.TRAIN_TEXT, MERGES)
    show("vocabulary", f"{256 + len(merges)} tokens after {len(merges)} merges")
    show("tokens", encode(prompt, merges))
    show("pieces", [decode([i], merges) for i in encode(prompt, merges)])

    from sampling import sample
    show("ten rolls", [sample([2.0, 1.0, 0.0], Random(i)) for i in range(10)])

    from bigram import bigram_logits, count_next, generate
    ids = encode(corpus.TRAIN_TEXT, merges)
    table = count_next(ids, VOCAB)
    start = encode(prompt, merges)
    rng = Random(1)
    pick = lambda logits: sample(logits, rng, temperature=0.8, k=20)
    show("bigram says", repr(decode(generate(lambda x: bigram_logits(table, x), start, 24,
                                             lambda s: sample(s, rng, k=3)), merges)))

    from attention import attention
    square = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
    show("attention", [[round(x, 2) for x in row] for row in attention(square, square, square)])
    from rope import rotate
    show("rotation", [round(x, 2) for x in rotate([1.0, 0.0], 1)])

    import numpy as np
    from engine import WORK, Config, init_params, leaves
    from model import forward
    cfg = Config(vocab=VOCAB)
    params = init_params(cfg)
    forward(params, cfg, np.array([start[-cfg.context:]]))
    show("model", f"{sum(t.data.size for _, t in leaves(params)):,} weights, all random")

    from train import evaluate, train
    val = encode(corpus.VAL_TEXT, merges)
    before = evaluate(params, cfg, val, cfg.context)
    train(params, cfg, ids, 600)
    show("training", f"loss on new text {before:.2f} -> {evaluate(params, cfg, val, cfg.context):.2f}")
    trained = params

    from generate import generate_cached, next_logits
    room = max(1, min(24, cfg.context - len(start)))
    start = start[-(cfg.context - room):]
    WORK[0] = 0
    out = generate(lambda x: next_logits(params, cfg, x), start, room, pick)
    slow = WORK[0]
    show("GPT says", repr(decode(out, merges)))
    WORK[0], rng = 0, Random(1)
    generate_cached(params, cfg, start, room, lambda s: sample(s, rng, temperature=0.8, k=20))
    show("with cache", f"{slow / WORK[0]:.0f}x less work")

    import web
    from clean import tidy
    found = web.pages()
    show("the web", f"{len(found)} pages, {sum(1 for page in found if tidy(page.text))} of them tidy")
    from judge import study
    from refine import refine, try_out
    text = refine(found, study(web.GRADED), 0.45, corpus.VAL_TEXT.splitlines())
    show("refined", f"{len(text):,} of {sum(len(page.text) for page in found):,} characters are left")
    raw = encode("\n".join(page.text for page in found[::4]), merges)
    show("from the web", f"loss on new text after 200 steps: a quarter of the web as it is "
                         f"{try_out(raw, val, cfg):.2f}, refined {try_out(encode(text, merges), val, cfg):.2f}")

    import train as training
    from heads import forward_with, grouped_attention, latent_attention, weights, window_attention
    from model import self_attention
    kinds = (("mha", self_attention, "64"), ("gqa", grouped_attention, "32"), ("mqa", grouped_attention, "16"),
             ("mla", latent_attention, "12"), ("window", lambda y, w, h: window_attention(y, w, h, 8), "64, 8 tokens"))
    real = training.forward
    for kind, attention, cache in kinds:
        params = weights(cfg, "mha" if kind == "window" else kind)
        training.forward = lambda p, c, ids: forward_with(p, c, ids, attention)
        try:
            train(params, cfg, ids, 200)
            loss = evaluate(params, cfg, val, cfg.context)
        finally:
            training.forward = real
        show("heads" if kind == "mha" else "", f"{kind:<7} keeps {cache:<13} numbers per token and layer, loss {loss:.2f}")

    import copy
    import tasks
    from prefer import dpo, wrong_pairs
    from reinforce import grpo, reward
    from tune import accuracy, sft
    stop = encode(tasks.STOP, merges)[0]
    sums = [(encode(p, merges), encode(a, merges)) for p, a in tasks.sums()]
    show("sums", f"the story model answers {accuracy(trained, cfg, sums, stop):.0%} of the 100 sums of two digits")
    tuned = copy.deepcopy(trained)
    sft(tuned, cfg, sums, 400)
    show("fine-tuned", f"after 400 steps on the answers: {accuracy(tuned, cfg, sums, stop):.0%}")
    more = copy.deepcopy(tuned)
    sft(more, cfg, sums, 100, seed=1)
    triples = wrong_pairs(tuned, cfg, sums, stop)
    tries = {"100 more of the same": more}
    for name, alpha in (("DPO on its mistakes", 0.0), ("DPO + the right answer", 1.0)):
        tries[name] = copy.deepcopy(tuned)
        dpo(tries[name], tuned, cfg, triples, 100, alpha=alpha)
    tries["GRPO, 800 groups"] = copy.deepcopy(tuned)
    score = lambda p, a: reward(decode(p, merges), decode(a, merges))
    means = grpo(tries["GRPO, 800 groups"], tuned, cfg, [p for p, _ in sums], score, 800, stop)
    for name, model in tries.items():
        show("then" if name.startswith("100") else "", f"{name:<24} {accuracy(model, cfg, sums, stop):.0%}")
    show("no signal", f"{sum(m in (0.0, 1.0) for m in means) / len(means):.0%} of GRPO's groups were all right or all wrong")

    from whole import end_to_end
    before, after = end_to_end(cfg, merges, corpus.VAL_TEXT, sums, stop)
    show("end to end", f"the web, refined -> pretrained: loss on stories {before['loss']:.2f}, sums {before['sums']:.0%}")
    show("", f"tuned with replay, then GRPO:  loss on stories {after['loss']:.2f}, sums {after['sums']:.0%}")


if __name__ == "__main__":
    # The space after a word belongs to its token, so a prompt must end with one.
    prompt = (" ".join(sys.argv[1:]) or "mia has the red kite. leo is in the park. mia still has the").strip() + " "
    print(f"\n  prompt       {prompt!r}")
    try:
        run(prompt)
    except NotImplementedError as stub:
        print(f"\n  next: write {stub}   (python3 check.py shows its stage)\n")
