"""Data mixture: how many tokens of each domain go into the training run.

DESIGN DECISION — largest remainder.
Rounding each domain's share independently can make the total miss the budget
by a few tokens, and the error grows with the number of domains. Floor every
share, then hand the leftover tokens to the largest remainders, ties by domain
name, and the total is exact.
"""

from fractions import Fraction


def token_shares(docs):
    """{domain: Fraction of all tokens} from a sequence of (domain, n_tokens)."""
    raise NotImplementedError("stage 23")


def allocate(weights, budget):
    """{domain: int tokens} proportional to weights, summing exactly to budget."""
    raise NotImplementedError("stage 24")


def cap_epochs(weights, available, budget, max_epochs):
    """Like allocate(), but no domain gets more than available[d] * max_epochs.

    A capped domain keeps its cap; its excess goes to the uncapped domains in
    proportion to their weights, repeated until nothing is over its cap.
    Raises ValueError when all caps together are below the budget.
    """
    raise NotImplementedError("stage 25")
