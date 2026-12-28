"""
The lexer: from characters to tokens, the words of a program.

A token is (kind, text, line). The kinds are "number", "name", "key", "symbol" and "end".
"""

from isa import CompileError

KEYWORDS = ("if", "else", "while", "mem", "tid")
SYMBOLS = ("==", "!=", "<=", ">=", "<", ">", "=", "+", "-", "*", "/", "%", "(", ")", "[", "]", "{", "}", ";")


def skip(text, at):
    """The first place from `at` on that is not blank and not in a comment (// to the line's end)."""
    while at < len(text):
        if text[at].isspace():
            at += 1
        elif text.startswith("//", at):
            while at < len(text) and text[at] != "\n":
                at += 1
        else:
            break
    return at


def read_word(text, at):
    """The letters, digits and _ that begin at `at`, up to the first other character."""
    end = at
    while end < len(text) and (text[end].isalnum() or text[end] == "_"):
        end += 1
    return text[at:end]


def next_token(text, at, line):
    """The token that begins at `at`: (kind, text, line)."""
    word = read_word(text, at)
    if word:
        if word.isdecimal():
            return "number", word, line
        if word[0].isdigit():
            raise CompileError(line, f"{word} is not a number or a name")
        return "key" if word in KEYWORDS else "name", word, line
    for symbol in SYMBOLS:
        if text.startswith(symbol, at):
            return "symbol", symbol, line
    raise CompileError(line, f"what is {text[at]!r}?")


def tokens(text):
    """All tokens of the program, and ("end", "", line) after the last."""
    found, at = [], skip(text, 0)
    while at < len(text):
        token = next_token(text, at, text.count("\n", 0, at) + 1)
        found.append(token)
        at = skip(text, at + len(token[1]))
    return found + [("end", "", text.count("\n") + 1)]
