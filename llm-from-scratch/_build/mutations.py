"""Planted bugs: (description, file, old text, new text, stage that must catch it)."""

T, S, B, A, R, M, N, G = ("tokenizer.py", "sampling.py", "bigram.py", "attention.py",
                          "rope.py", "model.py", "train.py", "generate.py")
MUTATIONS = [
    ("characters, not bytes", T, 'list(text.encode("utf-8"))', "[ord(c) for c in text]", 1),
    ("pairs do not overlap", T, "zip(ids, ids[1:]):\n        counts", "zip(ids[::2], ids[1::2]):\n        counts", 2),
    ("counts stop at 1", T, "counts.get(pair, 0) + 1", "1", 2),
    ("tie goes to the largest pair", T, "(-counts[pair], pair)", "(-counts[pair], [-x for x in pair])", 3),
    ("tie goes to dict order", T, "(-counts[pair], pair)", "-counts[pair]", 3),
    ("rarest pair wins", T, "(-counts[pair], pair)", "(counts[pair], pair)", 3),
    ("no pairs crashes", T, "    if not counts:\n        return None\n", "", 3),
    ("merges overlap", T, "            i += 2\n", "            i += 1\n", 4),
    ("only the first merge", T, "if tuple(ids[i:i + 2]) == pair:", "if tuple(ids[i:i + 2]) == pair and new_id not in out:", 4),
    ("counts the original text each round", T, "best_pair(count_pairs(ids))", "best_pair({p: c for p, c in count_pairs(text_to_ids(text)).items() if p not in merges})", 5),
    ("ids start at 257", T, "range(256, 256 + num_merges)", "range(257, 257 + num_merges)", 5),
    ("does not stop early", T, "        if pair is None:\n            break\n", "", 5),
    ("leftmost pair first", T, "min(known, key=merges.get)", "known[0]", 6),
    ("newest merge first", T, "min(known, key=merges.get)", "max(known, key=merges.get)", 6),
    ("one merge only", T, "        ids = merge(ids, pair, merges[pair])", "        return merge(ids, pair, merges[pair])", 6),
    ("halves swapped", T, "expand(left, merges) + expand(right, merges)", "expand(right, merges) + expand(left, merges)", 7),
    ("opens one level only", T, "return expand(left, merges) + expand(right, merges)", "return bytes(x % 256 for x in (left, right))", 7),
    ("decodes token by token", T, 'b"".join(expand(i, merges) for i in ids).decode("utf-8", errors="replace")', '"".join(expand(i, merges).decode("utf-8", errors="replace") for i in ids)', 8),
    ("strict decoding", T, ', errors="replace"', "", 8),
    ("drops broken bytes", T, 'errors="replace"', 'errors="ignore"', 8),

    ("exp overflows", S, "math.exp(x - top)", "math.exp(x)", 9),
    ("not normalised", S, "[p / total for p in powers]", "powers", 9),
    ("last of a tie", S, "logits.index(max(logits))", "max(range(len(logits)), key=lambda i: (logits[i], i))", 10),
    ("smallest score", S, "logits.index(max(logits))", "logits.index(min(logits))", 10),
    ("multiplies", S, "[x / temperature for x in logits]", "[x * temperature for x in logits]", 11),
    ("negative temperature allowed", S, "if temperature <= 0:", "if temperature == 0:", 11),
    ("ties keep too many", S, "    keep = set(order[:k])\n", "    keep = {i for i in order if logits[i] >= logits[order[min(k, len(order)) - 1]]}\n", 12),
    ("last of a tie stays", S, "key=lambda i: (-logits[i], i))\n    keep = set(", "key=lambda i: (-logits[i], -i))\n    keep = set(", 12),
    ("dropped is 0", S, "    keep = set(order[:k])\n    return [x if i in keep else DROPPED", "    keep = set(order[:k])\n    return [x if i in keep else 0.0", 12),
    ("needs more than p", S, "if total >= p:", "if total > p:", 13),
    ("crossing token dropped", S, "        keep.add(i)\n        total += probs[i]\n        if total >= p:\n            break\n", "        total += probs[i]\n        if keep and total > p:\n            break\n        keep.add(i)\n", 13),
    ("not sorted", S, "key=lambda i: (-logits[i], i))\n    keep, total", "key=lambda i: i)\n    keep, total", 13),
    ("edge belongs to the left", S, "if r < edge:", "if r <= edge:", 14),
    ("fallback to last index", S, "return last ", "return len(probs) - 1 ", 14),
    ("fallback to first", S, "return last ", "return 0 ", 14),
    ("ignores the dice", S, "rng.random())", "0.0)", 15),
    ("ignores k", S, "if k is not None:", "if False:", 15),
    ("ignores p", S, "if p is not None:", "if False:", 15),
    ("ignores temperature", S, "logits = apply_temperature(logits, temperature)", "pass", 15),
    ("top-p before temperature", S, "    logits = apply_temperature(logits, temperature)\n    if k is not None:\n        logits = top_k(logits, k)\n    if p is not None:\n        logits = top_p(logits, p)\n", "    if k is not None:\n        logits = top_k(logits, k)\n    if p is not None:\n        logits = top_p(logits, p)\n    logits = apply_temperature(logits, temperature)\n", 15),
    ("temperature 0 not handled", S, "    if temperature == 0:\n        return greedy(logits)\n", "", 15),

    ("rows and columns swapped", B, "table[a][b] += 1", "table[b][a] += 1", 16),
    ("all rows are one list", B, "[[0] * vocab for _ in range(vocab)]", "[[0] * vocab] * vocab", 16),
    ("raw counts", B, "[math.log(count + 1) for", "[count for", 17),
    ("first id, not last", B, "table[ids[-1]]", "table[ids[0]]", 17),
    ("grows the prompt", B, "    ids = list(ids)\n", "", 18),
    ("only shows the last id", B, "pick(next_logits(ids))", "pick(next_logits(ids[-1:]))", 18),
    ("one token short", B, "for _ in range(n):", "for _ in range(n - 1):", 18),

    ("no scaling", A, " / root for key", " for key", 19),
    ("divides by d", A, "math.sqrt(len(query))", "len(query)", 19),
    ("cannot see itself", A, "j <= i", "j < i", 20),
    ("masks the past", A, "j <= i", "j >= i", 20),
    ("masks with 0", A, 'float("-inf")', "0.0", 20),
    ("ignores the weights", A, "sum(w * v for", "sum(v / len(weights) for", 21),
    ("no mask", A, "mask_future([scores(q, K) for q in Q])", "[scores(q, K) for q in Q]", 22),
    ("no softmax", A, "mix(softmax(row), V)", "mix([x if x > -1e9 else 0.0 for x in row], V)", 22),
    ("returns weights of keys", A, "mix(softmax(row), V)", "mix(softmax(row), K)", 22),

    ("same speed for every pair", R, "[pos * base ** (-2 * i / size)", "[pos * 1.0", 23),
    ("counts numbers, not pairs", R, "[pos * base ** (-2 * i / size)", "[pos * base ** (-i / size)", 23),
    ("speeds up", R, "[pos * base ** (-2 * i / size)", "[pos * base ** (2 * i / size)", 23),
    ("does not turn", R, "out += [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]", "out += [x, y]", 24),
    ("turns clockwise", R, "out += [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]", "out += [x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)]", 24),
    ("one angle for all pairs", R, "enumerate(angles(pos, len(vec)))", "enumerate([pos * 1.0] * (len(vec) // 2))", 24),

    ("no gradient", M, "    return table[ids]", "    from engine import Tensor\n    return Tensor(table.data[ids])", 25),
    ("one norm for the sentence", M, "(x * x).mean(-1, keepdims=True)", "(x * x).mean()", 26),
    ("sum, not mean", M, "(x * x).mean(-1, keepdims=True)", "(x * x).sum(-1, keepdims=True)", 26),
    ("eps outside the root", M, "((x * x).mean(-1, keepdims=True) + eps) ** 0.5", "((x * x).mean(-1, keepdims=True) ** 0.5 + eps)", 26),
    ("no eps", M, "(x * x).mean(-1, keepdims=True) + eps", "(x * x).mean(-1, keepdims=True)", 26),
    ("no gain", M, " + eps) ** 0.5 * gain", " + eps) ** 0.5", 26),
    ("reshape straight", M, "x.reshape(B, T, heads, C // heads).transpose(0, 2, 1, 3)", "x.reshape(B, heads, T, C // heads)", 27),
    ("no transpose", M, "x.transpose(0, 2, 1, 3).reshape(B, T, H * S)", "x.reshape(B, T, H * S)", 28),
    ("no scaling", M, " / math.sqrt(q.shape[-1])", "", 29),
    ("scales by the wrong axis", M, "math.sqrt(q.shape[-1])", "math.sqrt(q.shape[-2])", 29),
    ("no mask", M, 'softmax(fill(scores, mask, float("-inf")))', "softmax(scores)", 29),
    ("mask with 0", M, 'fill(scores, mask, float("-inf"))', "fill(scores, mask, 0.0)", 29),
    ("no positions", M, "attend(rope(q), rope(k), v)", "attend(q, k, v)", 30),
    ("rotates values", M, "attend(rope(q), rope(k), v)", "attend(rope(q), rope(k), rope(v))", 30),
    ("no output matrix", M, '(attend(rope(q), rope(k), v)) @ w["out"]', "(attend(rope(q), rope(k), v))", 30),
    ("one head", M, "(split_heads(x @ w[name], heads) for", "(split_heads(x @ w[name], 1) for", 30),
    ("silu on both", M, '(x @ w["up"]) * silu', 'silu(x @ w["up"]) * silu', 31),
    ("silu on the wrong half", M, '(x @ w["up"]) * silu(x @ w["gate"])', 'silu(x @ w["up"]) * (x @ w["gate"])', 31),
    ("no gate", M, '(x @ w["up"]) * silu(x @ w["gate"])', 'silu(x @ w["up"])', 31),
    ("attention replaces x", M, 'x = x + attention(', "x = attention(", 32),
    ("feedforward replaces x", M, "return x + feedforward(", "return feedforward(", 32),
    ("attention reads x unnormalised", M, 'attention(rmsnorm(x, w["norm1"]))', "attention(x)", 32),
    ("norm1 used twice", M, 'w["norm2"]', 'w["norm1"]', 32),
    ("first block only", M, 'in params["blocks"]:', 'in params["blocks"][:1]:', 33),
    ("no final norm", M, 'rmsnorm(x, params["norm"]) @', "x @", 33),
    ("one head", M, "self_attention(y, w, cfg.heads)", "self_attention(y, w, 1)", 33),

    ("y is x", N, "ids[s + 1:s + length + 1]", "ids[s:s + length]", 34),
    ("y is two ahead", N, "ids[s + 1:s + length + 1]", "ids[s + 2:s + length + 2]", 34),
    ("sum, not mean", N, "targets].mean()", "targets].sum()", 35),
    ("wrong sign", N, "return -logp", "return logp", 35),
    ("log of softmax", N, "    logp = log_softmax(logits)", "    from engine import softmax, Tensor\n    logp = Tensor(np.log(softmax(logits).data))", 35),
    ("starts at 0", N, "step / steps)", "(step - 1) / steps)", 36),
    ("never stops climbing", N, "min(1.0, step / steps)", "(step / steps)", 36),
    ("each array on its own", N, "return [g * (limit / length) for g in grads]", "return [g * (limit / math.sqrt(float((g * g).sum()))) for g in grads]", 37),
    ("stretches small gradients", N, "    if length <= limit:\n        return grads\n", "", 37),
    ("clips each number", N, "[g * (limit / length) for g in grads]", "[np.clip(g, -limit, limit) for g in grads]", 37),
    ("no bias correction", N, "(m / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + eps)", "m / (np.sqrt(v) + eps)", 38),
    ("t is always 1", N, "(m / (1 - b1 ** t))", "(m / (1 - b1))", 38),
    ("no square root", N, "np.sqrt(v / (1 - b2 ** t))", "v / (1 - b2 ** t)", 38),
    ("returns corrected averages", N, "return direction, m, v", "return direction, m / (1 - b1 ** t), v / (1 - b2 ** t)", 38),
    ("decays norm gains", N, "    if weight.ndim < 2:\n        return weight\n", "", 39),
    ("ignores lr", N, "(1 - lr * rate)", "(1 - rate)", 39),
    ("gradients pile up", N, "        t.grad = None\n", "        pass\n", 40),
    ("climbs instead of descending", N, "- lr * direction", "+ lr * direction", 41),
    ("no clipping", N, "clip(grads, 1.0)", "grads", 41),
    ("no decay", N, "decay(t.data, lr, 0.01)", "t.data", 41),
    ("forgets the averages", N, "direction, state[\"m\"][name], state[\"v\"][name] = adam(", "direction, _, _ = adam(", 41),
    ("first window only", N, "range(0, len(ids) - length, length)", "range(0, 1)", 42),
    ("windows overlap", N, "range(0, len(ids) - length, length)", "range(0, len(ids) - length)", 42),
    ("last window lost", N, "range(0, len(ids) - length, length)", "range(0, len(ids) - length - 1, length)", 42),
    ("same windows each step", N, "        starts = [rng.", "        rng = Random(seed)\n        starts = [rng.", 43),
    ("no warm-up", N, "warmup(step, lr, 20)", "lr", 43),
    ("fresh averages each step", N, "losses.append(train_step(params, cfg, state,", "losses.append(train_step(params, cfg, new_state(params),", 43),

    ("oldest tokens kept", G, "ids[-cfg.context:]", "ids[:cfg.context]", 44),
    ("no crop", G, "ids[-cfg.context:]", "ids", 44),
    ("first position", G, "window).data[0, -1]", "window).data[0, 0]", 44),
    ("new before old", G, "concat(self.k, k)", "concat(k, self.k)", 45),
    ("overwrites", G, "k if self.k is None else concat(self.k, k)", "k", 45),
    ("returns only the new", G, "return self.k, self.v", "return k, v", 45),
    ("position always 0", G, "start = len(cache)", "start = 0", 46),
    ("query position 0", G, "attend(rope(q, start), k, v)", "attend(rope(q), k, v)", 46),
    ("length read after append", G, "    k, v = cache.append(rope(k, start), v)\n", "    k, v = cache.append(rope(k, start), v)\n    start = len(cache)\n", 46),
    ("one cache for all layers", G, "in zip(params[\"blocks\"], caches):", "in zip(params[\"blocks\"], [caches[0]] * len(caches)):", 47),
    ("first position", G, '[:, -1:]', '[:, :1]', 47),
    ("no final norm", G, 'rmsnorm(x, params["norm"])[:, -1:]', "x[:, -1:]", 47),
    ("feeds everything again", G, "        new = [pick(cached_logits(params, cfg, new, caches))]\n        ids = ids + new\n", "        caches = [KVCache() for _ in caches]\n        ids = ids + [pick(cached_logits(params, cfg, ids, caches))]\n", 48),
    ("never too long", G, "len(ids) + n > cfg.context", "False", 48),
    ("one short of full", G, "len(ids) + n > cfg.context", "len(ids) + n >= cfg.context", 48),

    # Found by the hostile reader: each of these once passed its stage.
    ("second id of a tie ignored", T, "(-counts[pair], pair)", "(-counts[pair], pair[0])", 3),
    ("only the first id compared", T, "tuple(ids[i:i + 2]) == pair", "ids[i] == pair[0] and i + 1 < len(ids)", 4),
    ("never moves on", T, "            out.append(ids[i])\n            i += 1\n", "            out.append(ids[i])\n", 4),
    ("own choice, not best_pair", T, "pair = best_pair(count_pairs(ids))", "counts = count_pairs(ids)\n        pair = max(counts, key=counts.get) if counts else None", 5),
    ("dict order", T, "min(known, key=merges.get)", "next(p for p in merges if p in known)", 6),
    ("result thrown away", T, "ids = merge(ids, pair, merges[pair])", "merge(ids, pair, merges[pair])", 6),
    ("right half not opened", T, "+ expand(right, merges)", "+ bytes([right % 256])", 7),
    ("shifts by the first score", S, "top = max(logits)", "top = logits[0]", 9),
    ("adds exp, not probability", S, "probs = softmax(logits)\n    order", "probs = [math.exp(x) for x in logits]\n    order", 13),
    ("top-p before top-k", S, "    if k is not None:\n        logits = top_k(logits, k)\n    if p is not None:\n        logits = top_p(logits, p)\n", "    if p is not None:\n        logits = top_p(logits, p)\n    if k is not None:\n        logits = top_k(logits, k)\n", 15),
    ("p of 0 means no filter", S, "if p is not None:", "if p:", 15),
    ("divides by 2, not size", R, "[pos * base ** (-2 * i / size)", "[pos * base ** (-i / 2)", 23),
    ("ignores the position", R, "angles(pos, len(vec))", "angles(1, len(vec))", 24),
    ("position used twice", R, "        x, y = vec", "        a = a * pos\n        x, y = vec", 24),
    ("no gradient", M, "((x * x).mean(-1, keepdims=True) + eps) ** 0.5", "((x.data ** 2).mean(-1, keepdims=True) + eps) ** 0.5", 26),
    ("no gradient", M, 'fill(scores, mask, float("-inf"))) @ v', 'fill(scores, mask, float("-inf"))) @ v.data', 29),
    ("square mask", M, "causal_mask(q.shape[-2], k.shape[-2])", "causal_mask(q.shape[-2], q.shape[-2])", 29),
    ("mask by keys only", M, "causal_mask(q.shape[-2], k.shape[-2])", "causal_mask(k.shape[-2], k.shape[-2])", 29),
    ("no gradient", M, 'silu(x @ w["gate"])', 'silu(x @ w["gate"]).data', 31),
    ("leftover norm", M, 'rmsnorm(x, params["norm"])', 'rmsnorm(x, w["norm2"])', 33),
    ("floats", N, "x = np.array([ids[s:s + length] for s in starts])", "x = np.array([ids[s:s + length] for s in starts]) * 1.0", 34),
    ("lists", N, "    return x, y", "    return x.tolist(), y.tolist()", 34),
    ("texts and tokens paired", N, "np.arange(B)[:, None], np.arange(T)", "np.arange(B), np.arange(T)", 35),
    ("first text only", N, "np.arange(B)[:, None]", "0", 35),
    ("no gradient", N, "return -logp[np.arange(B)[:, None], np.arange(T), targets].mean()", "return type(logits)(-logp.data[np.arange(B)[:, None], np.arange(T), targets].mean())", 35),
    ("limit is always 1", N, "g * (limit / length)", "g / length", 37),
    ("no eps", N, " + eps)", ")", 38),
    ("plain sum", N, "m = b1 * m + (1 - b1) * grad", "m = b1 * m + grad", 38),
    ("averages the wrong way round", N, "m = b1 * m + (1 - b1) * grad", "m = (1 - b1) * m + b1 * grad", 38),
    ("eps inside the root", N, "(np.sqrt(v / (1 - b2 ** t)) + eps)", "np.sqrt(v / (1 - b2 ** t) + eps)", 38),
    ("loss as a Tensor", N, "return float(loss.data), [t.grad", "return loss, [t.grad", 40),
    ("step count stuck at 1", N, 'state["t"] += 1', 'state["t"] = 1', 41),
    ("v thrown away", N, 'direction, state["m"][name], state["v"][name] = adam(', 'direction, state["m"][name], _ = adam(', 41),
    ("window without answers", N, "range(0, len(ids) - length, length)", "range(0, len(ids) - length + 1, length)", 42),
    ("always two windows", N, "range(0, len(ids) - length, length)", "[0, length]", 42),
    ("length read after append, one step", G, "start = len(cache)", "start = max(0, len(cache) - 1)", 46),
    ("leftover norm", G, 'rmsnorm(x, params["norm"])', 'rmsnorm(x, w["norm2"])', 47),
    ("one cache shared by all layers", G, '[KVCache() for _ in params["blocks"]]', '[KVCache()] * len(params["blocks"])', 48),
    # Second round.
    ("Adam always at step 1", N, 'state["v"][name], state["t"])', 'state["v"][name], 1)', 41),
    ("count goes up too late", N, '    state["t"] += 1\n    for', '    for', 41),
    ("probabilities returned", S, "        if total >= p:\n            break\n", "        if total >= p:\n            break\n    logits = probs\n", 13),
    ("largest score starts at 0", S, "top = max(logits)", "top = max(0.0, *logits)", 9),
    ("heads and size swapped", M, "x.reshape(B, T, heads, C // heads)", "x.reshape(B, T, C // heads, heads)", 27),
    ("adds before squaring", N, "float((g * g).sum())", "float(g.sum() ** 2)", 37),
    ("largest number of each array", N, "float((g * g).sum())", "float(np.abs(g).max()) ** 2", 37),
    ("clips at lr", N, "clip(grads, 1.0)", "clip(grads, lr)", 41),
    ("last start never drawn", N, "rng.randrange(len(ids) - cfg.context)", "rng.randrange(len(ids) - cfg.context - 1)", 43),
    ("forgets backward", N, "    loss.backward()\n", "", 40),
]

