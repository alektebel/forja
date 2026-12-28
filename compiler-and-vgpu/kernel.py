"""
The same program on the GPU: other code for if and while, and threads in groups of eight.
"""

from codegen import Generator
from gpu import GPU


class GpuGenerator(Generator):
    """Makes code for the GPU. Only if and while are different."""

    def if_(self, condition, then, other):
        """Emit SPLIT, `then`, ELSE, `other`, JOIN. SPLIT can go to the ELSE, and ELSE to the JOIN."""
        # TODO: stage 54: If for eight
        raise NotImplementedError("GpuGenerator.if_")

    def while_(self, condition, body):
        """Emit ENTER, then the loop with WHILE in place of JZ, then JOIN."""
        # TODO: stage 55: While for eight
        raise NotImplementedError("GpuGenerator.while_")


def launch(words, memory, threads, size=8):
    """Run threads 0 to threads - 1 in groups of `size`. Returns the sums (issued, worked).

    The last group may be smaller.
    """
    # TODO: stage 56: The same picture
    raise NotImplementedError("launch")


def efficiency(issued, worked, size=8):
    """The share of the lanes' time that did something, from 0 to 1. Nothing issued: 0."""
    return worked / (issued * size) if issued else 0.0
