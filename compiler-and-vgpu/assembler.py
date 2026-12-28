"""
The assembler: from "ADD r1, r2, r3" to a number.

DESIGN DECISION: how can a jump go to a label that comes later?
  You can leave a hole and fill it in when the label turns up.
  CHOSEN: read the text twice. First find every label, then translate.
"""

from bits import encode
from isa import FIELDS, LARGEST, REGISTERS, SMALLEST, CompileError, Ins


def split_line(text):
    """The parts of a line, without commas and without the comment that # begins."""
    # TODO: stage 15: Parts of a line
    raise NotImplementedError("split_line")


def is_label(parts):
    """Given: whether these parts are a label, alone on its line."""
    return len(parts) == 1 and parts[0].endswith(":")


def find_labels(lines):
    """Which instruction comes after each label: {name: number}. `lines` are lists of parts.

    A label is a line with one part that ends in ":". It takes no place in the program.
    """
    # TODO: stage 16: Where is the label?
    raise NotImplementedError("find_labels")


def operand(text, field, labels, line):
    """The number for one operand: r5 is 5, a label is its place, 12 is 12.

    d, a and b must be registers. imm is a label or a number that fits.
    """
    # TODO: stage 17: What does r2 mean?
    raise NotImplementedError("operand")


def build(parts, labels, line):
    """The Ins for the parts of one line, for example ["LI", "r1", "5"]."""
    # TODO: stage 18: One line, one instruction
    raise NotImplementedError("build")


def assemble(text):
    """The program as a list of 32-bit numbers."""
    # TODO: stage 19: From text to program
    raise NotImplementedError("assemble")
