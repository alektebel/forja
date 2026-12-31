"""
Experts: many Think layers, and each token visits only one of them.

DESIGN DECISION — what if everybody wants the same expert?
  All would wait for its machine.
  CHOSEN: an expert takes only so many tokens. The others skip it: x + 0 is still x.
"""

import numpy as np


async def all_to_all(me, parts):
    """parts[i] is for machine i. Returns a list: what each machine had for me."""
    for step in range(1, me.size):
        to = (me.rank + step) % me.size
        me.send(to, parts[to])
    return [parts[i] if i == me.rank else await me.recv(i) for i in range(me.size)]


def route(scores, limit):
    """scores (tokens, experts). Returns the expert of each token, or -1 if it was full."""
    room = [limit] * scores.shape[1]
    chosen = []
    for best in scores.argmax(1):
        chosen.append(int(best) if room[best] > 0 else -1)
        room[best] -= 1
    return np.array(chosen)


async def visit(me, expert, x, chosen):
    """Each token to its expert and back. x (tokens, width), expert i lives on machine i."""
    parts = await all_to_all(me, [x[chosen == i] for i in range(me.size)])
    answers = await all_to_all(me, [expert(part) for part in parts])
    y = np.zeros_like(x)
    for i, answer in enumerate(answers):
        y[chosen == i] = answer
    return y
