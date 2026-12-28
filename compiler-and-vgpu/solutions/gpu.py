"""
The GPU: eight threads, called lanes, and only one pc for all of them.

It reads one instruction and all lanes do it, each with its own registers. That is why a
GPU is fast, and why an `if` is a problem: the lanes cannot go to different places.

DESIGN DECISION: what happens when the lanes disagree?
  Give each lane its own pc. Then each needs its own reader too, and we have eight CPUs.
  CHOSEN: go through both parts, one after the other. In each, some lanes switch off.
"""

from bits import decode
from cpu import Thread
from isa import Fault


class GPU:
    def __init__(self, words, memory, tids):
        self.words, self.memory = words, memory
        self.lanes = [Thread(tid) for tid in tids]
        self.active = set(range(len(self.lanes)))   # the numbers of the lanes that take part
        self.stack = []         # for each open if or loop: (active before it, lanes that wait)
        self.pc = self.issued = self.worked = 0
        self.halted = False

    def choose(self, register):
        """Given: the active lanes that do not have 0 in this register."""
        return {lane for lane in self.active if self.lanes[lane].registers[register] != 0}

    def work(self, ins):
        """All active lanes do the instruction. Count 1 in self.issued, and the lanes in self.worked."""
        for lane in sorted(self.active):
            self.lanes[lane].do(ins, self.memory)
        self.issued += 1
        self.worked += len(self.active)

    def branch(self, ins):
        """Where to go after a JZ. Fault if the active lanes do not agree."""
        yes = self.choose(ins.a)
        if yes and yes != self.active:
            raise Fault(f"pc {self.pc}: the lanes disagree, and they have only one pc")
        return self.pc + 1 if yes else ins.imm

    def split(self, ins):
        """SPLIT: lanes with 0 in a wait, the others go on. If all wait, go to imm."""
        yes = self.choose(ins.a)
        self.stack.append((self.active, self.active - yes))
        self.active = yes
        return self.pc + 1 if yes else ins.imm

    def other(self, ins):
        """ELSE: the lanes that waited are active now. If there are none, go to imm."""
        self.active = self.stack[-1][1]
        return self.pc + 1 if self.active else ins.imm

    def again(self, ins):
        """WHILE: lanes with 0 in a leave the loop. If none is left, go to imm."""
        self.active = self.choose(ins.a)
        return self.pc + 1 if self.active else ins.imm

    def step(self):
        """Given: read one instruction and send it to the right place."""
        if not 0 <= self.pc < len(self.words):
            raise Fault(f"pc {self.pc} is outside the program")
        ins, after = decode(self.words[self.pc]), self.pc + 1
        special = {"JZ": self.branch, "SPLIT": self.split, "ELSE": self.other, "WHILE": self.again}
        if ins.op in special or ins.op in ("HALT", "JMP", "ENTER", "JOIN"):
            self.issued += 1
            self.worked += len(self.active)
        if ins.op in special:
            after = special[ins.op](ins)
        elif ins.op == "HALT":
            self.halted = True
        elif ins.op == "JMP":
            after = ins.imm
        elif ins.op == "ENTER":
            self.stack.append((self.active, set()))
        elif ins.op == "JOIN":
            self.active = self.stack.pop()[0]
        else:
            self.work(ins)
        self.pc = after

    def run(self, most=1_000_000):
        while not self.halted:
            if self.issued >= most:
                raise Fault(f"no end after {most} instructions, at pc {self.pc}")
            self.step()
