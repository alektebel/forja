"""
Numbers as a machine sees them: 32 bits, and no more.
"""

from isa import CODES, FIELDS, LAYOUT, NAMES, Fault, Ins


def wrap(number):
    """What is left of a number in 32 bits: from -2**31 to 2**31 - 1."""
    return (number + 2 ** 31) % 2 ** 32 - 2 ** 31


def divide(a, b):
    """a / b without the part after the point: 7 / 2 is 3, and -7 / 2 is -3."""
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def put(word, value, low, bits):
    """`word` with `value` written into the field of `bits` bits that begins at bit `low`.

    The field is still empty. A negative value is stored as value + 2**bits.
    """
    return word | (value % 2 ** bits) << low


def take(word, low, bits, signed=False):
    """The value in a field. If `signed`, the upper half of the values means negative numbers."""
    value = (word >> low) % 2 ** bits
    if signed and value >= 2 ** (bits - 1):
        value -= 2 ** bits
    return value


def encode(ins):
    """An instruction as one 32-bit number."""
    word = put(0, CODES[ins.op], *LAYOUT["op"])
    for field in FIELDS[ins.op]:
        word = put(word, getattr(ins, field), *LAYOUT[field])
    return word


def decode(word):
    """The instruction in a word. Fault if there is no operation with that number."""
    code = take(word, *LAYOUT["op"])
    if code >= len(NAMES):
        raise Fault(f"{word:#010x} is not an instruction")
    op = NAMES[code]
    return Ins(op, **{f: take(word, *LAYOUT[f], signed=f == "imm") for f in FIELDS[op]})