# Correct code that is not ours: (description, file, old text, new text, stage that must accept it).
ACCEPTED = [
    ("softmax through logarithms", S, "    powers = [math.exp(x - top) for x in logits]\n    total = sum(powers)\n    return [p / total for p in powers]", "    whole = top + math.log(sum(math.exp(x - top) for x in logits))\n    return [math.exp(x - whole) for x in logits]", 9),
    ("softmax through logarithms", S, "    powers = [math.exp(x - top) for x in logits]\n    total = sum(powers)\n    return [p / total for p in powers]", "    whole = top + math.log(sum(math.exp(x - top) for x in logits))\n    return [math.exp(x - whole) for x in logits]", 13),
    ("small ints", N, "    return x, y", "    return x.astype(np.uint16), y.astype(np.uint16)", 34),
    ("loss with loops", N, "return -logp[np.arange(B)[:, None], np.arange(T), targets].mean()", "return sum(-logp[b, t, targets[b, t]] for b in range(B) for t in range(T)) / (B * T)", 35),
    ("tiny number in the divisor", N, "g * (limit / length)", "g * (limit / (length + 1e-6))", 37),
    ("averages changed in place", N, "    m = b1 * m + (1 - b1) * grad\n", "    m *= b1\n    m += (1 - b1) * grad\n", 38),
    ("averages changed in place", N, "    m = b1 * m + (1 - b1) * grad\n", "    m *= b1\n    m += (1 - b1) * grad\n", 41),
    ("mask through a logarithm", M, 'softmax(fill(scores, mask, float("-inf")))', "softmax(scores + __import__(\"numpy\").log(~mask))", 29),
    ("mask through a logarithm", M, 'softmax(fill(scores, mask, float("-inf")))', "softmax(scores + __import__(\"numpy\").log(~mask))", 41),
    ("reads the last token too", G, "    new = ids\n    for _ in range(n):\n        new = [pick(cached_logits(params, cfg, new, caches))]\n        ids = ids + new\n", "    logits = cached_logits(params, cfg, ids, caches)\n    for _ in range(n):\n        ids.append(pick(logits))\n        logits = cached_logits(params, cfg, ids[-1:], caches)\n", 48),
    ("prompt one token at a time", G, "    new = ids\n", "    for one in ids[:-1]:\n        cached_logits(params, cfg, [one], caches)\n    new = ids[-1:]\n", 48),
]


def _whole(kind):
    """Rows for the variants of one kind: the old text is the whole function."""
    import ast
    import pathlib
    import sys
    import textwrap
    here = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    from variants import V
    rows = []
    for k, about, file, target, stage, body in V:
        if k != kind:
            continue
        source = (here.parent / "solutions" / file).read_text(encoding="utf-8")
        nodes = ast.parse(source).body
        for name in target.split("."):
            node = next(n for n in nodes if getattr(n, "name", None) == name)
            nodes = node.body
        code = nodes[1:] if ast.get_docstring(node) else nodes
        lines = source.splitlines(keepends=True)
        old = "".join(lines[code[0].lineno - 1:node.end_lineno])
        old_all = "".join(lines[node.lineno - 1:node.end_lineno])
        if isinstance(body, tuple):         # (text in the function, new text)
            assert old.count(body[0]) == 1, f"{about}: {body[0]!r} is there {old.count(body[0])} times"
            changed = old.replace(*body)
        else:
            changed = textwrap.indent(body.strip("\n"), " " * code[0].col_offset) + "\n"
        rows.append((about, file, old_all, old_all.replace(old, changed), stage))
    return rows


MUTATIONS += _whole("W")
ACCEPTED += _whole("C")
