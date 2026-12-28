"""
The same program on the GPU: other code for if and while, and threads in groups of eight.
"""

from codegen import Generator
from gpu import GPU


class GpuGenerator(Generator):
    """Makes code for the GPU. Only if and while are different."""

    def if_(self, condition, then, other):
        """Emit SPLIT, `then`, ELSE, `other`, JOIN. SPLIT can go to the ELSE, and ELSE to the JOIN."""
        otherwise, end = self.new("L"), self.new("L")
        self.emit("SPLIT", self.expression(condition), otherwise)
        self.statements(then)
        self.emit("label", otherwise)
        self.emit("ELSE", end)
        self.statements(other)
        self.emit("label", end)
        self.emit("JOIN")

    def while_(self, condition, body):
        """Emit ENTER, then the loop with WHILE in place of JZ, then JOIN."""
        top, end = self.new("L"), self.new("L")
        self.emit("ENTER")
        self.emit("label", top)
        self.emit("WHILE", self.expression(condition), end)
        self.statements(body)
        self.emit("JMP", top)
        self.emit("label", end)
        self.emit("JOIN")


def launch(words, memory, threads, size=8):
    """Run threads 0 to threads - 1 in groups of `size`. Returns the sums (issued, worked).

    The last group may be smaller.
    """
    issued = worked = 0
    for first in range(0, threads, size):
        gpu = GPU(words, memory, range(first, min(first + size, threads)))
        gpu.run()
        issued += gpu.issued
        worked += gpu.worked
    return issued, worked


def efficiency(issued, worked, size=8):
    """The share of the lanes' time that did something, from 0 to 1. Nothing issued: 0."""
    return worked / (issued * size) if issued else 0.0
