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
    return text.split("#")[0].replace(",", " ").split()


def is_label(parts):
    """Given: whether these parts are a label, alone on its line."""
    return len(parts) == 1 and parts[0].endswith(":")


def find_labels(lines):
    """Which instruction comes after each label: {name: number}. `lines` are lists of parts.

    A label is a line with one part that ends in ":". It takes no place in the program.
    """
    labels, number = {}, 0
    for parts in lines:
        if is_label(parts):
            labels[parts[0][:-1]] = number
        elif parts:
            number += 1
    return labels


def operand(text, field, labels, line):
    """The number for one operand: r5 is 5, a label is its place, 12 is 12.

    d, a and b must be registers. imm is a label or a number that fits.
    """
    if field != "imm":
        if text[0] == "r" and text[1:].isdecimal() and int(text[1:]) < REGISTERS:
            return int(text[1:])
        raise CompileError(line, f"{text} is not a register")
    try:
        number = labels[text] if text in labels else int(text)
    except ValueError:
        raise CompileError(line, f"{text} is not a number or a label") from None
    if not SMALLEST <= number <= LARGEST:
        raise CompileError(line, f"{text} does not fit in 14 bits")
    return number


def build(parts, labels, line):
    """The Ins for the parts of one line, for example ["LI", "r1", "5"]."""
    op, texts = parts[0], parts[1:]
    if op not in FIELDS:
        raise CompileError(line, f"{op} is not an instruction")
    if len(texts) != len(FIELDS[op]):
        raise CompileError(line, f"{op} needs {len(FIELDS[op])} operands, not {len(texts)}")
    return Ins(op, **{f: operand(t, f, labels, line) for f, t in zip(FIELDS[op], texts)})


def assemble(text):
    """The program as a list of 32-bit numbers."""
    lines = [split_line(line) for line in text.split("\n")]
    labels = find_labels(lines)
    return [encode(build(parts, labels, number)) for number, parts in enumerate(lines, 1)
            if parts and not is_label(parts)]
