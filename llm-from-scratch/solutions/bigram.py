"""
The smallest language model: count what follows each token.

It is a real language model: tokens in, scores for the next token out. It can only see
one token back, and its loss is the number your transformer has to beat.

DESIGN DECISION — what about a pair that never appeared?
  A count of 0 means log(0), and a single surprise makes the loss infinite.
  CHOSEN: pretend every pair was seen one extra time.

DESIGN DECISION — what does `generate` know about the model?
  CHOSEN: nothing. It calls a function from ids to scores, so the same loop runs this
  model now and your transformer later.
"""

import math
from typing import Callable, List


def count_next(ids: List[int], vocab: int) -> List[List[int]]:
    """A vocab x vocab table: table[a][b] is how often b came right after a."""
    table = [[0] * vocab for _ in range(vocab)]
    for a, b in zip(ids, ids[1:]):
        table[a][b] += 1
    return table


def bigram_logits(table: List[List[int]], ids: List[int]) -> List[float]:
    """Scores for the next token: log(count + 1), looking only at the last id."""
    return [math.log(count + 1) for count in table[ids[-1]]]


def generate(next_logits: Callable[[List[int]], List[float]], ids: List[int], n: int,
             pick: Callable[[List[float]], int]) -> List[int]:
    """`ids` plus `n` new tokens. Each new token is input for the next one."""
    ids = list(ids)
    for _ in range(n):
        ids.append(pick(next_logits(ids)))
    return ids


if __name__ == "__main__":
    from random import Random
    import corpus
    from sampling import sample
    from tokenizer import decode, encode, train_bpe
    merges = train_bpe(corpus.TRAIN_TEXT, 64)
    table = count_next(encode(corpus.TRAIN_TEXT, merges), 320)
    rng = Random(1)
    out = generate(lambda ids: bigram_logits(table, ids), encode("mia", merges), 40,
                   lambda logits: sample(logits, rng, k=5))
    print(decode(out, merges))
