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
    if op in ("DIV", "MOD") and b == 0:
        raise Fault(f"{op} by zero")
    if op == "ADD":
        result = a + b
    elif op == "SUB":
        result = a - b
    elif op == "MUL":
        result = a * b
    elif op == "DIV":
        result = divide(a, b)
    elif op == "MOD":
        result = a - b * divide(a, b)
    elif op == "LT":
        result = int(a < b)
    else:
        result = int(a == b)
    return wrap(result)


class Thread:
    """What belongs to one thread: its number, its registers and its own slots."""

    def __init__(self, tid):
        self.tid = tid
        self.registers = [0] * REGISTERS
        self.slots = {}

    def compute(self, ins):
        """Do LI, MOV, TID or a calculation: work out a number and put it into register d."""
        r = self.registers
        if ins.op == "LI":
            r[ins.d] = ins.imm
        elif ins.op == "MOV":
            r[ins.d] = r[ins.a]
        elif ins.op == "TID":
            r[ins.d] = self.tid
        else:
            r[ins.d] = alu(ins.op, r[ins.a], r[ins.b])

    def access(self, ins, memory):
        """Do LD, ST, GET or PUT. Fault if LD or ST uses an address outside `memory`."""
        r = self.registers
        if ins.op == "GET":
            r[ins.d] = self.slots[ins.imm]
        elif ins.op == "PUT":
            self.slots[ins.imm] = r[ins.a]
        elif not 0 <= r[ins.a] < len(memory):
            raise Fault(f"address {r[ins.a]} is outside the memory")
        elif ins.op == "LD":
            r[ins.d] = memory[r[ins.a]]
        else:
            memory[r[ins.a]] = r[ins.b]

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
        if not 0 <= self.pc < len(self.words):
            raise Fault(f"pc {self.pc} is outside the program")
        return decode(self.words[self.pc])

    def next_pc(self, ins):
        """Where to go after `ins`: for JMP and JZ perhaps to imm, else to the next word."""
        if ins.op == "JMP":
            return ins.imm
        if ins.op == "JZ" and self.thread.registers[ins.a] == 0:
            return ins.imm
        return self.pc + 1

    def step(self):
        """Do one instruction: fetch it, count it, do its work, move self.pc."""
        ins = self.fetch()
        self.steps += 1
        if ins.op == "HALT":
            self.halted = True
        elif ins.op not in ("JMP", "JZ"):
            self.thread.do(ins, self.memory)
        self.pc = self.next_pc(ins)

    def run(self, most=1_000_000):
        """Step until HALT. Fault after `most` steps: the program probably never ends."""
        while not self.halted:
            if self.steps >= most:
                raise Fault(f"no end after {most} steps, at pc {self.pc}")
            self.step()


def run_threads(words, memory, threads):
    """Run the program once for each thread, 0 to threads - 1. Returns the steps of all."""
    steps = 0
    for tid in range(threads):
        cpu = CPU(words, memory, tid)
        cpu.run()
        steps += cpu.steps
    return steps
