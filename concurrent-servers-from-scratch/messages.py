"""
The language of Redis, called RESP: a command goes in, and an answer comes out.

DESIGN DECISION: what does a function return if the message is not complete yet?
  A network gives you pieces, cut anywhere. CHOSEN: None means "not yet", and nothing is used up.
  A mistake is something else: more bytes will never repair it, so it raises ValueError.
"""

LINE = 64_000               # no line is longer than this
WORD = 1_000_000            # and no word
WORDS = 1000                # a command does not have more words
DIGITS = 18                 # and a number not more digits


def take_line(data):
    """(the first line without its end, the rest), or None if its end has not come yet."""
    # TODO: stage 1: Is the line complete?
    raise NotImplementedError("take_line")


def read_number(text):
    """The number in these bytes. Only digits, at most DIGITS of them, perhaps with a minus before them."""
    # TODO: stage 2: Only digits
    raise NotImplementedError("read_number")


def take_word(data):
    """(word, the rest) for b"$3\\r\\nGET\\r\\n...", or None if it is not complete."""
    # TODO: stage 3: A word with its length
    raise NotImplementedError("take_word")


def take_command(data):
    """(list of words, the rest), or None if it is not complete."""
    # TODO: stage 4: A whole command
    raise NotImplementedError("take_command")


def write_word(word):
    """The bytes for a word, or for None: there is nothing."""
    # TODO: stage 5: A word as an answer
    raise NotImplementedError("write_word")


def write_reply(value):
    """The bytes for an answer: text like OK, a number, an error, or a word."""
    # TODO: stage 6: Five kinds of answers
    raise NotImplementedError("write_reply")
