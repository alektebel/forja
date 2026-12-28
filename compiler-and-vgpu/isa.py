"""Provided, not an exercise: the instructions that both machines understand.

A machine has 8 registers, r0 to r7, each with one 32-bit number. An instruction is one
32-bit word too:

    | op: 6 bits | d: 4 | a: 4 | b: 4 | imm: 14 bits |

d is the register that gets the result, a and b are read, imm is a small number. Bit 0 is
the rightmost. A 32-bit number like this is what processors call a word. (There is room
for 16 registers. This machine has 8.)

DESIGN DECISION: every instruction has the same length.
  Different lengths make programs smaller, but you must read one instruction to know where
  the next begins.
  CHOSEN: 32 bits for all. Instruction 7 is simply word 7.
"""

from typing import NamedTuple

REGISTERS = 8
LAYOUT = {"op": (26, 6), "d": (22, 4), "a": (18, 4), "b": (14, 4), "imm": (0, 14)}   # (lowest bit, bits)
SMALLEST, LARGEST = -8192, 8191             # what fits in imm


class Ins(NamedTuple):
    op: str
    d: int = 0
    a: int = 0
    b: int = 0
    imm: int = 0


class Fault(Exception):
    """The machine cannot go on. The message says where and why."""


class CompileError(Exception):
    """The program text is wrong. The message says in which line."""

    def __init__(self, line, message):
        super().__init__(f"line {line}: {message}")
        self.line = line


# name: the fields it uses, in the order in which they are written
FIELDS = {
    "HALT": (),             # stop
    "LI": ("d", "imm"),     # d = imm
    "MOV": ("d", "a"),      # d = a
    "TID": ("d",),          # d = the number of this thread
    "ADD": ("d", "a", "b"), "SUB": ("d", "a", "b"), "MUL": ("d", "a", "b"),
    "DIV": ("d", "a", "b"), "MOD": ("d", "a", "b"),
    "LT": ("d", "a", "b"),  # d = 1 if a < b, else 0
    "EQ": ("d", "a", "b"),  # d = 1 if a == b, else 0
    "LD": ("d", "a"),       # d = memory[a]
    "ST": ("a", "b"),       # memory[a] = b
    "GET": ("d", "imm"),    # d = this thread's own slot number imm
    "PUT": ("a", "imm"),    # own slot number imm = a
    "JMP": ("imm",),        # go to instruction imm
    "JZ": ("a", "imm"),     # go to instruction imm if a is 0
    # only for the GPU, where eight threads (lanes) share one program. Not needed before stage 49
    "SPLIT": ("a", "imm"),  # lanes where a is 0 wait; the others go on
    "ELSE": ("imm",),       # change over: now those who waited
    "ENTER": (),            # remember who is active before a loop
    "WHILE": ("a", "imm"),  # lanes where a is 0 leave the loop
    "JOIN": (),             # everybody who was active before is active again
}
NAMES = list(FIELDS)                        # NAMES[3] is "TID": the number of an operation
CODES = {name: code for code, name in enumerate(NAMES)}
MATHS = ("ADD", "SUB", "MUL", "DIV", "MOD", "LT", "EQ")
MEMORY = ("LD", "ST", "GET", "PUT")


def show(ins):
    """An instruction as text, for example "ADD r1, r2, r3"."""
    parts = [str(getattr(ins, f)) if f == "imm" else f"r{getattr(ins, f)}" for f in FIELDS[ins.op]]
    return f"{ins.op} {', '.join(parts)}".strip()
