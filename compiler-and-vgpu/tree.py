"""
Work on the tree, before there are any instructions.

DESIGN DECISION: should the machine have an instruction for every comparison?
  Then the compiler would be simpler, and the machine bigger.
  CHOSEN: the machine only knows < and ==. The compiler can say the rest with these two.
"""

from bits import wrap
from cpu import alu

OPS = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD", "<": "LT", "==": "EQ"}


def lower(node):
    """The same expression without >, <=, >= and !=, in the whole tree."""
    # TODO: stage 31: Only two comparisons
    raise NotImplementedError("lower")


def fold(node):
    """The same expression, with everything worked out that needs no variables.

    A division by zero stays in the tree: it must fail when the program runs, not before.
    """
    # TODO: stage 32: Work it out now
    raise NotImplementedError("fold")


def cut(node):
    """Given: the same expression, with every number wrapped to 32 bits."""
    if node[0] == "num":
        return "num", wrap(node[1])
    return tuple(cut(part) if isinstance(part, tuple) else part for part in node)


def prepare(statements):
    """Given: cut, lower and fold every expression in a list of statements."""
    def one(kind, *parts):
        return (kind, *(prepare(p) if isinstance(p, list) else fold(lower(cut(p))) if isinstance(p, tuple) else p
                        for p in parts))
    return [one(*statement) for statement in statements]
