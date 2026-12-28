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
    if ins[0] == "label":
        return []
    return [name for field, name in zip(FIELDS[ins[0]], ins[1:]) if field != "imm"]


def live_ranges(code):
    """Where each name is used first and last: {name: (first, last)}, as places in `code`."""
    ranges = {}
    for at, ins in enumerate(code):
        for name in names_in(ins):
            first = ranges[name][0] if name in ranges else at
            ranges[name] = first, at
    return ranges


def find_loops(code):
    """Each jump back, as (place of the label, place of the JMP), in the order of the JMPs."""
    labels, loops = {}, []
    for at, ins in enumerate(code):
        if ins[0] == "label":
            labels[ins[1]] = at
        elif ins[0] == "JMP" and ins[1] in labels:
            loops.append((labels[ins[1]], at))
    return loops


def stretch(ranges, loops):
    """The ranges, longer where a loop needs it.

    A name that was there before the loop, and is last used inside, lives to the loop's end.
    """
    longer = dict(ranges)
    for start, end in loops:
        for name, (first, last) in longer.items():
            if first < start <= last <= end:
                longer[name] = first, end
    return longer


def victim(names, ranges):
    """The name whose last use comes latest."""
    return max(names, key=lambda name: ranges[name][1])


def free_register(alive, places):
    """The first register in FREE that none of the names in `alive` has, or None."""
    taken = [places[name] for name in alive]
    for register in FREE:
        if register not in taken:
            return register
    return None


def allocate(ranges):
    """Where each name lives: {name: "r3"} or {name: 0} for slot 0, 1, 2, ...

    Take the names in the order in which they start. If no register is free, the victim
    among those alive (the new one too) goes to the next slot.
    """
    places, alive, slots = {}, [], 0
    for name in sorted(ranges, key=lambda name: ranges[name][0]):
        alive = [other for other in alive if ranges[other][1] > ranges[name][0]]
        places[name] = free_register(alive, places)
        alive.append(name)
        if places[name] is None:
            loser = victim(alive, ranges)
            alive.remove(loser)
            places[name], places[loser] = places[loser], slots
            slots += 1
    return places


def rewrite(ins, places):
    """The instruction with real registers, as a list: perhaps with GETs before and a PUT after.

    A name in a slot is read into r6 (field a) or r7 (field b), and written from r6 (field d).
    """
    if ins[0] == "label":
        return [ins]
    before, after, words = [], [], [ins[0]]
    for field, word in zip(FIELDS[ins[0]], ins[1:]):
        place = word if field == "imm" else places[word]
        if field != "imm" and isinstance(place, int):
            scratch = "r7" if field == "b" else "r6"
            if field == "d":
                after = [("PUT", scratch, place)]
            else:
                before.append(("GET", scratch, place))
            place = scratch
        words.append(place)
    return before + [tuple(words)] + after


def to_text(code):
    """Given: the code as text for the assembler."""
    return "\n".join(f"{ins[1]}:" if ins[0] == "label" else
                     f"    {ins[0]} {', '.join(str(word) for word in ins[1:])}" for ins in code)
