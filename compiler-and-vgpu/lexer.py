"""
The lexer: from characters to tokens, the words of a program.

A token is (kind, text, line). The kinds are "number", "name", "key", "symbol" and "end".
"""

from isa import CompileError

KEYWORDS = ("if", "else", "while", "mem", "tid")
SYMBOLS = ("==", "!=", "<=", ">=", "<", ">", "=", "+", "-", "*", "/", "%", "(", ")", "[", "]", "{", "}", ";")


def skip(text, at):
    """The first place from `at` on that is not blank and not in a comment (// to the line's end)."""
    # TODO: stage 20: What does not matter
    raise NotImplementedError("skip")


def read_word(text, at):
    """The letters, digits and _ that begin at `at`, up to the first other character."""
    end = at
    while end < len(text) and (text[end].isalnum() or text[end] == "_"):
        end += 1
    return text[at:end]


def next_token(text, at, line):
    """The token that begins at `at`: (kind, text, line)."""
    # TODO: stage 21: The next word
    raise NotImplementedError("next_token")


def tokens(text):
    """All tokens of the program, and ("end", "", line) after the last."""
    # TODO: stage 22: All of them
    raise NotImplementedError("tokens")
