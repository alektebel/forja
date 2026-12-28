"""
Generation: your transformer writes, first the simple way, then without waste.

The simple way rereads the whole text for every new token. But the keys and values of
old tokens never change, so a cache can keep them.

DESIGN DECISION — how close must the cached answer be?
  CHOSEN: the same, up to float rounding (1e-9). A cache is a speed-up; if it changes
  the text it is a bug.
"""

import numpy as np

from engine import concat, rope
from model import attend, block, embed, forward, merge_heads, rmsnorm, split_heads


def next_logits(params, cfg, ids):
    """Scores for the token after `ids`, as a list of floats.

    The model reads at most cfg.context tokens: keep the newest.
    """
    # TODO: stage 44: Your GPT speaks
    raise NotImplementedError("next_logits")


class KVCache:
    """The keys and values of one layer, for every token read so far."""

    def __init__(self):
        self.k = None
        self.v = None

    def __len__(self):
        return 0 if self.k is None else self.k.shape[-2]

    def append(self, k, v):
        """Add new tokens at the end (time axis). Returns all keys, all values, as Tensors."""
        # TODO: stage 45: Remember keys and values
        raise NotImplementedError("KVCache.append")


def cached_attention(x, w, heads, cache):
    """self_attention for the newest tokens only; older ones come from `cache`."""
    # TODO: stage 46: Attend with a memory
    raise NotImplementedError("cached_attention")


def cached_logits(params, cfg, new_ids, caches):
    """Read `new_ids` (caches[i] belongs to layer i); scores for the next token."""
    # TODO: stage 47: The whole model with a memory
    raise NotImplementedError("cached_logits")


def generate_cached(params, cfg, ids, n, pick):
    """Same result as generate(), but the model reads each token at most once.

    ValueError if ids plus n new tokens do not fit in cfg.context.
    """
    # TODO: stage 48: Fast generation
    raise NotImplementedError("generate_cached")


if __name__ == "__main__":
    from engine import WORK, Config, init_params
    from bigram import generate
    from sampling import greedy
    cfg = Config(vocab=320)
    params = init_params(cfg)
    WORK[0] = 0
    slow = generate(lambda ids: next_logits(params, cfg, ids), [1, 2, 3], 40, greedy)
    a, WORK[0] = WORK[0], 0
    fast = generate_cached(params, cfg, [1, 2, 3], 40, greedy)
    print("same text:", slow == fast, f"| work {a:,} -> {WORK[0]:,} ({a / WORK[0]:.0f}x less)")
