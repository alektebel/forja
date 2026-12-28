"""
Numbers as a machine sees them: 32 bits, and no more.
"""

from isa import CODES, FIELDS, LAYOUT, NAMES, Fault, Ins


def wrap(number):
    """What is left of a number in 32 bits: from -2**31 to 2**31 - 1."""
    # TODO: stage 1: Only 32 bits
    raise NotImplementedError("wrap")


def divide(a, b):
    """a / b without the part after the point: 7 / 2 is 3, and -7 / 2 is -3."""
    # TODO: stage 2: Divide like a machine
    raise NotImplementedError("divide")


def put(word, value, low, bits):
    """`word` with `value` written into the field of `bits` bits that begins at bit `low`.

    The field is still empty. A negative value is stored as value + 2**bits.
    """
    # TODO: stage 3: Write a field
    raise NotImplementedError("put")


def take(word, low, bits, signed=False):
    """The value in a field. If `signed`, the upper half of the values means negative numbers."""
    # TODO: stage 4: Read a field
    raise NotImplementedError("take")


def encode(ins):
    """An instruction as one 32-bit number."""
    # TODO: stage 5: An instruction is a number
    raise NotImplementedError("encode")


def decode(word):
    """The instruction in a word. Fault if there is no operation with that number."""
    # TODO: stage 6: And back again
    raise NotImplementedError("decode")
