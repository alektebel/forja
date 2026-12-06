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
    toks = _tokens(expr)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def take():
        nonlocal pos
        pos += 1
        return toks[pos - 1]

    def atom():
        tok = peek()
        if tok == "-":
            take()
            return -atom()
        if tok == "(":
            take()
            value = expr_()
            if peek() != ")":
                raise ValueError("missing )")
            take()
            return value
        if isinstance(tok, int):
            take()
            return Fraction(tok)
        raise ValueError("expected a number, got %r" % (tok,))

    def term():
        value = atom()
        while peek() in ("*", "/"):
            op = take()
            right = atom()
            if op == "*":
                value *= right
            else:
                if right == 0:
                    raise ValueError("division by zero")
                value /= right
        return value

    def expr_():
        value = term()
        while peek() in ("+", "-"):
            op = take()
            right = term()
            value = value + right if op == "+" else value - right
        return value

    result = expr_()
    if pos != len(toks):
        raise ValueError("trailing %r" % (toks[pos],))
    return result


def check_step(step):
    """True when "lhs = rhs" holds exactly. ValueError unless there is one "="."""
    if step.count("=") != 1:
        raise ValueError("a step needs exactly one '=': %r" % step)
    lhs, rhs = step.split("=")
    return evaluate(lhs) == evaluate(rhs)


def verify_trace(trace):
    """(True, None) or (False, reason) for {"steps": [...], "answer": str}.

    Reasons, checked in this order: "no-steps"; "malformed" when a step cannot
    be parsed; "wrong-step" when a step does not hold; "wrong-answer" when the
    answer is not the value of the last step's right-hand side.
    """
    steps = trace.get("steps") or []
    if not steps:
        return False, "no-steps"
    for step in steps:
        try:
            ok = check_step(step)
        except ValueError:
            return False, "malformed"
        if not ok:
            return False, "wrong-step"
    try:
        answer = evaluate(trace["answer"])
    except ValueError:
        return False, "malformed"
    if answer != evaluate(steps[-1].split("=")[1]):
        return False, "wrong-answer"
    return True, None


def run_batch(traces, eval_questions):
    """Filter a batch: {"accepted": [ids], "rejected": {id: reason}, "rate": Fraction}.

    traces is a sequence of dicts with "id", "question", "steps", "answer". A
    trace whose normalized question equals a normalized eval question is
    rejected as "contaminated" before it is verified. rate is the rejected
    fraction (0 for an empty batch).
    """
    banned = {normalize(q) for q in eval_questions}
    accepted, rejected = [], {}
    for trace in traces:
        if normalize(trace["question"]) in banned:
            rejected[trace["id"]] = "contaminated"
            continue
        ok, reason = verify_trace(trace)
        if ok:
            accepted.append(trace["id"])
        else:
            rejected[trace["id"]] = reason
    rate = Fraction(len(rejected), len(traces)) if traces else Fraction(0)
    return {"accepted": accepted, "rejected": rejected, "rate": rate}
