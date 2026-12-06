"""Heuristic quality filters, in the style of the Gopher rules.

A rule-based filter is cheap, explainable, and catches most boilerplate:
too-short pages, word salad, symbol-heavy markup, and pages that repeat the
same line. Every rejection names the rule, so you can count what each rule
removes.

DESIGN DECISION — Fractions, inclusive bounds.
Ratios are exact Fractions, so a document exactly at a threshold is decided
the same way on every machine. Bounds are inclusive: a mean word length of
exactly 3 or exactly 10 passes.
"""

from fractions import Fraction

MIN_WORDS = 50
MEAN_WORD_LENGTH = (3, 10)
MAX_SYMBOL_RATIO = Fraction(1, 10)
MAX_REPEATED_LINES = Fraction(3, 10)
REASONS = ("too-short", "word-length", "symbols", "repetition")


def word_stats(text):
    """{"words": n, "mean_word_length": Fraction, "symbol_ratio": Fraction}.

    Words are whitespace-separated tokens. Symbols are "#" characters plus
    "..." sequences, counted per word. With no words, both ratios are 0.
    """
    words = text.split()
    if not words:
        return {"words": 0, "mean_word_length": Fraction(0), "symbol_ratio": Fraction(0)}
    symbols = text.count("#") + text.count("...")
    return {"words": len(words),
            "mean_word_length": Fraction(sum(len(w) for w in words), len(words)),
            "symbol_ratio": Fraction(symbols, len(words))}


def repeated_line_fraction(text):
    """Fraction of non-empty stripped lines that repeat an earlier line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return Fraction(0)
    return Fraction(len(lines) - len(set(lines)), len(lines))


def quality_reasons(text):
    """Every rule the text breaks, in REASONS order. An empty list means keep."""
    stats = word_stats(text)
    reasons = []
    if stats["words"] < MIN_WORDS:
        reasons.append("too-short")
    low, high = MEAN_WORD_LENGTH
    if stats["words"] and not low <= stats["mean_word_length"] <= high:
        reasons.append("word-length")
    if stats["symbol_ratio"] > MAX_SYMBOL_RATIO:
        reasons.append("symbols")
    if repeated_line_fraction(text) > MAX_REPEATED_LINES:
        reasons.append("repetition")
    return reasons
