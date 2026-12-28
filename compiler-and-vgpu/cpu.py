"""
The CPU: one thread, one instruction after the other.

DESIGN DECISION: does the machine run Python objects or numbers?
  Objects would be faster here.
  CHOSEN: numbers. A real machine finds 32 bits in its memory and has to work out what
  they mean, every time.
"""

from bits import decode, divide, wrap
from isa import MEMORY, REGISTERS, Fault


def alu(op, a, b):
    """The result of a calculation, wrapped to 32 bits. LT and EQ give 1 or 0."""
    # TODO: stage 7: The part that calculates
    raise NotImplementedError("alu")


class Thread:
    """What belongs to one thread: its number, its registers and its own slots."""

    def __init__(self, tid):
        self.tid = tid
        self.registers = [0] * REGISTERS
        self.slots = {}

    def compute(self, ins):
        """Do LI, MOV, TID or a calculation: work out a number and put it into register d."""
        # TODO: stage 8: Registers
        raise NotImplementedError("Thread.compute")

    def access(self, ins, memory):
        """Do LD, ST, GET or PUT. Fault if LD or ST uses an address outside `memory`."""
        # TODO: stage 9: Memory
        raise NotImplementedError("Thread.access")

    def do(self, ins, memory):
        """Given: sends each instruction to the right place."""
        if ins.op in MEMORY:
            self.access(ins, memory)
        else:
            self.compute(ins)


class CPU:
    def __init__(self, words, memory, tid=0):
        self.words, self.memory, self.thread = words, memory, Thread(tid)
        self.pc = 0             # the number of the next instruction
        self.steps = 0          # how many instructions it has done
        self.halted = False

    def fetch(self):
        """The instruction at self.pc, decoded. Fault if the program has no such word."""
        # TODO: stage 10: Which one is next?
        raise NotImplementedError("CPU.fetch")

    def next_pc(self, ins):
        """Where to go after `ins`: for JMP and JZ perhaps to imm, else to the next word."""
        # TODO: stage 11: Jump
        raise NotImplementedError("CPU.next_pc")

    def step(self):
        """Do one instruction: fetch it, count it, do its work, move self.pc."""
        # TODO: stage 12: One step
        raise NotImplementedError("CPU.step")

    def run(self, most=1_000_000):
        """Step until HALT. Fault after `most` steps: the program probably never ends."""
        # TODO: stage 13: Run to the end
        raise NotImplementedError("CPU.run")


def run_threads(words, memory, threads):
    """Run the program once for each thread, 0 to threads - 1. Returns the steps of all."""
    # TODO: stage 14: One program, many threads
    raise NotImplementedError("run_threads")
