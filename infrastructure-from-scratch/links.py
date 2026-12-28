"""
Short links: a long address goes in, a short code comes out.

The program starts here, with everything in one dict on one machine.
"""

from world import Link

LETTERS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(number):
    """Write `number` (0 or more) in base 62, with the digits in LETTERS."""
    # TODO: stage 1: A short name for a number
    raise NotImplementedError("encode")


class Shortener:
    def __init__(self, count=999):
        self.links = {}         # code -> Link
        self.count = count      # the last number used

    def next_code(self):
        """Count up until the code for the number is not in self.links. Return that code."""
        # TODO: stage 2: The next free code
        raise NotImplementedError("Shortener.next_code")

    def create(self, url, now, code=None, seconds=None):
        """Store a Link and return its code. ValueError if `code` was ever used.

        No `code`: use the next free one. `seconds` is how long it lives (None: for ever).
        """
        # TODO: stage 3: Create a link
        raise NotImplementedError("Shortener.create")


def respond(link, now):
    """The answer to a visit: (302, url), or (404, None), or (410, None) once it expired."""
    # TODO: stage 4: Answer a visit
    raise NotImplementedError("respond")
