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
    # TODO: stage 151: What is still to come
    raise NotImplementedError("returns_to_go")


def step_tokens(to_go, state, action):
    """[the return token, the state token, the action token]. Returns outside 0..-12 are clipped."""
    # TODO: stage 152: A step as three tokens
    raise NotImplementedError("step_tokens")


def example(states, actions, rewards):
    """(ids, mask) of one episode: the tokens of each step in turn; the mask is 1 on actions."""
    # TODO: stage 153: An episode to learn from
    raise NotImplementedError("example")


def train_dt(params, cfg, examples, steps, lr=0.01, size=16, seed=0):
    """As sft: each step `size` examples by rng.choice, shift, pad, masked_loss, apply."""
    # TODO: stage 154: Train on episodes
    raise NotImplementedError("train_dt")


def choose(params, cfg, ids):
    """The action (0 or 1) whose token scores higher after ids."""
    # TODO: stage 155: Read off the action
    raise NotImplementedError("choose")


def rollout(params, cfg, target):
    """Act in the corridor asking for `target` return. Returns the return it got."""
    # TODO: stage 156: Ask for a return
    raise NotImplementedError("rollout")
