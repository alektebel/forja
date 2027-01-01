"""
Decision: a language model that acts.

The Decision Transformer (Chen et al. 2021) treats reinforcement learning as next-token
prediction. A trajectory becomes a sequence of (return still to come, state, action), and the
model learns which action comes next. To act well, ask for a high return and read off the action.

The world is a corridor: start at 0, the door is at 5, each step costs 1 (reward -1), and after
12 steps the episode ends anyway. The data comes from walkers who go right with probability
0.3 to 0.9: none of them is good, some are lucky.

DESIGN DECISION — numbers or tokens?
  The paper embeds returns and states as real numbers.
  CHOSEN: tokens, so that your model, your loss on masked targets and your next_logits work
  unchanged. Returns 0 to -12, positions 0 to 5 and 2 actions: 21 tokens.
"""

from random import Random

from generate import next_logits
from model import forward
from train import new_state
from tune import apply, masked_loss, pad, shift

DOOR, HORIZON = 5, 12
RETURN, STATE, ACTION = 0, 13, 19            # where each kind of token starts
VOCAB = 21


def step(pos, action):
    """Provided, not an exercise: action 1 goes right, 0 left (not below 0). -> (pos, reward, done)"""
    pos = max(0, pos + (1 if action else -1))
    return pos, -1, pos == DOOR


def walk(rng, right):
    """Provided, not an exercise: one episode of a walker who goes right with probability right.

    Returns (states, actions, rewards), one of each per step.
    """
    pos, states, actions, rewards = 0, [], [], []
    for _ in range(HORIZON):
        action = int(rng.random() < right)
        states.append(pos)
        pos, reward, done = step(pos, action)
        actions.append(action)
        rewards.append(reward)
        if done:
            break
    return states, actions, rewards


def returns_to_go(rewards):
    """For each step, the sum of the rewards from it to the end."""
    out, total = [], 0
    for r in reversed(rewards):
        total += r
        out.append(total)
    return out[::-1]


def step_tokens(to_go, state, action):
    """[the return token, the state token, the action token]. Returns outside 0..-12 are clipped."""
    return [RETURN + min(HORIZON, max(0, -to_go)), STATE + state, ACTION + action]


def example(states, actions, rewards):
    """(ids, mask) of one episode: the tokens of each step in turn; the mask is 1 on actions."""
    ids = []
    for g, s, a in zip(returns_to_go(rewards), states, actions):
        ids += step_tokens(g, s, a)
    return ids, [0, 0, 1] * len(states)


def train_dt(params, cfg, examples, steps, lr=0.01, size=16, seed=0):
    """As sft: each step `size` examples by rng.choice, shift, pad, masked_loss, apply."""
    rng, state, losses = Random(seed), new_state(params), []
    for _ in range(steps):
        x, y, m = pad([shift(*rng.choice(examples)) for _ in range(size)])
        losses.append(apply(params, state, masked_loss(forward(params, cfg, x), y, m), lr))
    return losses


def choose(params, cfg, ids):
    """The action (0 or 1) whose token scores higher after ids."""
    scores = next_logits(params, cfg, ids)
    return int(scores[ACTION + 1] > scores[ACTION])


def rollout(params, cfg, target):
    """Act in the corridor asking for `target` return. Returns the return it got."""
    pos, to_go, ids, total = 0, target, [], 0
    for _ in range(HORIZON):
        ids += step_tokens(to_go, pos, 0)[:2]
        action = choose(params, cfg, ids)
        ids.append(ACTION + action)
        pos, reward, done = step(pos, action)
        to_go, total = to_go - reward, total + reward
        if done:
            break
    return total
