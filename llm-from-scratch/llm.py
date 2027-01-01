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

    import numpy as np
    import experts
    from engine import Config as Shape, init_params
    from train import cross_entropy
    from model import forward
    loss_of = lambda p, x, y: cross_entropy(forward(p, cfg, x), y)
    dense = init_params(cfg)
    experts.train_on(dense, cfg, ids, 200, loss_of)
    show("experts", f"dense                         loss {evaluate(dense, cfg, val, cfg.context):.2f}")
    vx, vy = training.batch(val, range(0, len(val) - cfg.context, cfg.context), cfg.context)
    for name, rate in (("4 experts, top 1", 0.0), ("  + DeepSeek's bias", 0.01)):
        params, biases = experts.weights(cfg, 4), [np.zeros(4) for _ in range(cfg.layers)]
        def moe_loss(p, x, y, rate=rate, biases=biases):
            seen = []
            loss = cross_entropy(experts.moe_forward(p, cfg, x, 1, biases, seen), y)
            for i, (_, chosen) in enumerate(seen):
                biases[i] = experts.nudge(biases[i], experts.load(chosen), rate)
            return loss
        experts.train_on(params, cfg, ids, 200, moe_loss)
        seen = []
        loss = float(cross_entropy(experts.moe_forward(params, cfg, vx, 1, biases, seen), vy).data)
        busiest = max(experts.load(chosen).max() for _, chosen in seen)
        show("", f"{name:<20}          loss {loss:.2f}, busiest expert {busiest:.0%} of tokens")

    import ahead
    params = ahead.weights(cfg)
    experts.train_on(params, cfg, ids, 200, lambda p, x, y: ahead.mtp_loss(p, cfg, x, y, 0.3))
    h = ahead.hidden(params, cfg, vx)
    second = ahead.scores(params, ahead.look_ahead(params, cfg, h[:, :-1], vy[:, :-1])).data.argmax(-1)
    main = float(cross_entropy(ahead.scores(params, h), vy).data)
    show("ahead", f"+ MTP, weight 0.3             loss {main:.2f}, token after next right {(second == vy[:, 1:]).mean():.0%}")

    import looped
    one = Shape(vocab=cfg.vocab, layers=1)
    params = init_params(one)
    experts.train_on(params, one, ids, 200, lambda p, x, y: cross_entropy(forward(p, one, x), y))
    show("looped", f"1 block, once                 loss {evaluate(params, one, val, one.context):.2f}")
    params = init_params(one)
    experts.train_on(params, one, ids, 200, lambda p, x, y: looped.looped_loss(p, one, x, y, 2))
    states = np.stack([ahead.scores(params, s).data for s in looped.passes(params, one, vx, 2)])
    loss, used = looped.early_loss(states, vy, 2.0)
    early, fewer = looped.early_loss(states, vy, 0.5)
    show("", f"1 block, twice                loss {loss:.2f}; stopping when 50% sure: {early:.2f} with {fewer:.2f} passes")

    import positions
    for kind in ("none", "learned", "sinusoid", "rope", "alibi"):
        params = positions.weights(cfg)
        experts.train_on(params, cfg, ids, 200, lambda p, x, y, kind=kind: cross_entropy(positions.forward_as(p, cfg, x, kind), y))
        near = positions.loss_at(params, cfg, val, kind, cfg.context)
        far = "no row for it" if kind == "learned" else f"{positions.loss_at(params, cfg, val, kind, 2 * cfg.context):.2f}"
        show("positions" if kind == "none" else "", f"{kind:<9} loss at 48 tokens {near:.2f}, at 96 {far}")

    import scaling
    import web as the_web
    raw = encode("\n".join(page.text for page in the_web.pages()), merges)
    cut = int(len(raw) * 0.95)
    tried = [scaling.trial(width, 1e10, raw[:cut], raw[cut:cut + 3000]) for width in (16, 24, 32, 48)]
    show("scaling", "budget 1e10: " + ", ".join(f"{n:,} weights {loss:.2f}" for n, loss in tried))
    best = scaling.bottom([n for n, _ in tried[:3]], [loss for _, loss in tried[:3]])
    show("", f"best size about {best:,.0f} weights, {scaling.tokens_for(1e10, best) / best:.0f} tokens per weight")

    import decision
    walks = Random(0)
    episodes = [decision.walk(walks, (0.3, 0.5, 0.7, 0.9)[i % 4]) for i in range(400)]
    params = init_params(Shape(vocab=decision.VOCAB))
    decision.train_dt(params, Shape(vocab=decision.VOCAB), [decision.example(*e) for e in episodes], 300)
    got = {target: decision.rollout(params, Shape(vocab=decision.VOCAB), target) for target in (-5, -7, -9)}
    show("decision", f"the walkers average {sum(sum(r) for *_, r in episodes) / len(episodes):.1f}; "
                     f"asked for -5, -7, -9 it gets {got[-5]}, {got[-7]}, {got[-9]}")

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

    from perplexity import perplexity
    show("perplexity", f"loss {evaluate(trained, cfg, val, cfg.context):.2f} on new stories is perplexity "
                       f"{perplexity(trained, cfg, val, cfg.context):.2f}: as unsure as a choice among that many tokens")

    from schedule import cosine, train_scheduled, wsd
    for name, schedule in (("constant", lambda s, lr, n: training.warmup(s, lr, 20)), ("cosine", cosine), ("wsd", wsd)):
        params = init_params(cfg)
        train_scheduled(params, cfg, ids, 300, schedule, lr=0.03)
        show("schedules" if name == "constant" else "", f"{name:<9} lr 0.03, 300 steps: loss {evaluate(params, cfg, val, cfg.context):.2f}")

    from quantize import footprint, quantize4, quantize8, quantize_model
    full = 4 * sum(t.data.size for _, t in leaves(trained))
    show("quantized", f"float32  {full:>9,} bytes, loss {evaluate(trained, cfg, val, cfg.context):.3f}")
    for name, quant, bits, group in (("int8", quantize8, 8, None), ("int4/col", lambda w: quantize4(w, len(w)), 4, None),
                                     ("int4/8", lambda w: quantize4(w, 8), 4, 8)):
        loss = evaluate(quantize_model(trained, quant), cfg, val, cfg.context)
        show("", f"{name:<8} {footprint(trained, bits, group):>9,.0f} bytes, loss {loss:.3f}")

    from lora import adapters, lora_sft, merged
    lo = adapters(trained, ("query", "key", "value", "out", "up", "gate", "down"), 4)
    lora_sft(trained, lo, cfg, sums, 400, 4.0, lr=0.003)
    small = merged(trained, lo, 4.0)
    show("LoRA", f"rank 4, {sum(t.data.size for _, t in leaves(lo)):,} weights trained: sums {accuracy(small, cfg, sums, stop):.0%}, "
                 f"loss on stories {evaluate(small, cfg, val, cfg.context):.2f}")
    show("", f"full SFT, {sum(t.data.size for _, t in leaves(tuned)):,} weights trained: sums {accuracy(tuned, cfg, sums, stop):.0%}, "
             f"loss on stories {evaluate(tuned, cfg, val, cfg.context):.2f}")

    from reinforce import sample_answer
    from rlhf import ppo, reward_of, train_reward, with_head
    rng = Random(0)
    said = [(p, a, sample_answer(tuned, cfg, p, stop, rng)) for p, a in sums for _ in range(4)]
    triples = [t for t in said if t[2] != t[1]]
    rm = with_head(tuned)
    train_reward(rm, cfg, triples[::2], 500, lr=0.003)
    held = triples[1::2]
    right = (reward_of(rm, cfg, [(p, a) for p, a, _ in held]).data > reward_of(rm, cfg, [(p, s) for p, _, s in held]).data).mean()
    show("RLHF", f"the reward model prefers the right answer in {right:.0%} of pairs it did not see")
    policy = with_head(tuned, 1)
    scores = ppo(policy, tuned, rm, cfg, [p for p, _ in sums], 400, stop)
    show("", f"PPO, 400 groups: reward model's score {sum(scores[:50]) / 50:.2f} -> {sum(scores[-50:]) / 50:.2f}, "
             f"sums right {accuracy(tuned, cfg, sums, stop):.0%} -> {accuracy(policy, cfg, sums, stop):.0%}")

    from speculate import speculative
    from sampling import greedy
    shape = Shape(vocab=cfg.vocab, width=16, heads=2, layers=1)
    drafter = init_params(shape)
    train(drafter, shape, ids, 300)
    calls = same = 0
    for i in range(10):
        begin = val[i * 37:i * 37 + 12]
        out, used = speculative(trained, cfg, drafter, shape, begin, 24, 3)
        calls, same = calls + used, same + (out == generate(lambda x: next_logits(trained, cfg, x), begin, 24, greedy))
    show("speculative", f"a draft of {sum(t.data.size for _, t in leaves(drafter)):,} weights guesses 3: 240 tokens in {calls} calls "
                        f"of the big model, not 240; the same text {same} times of 10")


if __name__ == "__main__":
    # The space after a word belongs to its token, so a prompt must end with one.
    prompt = (" ".join(sys.argv[1:]) or "mia has the red kite. leo is in the park. mia still has the").strip() + " "
    print(f"\n  prompt       {prompt!r}")
    try:
        run(prompt)
    except NotImplementedError as stub:
        print(f"\n  next: write {stub}   (python3 check.py shows its stage)\n")
