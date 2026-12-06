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
    totals = {}
    for domain, n in docs:
        totals[domain] = totals.get(domain, 0) + n
    whole = sum(totals.values())
    if not whole:
        raise ValueError("no tokens")
    return {domain: Fraction(n, whole) for domain, n in totals.items()}


def allocate(weights, budget):
    """{domain: int tokens} proportional to weights, summing exactly to budget."""
    total = sum(Fraction(w) for w in weights.values())
    if total <= 0:
        raise ValueError("weights must sum to more than zero")
    exact = {d: Fraction(w) / total * budget for d, w in weights.items()}
    out = {d: int(x) for d, x in exact.items()}
    left = budget - sum(out.values())
    order = sorted(exact, key=lambda d: (-(exact[d] - out[d]), d))
    for d in order[:left]:
        out[d] += 1
    return out


def cap_epochs(weights, available, budget, max_epochs):
    """Like allocate(), but no domain gets more than available[d] * max_epochs.

    A capped domain keeps its cap; its excess goes to the uncapped domains in
    proportion to their weights, repeated until nothing is over its cap.
    Raises ValueError when all caps together are below the budget.
    """
    caps = {d: available[d] * max_epochs for d in weights}
    if sum(caps.values()) < budget:
        raise ValueError("caps total %d < budget %d" % (sum(caps.values()), budget))
    fixed = {}
    while True:
        free = {d: w for d, w in weights.items() if d not in fixed}
        share = allocate(free, budget - sum(fixed.values())) if free else {}
        over = [d for d in share if share[d] > caps[d]]
        if not over:
            share.update(fixed)
            return share
        for d in over:
            fixed[d] = caps[d]
