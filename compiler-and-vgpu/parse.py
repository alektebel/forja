"""
The parser: from a row of tokens to a tree.

Expressions                         Statements
    ("num", 5)                          ("set", "x", expression)
    ("var", "x")                        ("store", address, expression)
    ("tid",)                            ("if", condition, [statements], [statements])
    ("mem", address)                    ("while", condition, [statements])
    ("+", left, right)

DESIGN DECISION: who decides that * comes before +?
  A tool can make a parser from a list of rules.
  CHOSEN: write one function for each kind of thing, and let them call each other. The
  order of the calls is the order of the operators.
"""

from isa import CompileError
from lexer import tokens

LEVELS = (("==", "!="), ("<", ">", "<=", ">="), ("+", "-"), ("*", "/", "%"))    # the last binds most


class Parser:
    def __init__(self, text):
        self.tokens, self.at = tokens(text), 0

    def kind(self):
        return self.tokens[self.at][0]

    def peek(self):
        """The text of the next token. It stays where it is."""
        return self.tokens[self.at][1]

    def next(self):
        """The text of the next token, and go past it."""
        text = self.peek()
        self.at = min(self.at + 1, len(self.tokens) - 1)
        return text

    def error(self, message):
        return CompileError(self.tokens[self.at][2], message)

    def expect(self, text):
        """Go past the next token, which must be `text`."""
        if self.peek() != text:
            raise self.error(f"expected {text!r}, found {self.peek() or 'the end'!r}")
        self.next()

    def primary(self):
        """A number, a variable, tid, mem[...] or an expression in ( )."""
        # TODO: stage 23: The smallest parts
        raise NotImplementedError("Parser.primary")

    def memory(self):
        """Given: mem[address], as ("mem", address)."""
        self.expect("mem")
        self.expect("[")
        address = self.expression()
        self.expect("]")
        return "mem", address

    def unary(self):
        """A primary, perhaps with minus signs before it. -x becomes 0 - x."""
        # TODO: stage 24: Minus one
        raise NotImplementedError("Parser.unary")

    def binary(self, level):
        """Parts joined by the operators of LEVELS[level], from left to right.

        The parts come from the next level, and after the last level from unary.
        """
        # TODO: stage 25: Times before plus
        raise NotImplementedError("Parser.binary")

    def expression(self):
        return self.binary(0)

    def assignment(self):
        """name = expression;  or  mem[address] = expression;"""
        # TODO: stage 26: Say it, and store it
        raise NotImplementedError("Parser.assignment")

    def block(self):
        """{ statements }, as a list."""
        # TODO: stage 27: A list in braces
        raise NotImplementedError("Parser.block")

    def if_(self):
        """if (condition) { } and perhaps else { } or else if. Without else, the last list is empty."""
        # TODO: stage 28: If and else
        raise NotImplementedError("Parser.if_")

    def while_(self):
        """while (condition) { }"""
        # TODO: stage 29: While
        raise NotImplementedError("Parser.while_")

    def statement(self):
        """Given: one statement of any kind."""
        if self.peek() == "if":
            return self.if_()
        if self.peek() == "while":
            return self.while_()
        return self.assignment()


def parse(text):
    """The whole program: a list of statements, up to the end of the text."""
    # TODO: stage 30: The whole program
    raise NotImplementedError("parse")
