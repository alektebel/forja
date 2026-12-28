"""
The code generator: from a tree to instructions.

It makes a list of tuples: ("ADD", "%3", "x", "%2"), ("LI", "%1", 5), ("label", "L1").
Its registers are names, and it uses as many as it likes. Each variable has a register with
its own name. %1, %2, ... hold results on the way, and each of them is read only once.

DESIGN DECISION: when do we choose the real registers r0 to r7?
  Right here, we would have to think about two hard things at once.
  CHOSEN: later. First correct code with too many registers, then fewer registers.
"""

from isa import LARGEST, SMALLEST
from tree import OPS


class Generator:
    """Makes code for the CPU."""

    def __init__(self):
        self.code, self.used = [], 0

    def emit(self, *ins):
        self.code.append(ins)

    def new(self, start="%"):
        """A name that nobody has used yet: "%7", or "L7" with start="L"."""
        self.used += 1
        return f"{start}{self.used}"

    def constant(self, number):
        """Emit code that puts any 32-bit number into a new register. Returns its name.

        LI is enough for a small one. Others are high * 4096 + low.
        """
        # TODO: stage 33: Large numbers
        raise NotImplementedError("Generator.constant")

    def expression(self, node):
        """Emit code that works out `node`. Returns the name of the register with the result."""
        # TODO: stage 34: From tree to code
        raise NotImplementedError("Generator.expression")

    def assignment(self, kind, target, value):
        """Emit code for ("set", name, value) or ("store", address, value)."""
        # TODO: stage 35: Put it there
        raise NotImplementedError("Generator.assignment")

    def if_(self, condition, then, other):
        """Emit code that runs `then` if the condition is not 0, else `other`."""
        # TODO: stage 36: Jump over it
        raise NotImplementedError("Generator.if_")

    def while_(self, condition, body):
        """Emit code that repeats `body` as long as the condition is not 0."""
        # TODO: stage 37: Jump back
        raise NotImplementedError("Generator.while_")

    def statements(self, found):
        """Given: emit code for each statement of a list."""
        for kind, *parts in found:
            if kind == "if":
                self.if_(*parts)
            elif kind == "while":
                self.while_(*parts)
            else:
                self.assignment(kind, *parts)


def variables(node):
    """Given: the names of all variables in a tree, each once, in the order of the text."""
    found = []
    for part in node:
        if isinstance(part, (list, tuple)):
            found += [part[1]] if part and part[0] == "var" else variables(part)
    if node and node[0] == "set":
        found.append(node[1])
    return list(dict.fromkeys(found))


def generate(program, generator):
    """The code of a whole program: every variable starts at 0, then the statements, then HALT."""
    # TODO: stage 38: Begin and end
    raise NotImplementedError("generate")


def drop_moves(code):
    """Shorter code: ("ADD", "%3", ...), ("MOV", "x", "%3") becomes ("ADD", "x", ...)."""
    # TODO: stage 39: One instruction less
    raise NotImplementedError("drop_moves")
