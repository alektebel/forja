"""
From names to real registers. There are 8, and the program may need more.

r0 to r5 are for names. Names that find no place live in slots, the memory that belongs to
each thread. r6 and r7 are kept free, to bring them in and out.

DESIGN DECISION: how do we find out who can share a register?
  Draw which names are alive together, and colour the drawing: good, and slow.
  CHOSEN: go through the code once, from top to bottom. A name is alive from its first
  line to its last.
"""

from isa import FIELDS

FREE = ("r0", "r1", "r2", "r3", "r4", "r5")
SCRATCH = ("r6", "r7")


def names_in(ins):
    """The register names in one instruction. Labels and numbers are not registers."""
    # TODO: stage 40: Who is in here?
    raise NotImplementedError("names_in")


def live_ranges(code):
    """Where each name is used first and last: {name: (first, last)}, as places in `code`."""
    # TODO: stage 41: From first to last
    raise NotImplementedError("live_ranges")


def find_loops(code):
    """Each jump back, as (place of the label, place of the JMP), in the order of the JMPs."""
    # TODO: stage 42: Find the way back
    raise NotImplementedError("find_loops")


def stretch(ranges, loops):
    """The ranges, longer where a loop needs it.

    A name that was there before the loop, and is last used inside, lives to the loop's end.
    """
    # TODO: stage 43: Alive in the next round
    raise NotImplementedError("stretch")


def victim(names, ranges):
    """The name whose last use comes latest."""
    # TODO: stage 44: Who has to go?
    raise NotImplementedError("victim")


def free_register(alive, places):
    """The first register in FREE that none of the names in `alive` has, or None."""
    # TODO: stage 45: Which one is free?
    raise NotImplementedError("free_register")


def allocate(ranges):
    """Where each name lives: {name: "r3"} or {name: 0} for slot 0, 1, 2, ...

    Take the names in the order in which they start. If no register is free, the victim
    among those alive (the new one too) goes to the next slot.
    """
    # TODO: stage 46: Give out the registers
    raise NotImplementedError("allocate")


def rewrite(ins, places):
    """The instruction with real registers, as a list: perhaps with GETs before and a PUT after.

    A name in a slot is read into r6 (field a) or r7 (field b), and written from r6 (field d).
    """
    # TODO: stage 47: In and out
    raise NotImplementedError("rewrite")


def to_text(code):
    """Given: the code as text for the assembler."""
    return "\n".join(f"{ins[1]}:" if ins[0] == "label" else
                     f"    {ins[0]} {', '.join(str(word) for word in ins[1:])}" for ins in code)
