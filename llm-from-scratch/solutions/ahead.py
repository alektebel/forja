"""
Ahead: learn the token after next as well.

DeepSeek V3 trains with multi-token prediction (MTP): a small extra block reads the model's
last hidden state at t and the embedding of token t + 1, and predicts token t + 2. After
training it can be thrown away, or used to guess two tokens at once when writing.

DESIGN DECISION — a second head, or a second block?
  Gloeckle et al. (2024) put independent heads on the same hidden state.
  CHOSEN: DeepSeek's way, one extra block that also sees the next token: the prediction of
  t + 2 is then made knowing t + 1, as the model will when it writes.
"""

import numpy as np

from engine import Tensor
from model import block, embed, rmsnorm, self_attention
from train import cross_entropy


def weights(cfg, seed=0):
    """Provided, not an exercise: init_params plus params["ahead"], one extra block with
    "from_hidden" and "from_token" (C, C) and "norm_h", "norm_t"."""
    from engine import init_params
    params, extra = init_params(cfg, seed), init_params(cfg, seed + 1)["blocks"][0]
    rng = np.random.default_rng(seed + 2)
    w = lambda: Tensor(rng.normal(0.0, 0.08, (cfg.width, cfg.width)))
    extra.update(from_hidden=w(), from_token=w(), norm_h=Tensor(np.ones(cfg.width)),
                 norm_t=Tensor(np.ones(cfg.width)))
    params["ahead"] = [extra]
    return params


def hidden(params, cfg, ids):
    """model.forward up to the last block: (B, T, C), before the final norm."""
    x = embed(params["embed"], ids)
    for w in params["blocks"]:
        x = block(x, w, lambda y, w=w: self_attention(y, w, cfg.heads))
    return x


def scores(params, x):
    """The shared output: rmsnorm with params["norm"], then @ embed.T."""
    return rmsnorm(x, params["norm"]) @ params["embed"].swap()


def look_ahead(params, cfg, h, next_ids):
    """The MTP block: mix rmsnorm(h) and rmsnorm(embed(next_ids)), then one block."""
    w = params["ahead"][0]
    token = rmsnorm(embed(params["embed"], next_ids), w["norm_t"])
    mixed = rmsnorm(h, w["norm_h"]) @ w["from_hidden"] + token @ w["from_token"]
    return block(mixed, w, lambda y: self_attention(y, w, cfg.heads))


def mtp_loss(params, cfg, x, y, weight):
    """Loss on y, plus weight times the loss on the token after next, from look_ahead."""
    h = hidden(params, cfg, x)
    main = cross_entropy(scores(params, h), y)
    later = look_ahead(params, cfg, h[:, :-1], y[:, :-1])
    return main + cross_entropy(scores(params, later), y[:, 1:]) * weight


def two_guesses(params, cfg, ids):
    """Greedy guesses for the next token and the one after, from one forward: [a, b]."""
    x = np.array([ids])
    h = hidden(params, cfg, x)
    a = int(scores(params, h).data[0, -1].argmax())
    later = look_ahead(params, cfg, h[:, -1:], np.array([[a]]))
    return [a, int(scores(params, later).data[0, -1].argmax())]
