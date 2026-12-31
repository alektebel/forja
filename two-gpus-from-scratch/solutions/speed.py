"""
Two GPUs that are not the same: how fast is each, and how do you share the work?

DESIGN DECISION — how do you split work between a fast GPU and a slow one?
  Half and half: the fast one waits for the slow one at every step.
  CHOSEN: in proportion to what each can do (speed for compute, memory for what must be kept),
  in whole pieces (layers, rows), so that the pieces add up to the total exactly.
"""


def matmul_rate(n, seconds):
    """Floating point operations per second of an n x n by n x n matmul: 2 n^3 of them."""
    return 2 * n ** 3 / seconds


def shares(weights, total):
    """`total` whole pieces, shared in proportion to weights. Leftovers go to the largest remainders."""
    exact = [total * w / sum(weights) for w in weights]
    given = [int(e) for e in exact]
    order = sorted(range(len(weights)), key=lambda i: -(exact[i] - given[i]))
    for i in order[:total - sum(given)]:
        given[i] += 1
    return given


if __name__ == "__main__":
    print("16 GB and 8 GB, 24 layers:", shares([16, 8], 24))
    print("speeds 1.2 and 1.0, 10 pieces:", shares([1.2, 1.0], 10))
