"""Verify synthetic reasoning traces before they enter the training set.

A generator model writes worked solutions; many contain a wrong step that
still reaches a plausible answer. Training on them teaches the error. A
verifier recomputes every step and keeps only traces where all of them hold.

DESIGN DECISION — no eval().
The traces are model output, i.e. untrusted text. eval("__import__('os')...")
runs whatever it is given. evaluate() parses + - * / and parentheses itself
and refuses everything else.
"""

from fractions import Fraction

from normalize import normalize

TOKENS = "+-*/()"


def _tokens(expr):
    out, i = [], 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            out.append(int(expr[i:j]))
            i = j
        elif ch in TOKENS:
            out.append(ch)
            i += 1
        else:
            raise ValueError("unexpected character %r" % ch)
    return out


def evaluate(expr):
    """The exact value of an arithmetic expression, as a Fraction.

    Grammar: integers, + - * /, unary minus, parentheses; * and / bind tighter
    than + and -, all left-associative. Raises ValueError on anything else,
    including division by zero and an empty expression.
    """
    raise NotImplementedError("stage 26")


def check_step(step):
    """True when "lhs = rhs" holds exactly. ValueError unless there is one "="."""
    raise NotImplementedError("stage 27")


def verify_trace(trace):
    """(True, None) or (False, reason) for {"steps": [...], "answer": str}.

    Reasons, checked in this order: "no-steps"; "malformed" when a step cannot
    be parsed; "wrong-step" when a step does not hold; "wrong-answer" when the
    answer is not the value of the last step's right-hand side.
    """
    raise NotImplementedError("stage 28")


def run_batch(traces, eval_questions):
    """Filter a batch: {"accepted": [ids], "rejected": {id: reason}, "rate": Fraction}.

    traces is a sequence of dicts with "id", "question", "steps", "answer". A
    trace whose normalized question equals a normalized eval question is
    rejected as "contaminated" before it is verified. rate is the rejected
    fraction (0 for an empty batch).
    """
    raise NotImplementedError("stage 29")
