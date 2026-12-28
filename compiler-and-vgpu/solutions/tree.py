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
    if node[0] in ("num", "var", "tid"):
        return node
    kind, *parts = node[0], *(lower(part) for part in node[1:])
    if kind == ">":
        return "<", parts[1], parts[0]
    if kind == "<=":
        return "==", ("<", parts[1], parts[0]), ("num", 0)
    if kind == ">=":
        return "==", ("<", *parts), ("num", 0)
    if kind == "!=":
        return "==", ("==", *parts), ("num", 0)
    return kind, *parts


def fold(node):
    """The same expression, with everything worked out that needs no variables.

    A division by zero stays in the tree: it must fail when the program runs, not before.
    """
    if node[0] in ("num", "var", "tid"):
        return node
    kind, *parts = node[0], *(fold(part) for part in node[1:])
    if kind in OPS and parts[0][0] == parts[1][0] == "num":
        left, right = parts[0][1], parts[1][1]
        if right != 0 or kind not in ("/", "%"):
            return "num", alu(OPS[kind], left, right)
    return kind, *parts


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
