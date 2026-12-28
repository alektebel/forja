"""
Short links: a long address goes in, a short code comes out.

The program starts here, with everything in one dict on one machine.
"""

from world import Link

LETTERS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(number):
    """Write `number` (0 or more) in base 62, with the digits in LETTERS."""
    text = LETTERS[number % 62]
    while number >= 62:
        number //= 62
        text = LETTERS[number % 62] + text
    return text


class Shortener:
    def __init__(self, count=999):
        self.links = {}         # code -> Link
        self.count = count      # the last number used

    def next_code(self):
        """Count up until the code for the number is not in self.links. Return that code."""
        while True:
            self.count += 1
            code = encode(self.count)
            if code not in self.links:
                return code

    def create(self, url, now, code=None, seconds=None):
        """Store a Link and return its code. ValueError if `code` was ever used.

        No `code`: use the next free one. `seconds` is how long it lives (None: for ever).
        """
        if code is None:
            code = self.next_code()
        elif code in self.links:
            raise ValueError(f"{code} is taken")
        self.links[code] = Link(url, None if seconds is None else now + seconds)
        return code


def respond(link, now):
    """The answer to a visit: (302, url), or (404, None), or (410, None) once it expired."""
    if link is None:
        return 404, None
    if link.expires is not None and now >= link.expires:
        return 410, None
    return 302, link.url
