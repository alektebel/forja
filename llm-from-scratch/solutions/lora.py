"""
LoRA: fine-tune a few small matrices, and leave the model as it is.

Full fine-tuning (stage 94) changes all 30,880 weights, and Adam keeps two more numbers for
each. LoRA (Hu et al., 2021) freezes them and learns, next to a chosen matrix W (rows, cols),
two thin ones: A (rows, r) and B (r, cols). The model then uses W + scale * A @ B. With r = 2
that is 2 * (rows + cols) numbers in place of rows * cols. B starts at zero, so at step 0 the
model is exactly the one you had.

DESIGN DECISION — which matrices?
  The paper adapted only the query and value of attention; later work (QLoRA) found every
  matrix works better.
  CHOSEN: you name them. llm.py tries the query and value, and all seven.
DESIGN DECISION — keep the adapters apart, or merge them?
  Apart: one base model in memory serves many tasks, each a small file. Merged: W + scale A B
  is one matrix again, and the model costs nothing extra to run. Both are here.

The engine has no way to freeze a Tensor: backward() still fills .grad on the base weights.
Only the adapters are given to apply(), so only they move.
"""

import copy
from random import Random

import numpy as np

from engine import Tensor
from model import forward
from train import new_state
from tune import apply, batch_of, masked_loss


def adapters(params, names, rank, seed=0):
    """{"blocks": [one dict per block]} with, for each name, "<name>.a" (rows, rank) drawn
    from N(0, 0.08) and "<name>.b" (rank, cols) of zeros. rows, cols: the shape of w[name]."""
    rng, blocks = np.random.default_rng(seed), []
    for w in params["blocks"]:
        blocks.append({})
        for name in names:
            rows, cols = w[name].shape
            blocks[-1][name + ".a"] = Tensor(rng.normal(0.0, 0.08, (rows, rank)))
            blocks[-1][name + ".b"] = Tensor(np.zeros((rank, cols)))
    return {"blocks": blocks}


def lora_forward(params, lora, cfg, ids, scale):
    """forward() with each adapted matrix w[name] replaced by w[name] + (a @ b) * scale."""
    blocks = []
    for w, extra in zip(params["blocks"], lora["blocks"]):
        names = [key[:-2] for key in extra if key.endswith(".a")]
        blocks.append({**w, **{n: w[n] + (extra[n + ".a"] @ extra[n + ".b"]) * scale for n in names}})
    return forward({**params, "blocks": blocks}, cfg, ids)


def lora_sft(params, lora, cfg, pairs, steps, scale, lr=0.01, size=16, seed=0):
    """sft(), with the loss of lora_forward, and only the adapters given to apply. Returns the losses."""
    rng, state, losses = Random(seed), new_state(lora), []
    for _ in range(steps):
        x, y, m = batch_of([rng.choice(pairs) for _ in range(size)])
        losses.append(apply(lora, state, masked_loss(lora_forward(params, lora, cfg, x, scale), y, m), lr))
    return losses


def merged(params, lora, scale):
    """A copy of params with (a @ b) * scale added into each adapted matrix: a plain model again."""
    out = copy.deepcopy(params)
    for w, extra in zip(out["blocks"], lora["blocks"]):
        for key in extra:
            if key.endswith(".a"):
                w[key[:-2]].data = w[key[:-2]].data + extra[key].data @ extra[key[:-2] + ".b"].data * scale
    return out
