"""Provided, not an exercise: small tasks with answers that a program can check.

    "3+4="  ->  "7."

All 100 sums of two digits, in a fixed order that looks random. The full stop ends the answer,
so the model learns when to stop. A program can say if an answer is right, and that is what
reinforcement learning with verifiable rewards needs: no person, no reward model.
"""

STOP = "."


def sums():
    """[(prompt, answer)] for every a + b with a and b from 0 to 9, shuffled the same way always."""
    pairs = [(f"{a}+{b}=", f"{a + b}{STOP}") for a in range(10) for b in range(10)]
    seed, order = 12345, []
    for _ in pairs:
        seed = (seed * 1103515245 + 12345) % 2147483648
        order.append(seed)
    return [pair for _, pair in sorted(zip(order, pairs))]
