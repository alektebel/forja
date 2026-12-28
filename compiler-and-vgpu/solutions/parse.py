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
        if self.kind() == "number":
            return "num", int(self.next())
        if self.kind() == "name":
            return "var", self.next()
        if self.peek() == "tid":
            self.next()
            return ("tid",)
        if self.peek() == "mem":
            return self.memory()
        self.expect("(")
        inside = self.expression()
        self.expect(")")
        return inside

    def memory(self):
        """Given: mem[address], as ("mem", address)."""
        self.expect("mem")
        self.expect("[")
        address = self.expression()
        self.expect("]")
        return "mem", address

    def unary(self):
        """A primary, perhaps with minus signs before it. -x becomes 0 - x."""
        if self.peek() == "-":
            self.next()
            return "-", ("num", 0), self.unary()
        return self.primary()

    def binary(self, level):
        """Parts joined by the operators of LEVELS[level], from left to right.

        The parts come from the next level, and after the last level from unary.
        """
        if level == len(LEVELS):
            return self.unary()
        left = self.binary(level + 1)
        while self.peek() in LEVELS[level]:
            op = self.next()
            left = op, left, self.binary(level + 1)
        return left

    def expression(self):
        return self.binary(0)

    def assignment(self):
        """name = expression;  or  mem[address] = expression;"""
        if self.kind() == "name":
            kind, target = "set", self.next()
        else:
            kind, target = "store", self.memory()[1]
        self.expect("=")
        value = self.expression()
        self.expect(";")
        return kind, target, value

    def block(self):
        """{ statements }, as a list."""
        self.expect("{")
        found = []
        while self.peek() != "}":
            if self.kind() == "end":
                raise self.error("a { is never closed")
            found.append(self.statement())
        self.expect("}")
        return found

    def if_(self):
        """if (condition) { } and perhaps else { } or else if. Without else, the last list is empty."""
        self.expect("if")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        then, other = self.block(), []
        if self.peek() == "else":
            self.next()
            other = [self.if_()] if self.peek() == "if" else self.block()
        return "if", condition, then, other

    def while_(self):
        """while (condition) { }"""
        self.expect("while")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        return "while", condition, self.block()

    def statement(self):
        """Given: one statement of any kind."""
        if self.peek() == "if":
            return self.if_()
        if self.peek() == "while":
            return self.while_()
        return self.assignment()


def parse(text):
    """The whole program: a list of statements, up to the end of the text."""
    parser, found = Parser(text), []
    while parser.kind() != "end":
        found.append(parser.statement())
    return found
