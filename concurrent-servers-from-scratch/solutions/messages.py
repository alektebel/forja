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
    line, end, rest = data.partition(b"\r\n")
    if len(line) > LINE:
        raise ValueError("too long")
    return (line, rest) if end else None


def read_number(text):
    """The number in these bytes. Only digits, at most DIGITS of them, perhaps with a minus before them."""
    digits = text.removeprefix(b"-")
    if not digits.isdigit() or len(digits) > DIGITS:
        raise ValueError("not a number")
    return int(text)


def take_word(data):
    """(word, the rest) for b"$3\\r\\nGET\\r\\n...", or None if it is not complete."""
    if data and data[:1] != b"$":
        raise ValueError("a word begins with $")
    found = take_line(data)
    if found is None:
        return None
    size, rest = read_number(found[0][1:]), found[1]
    if not 0 <= size <= WORD:
        raise ValueError("wrong length")
    if len(rest) < size + 2:
        return None
    if rest[size:size + 2] != b"\r\n":
        raise ValueError("the word is longer than it said")
    return rest[:size], rest[size + 2:]


def take_command(data):
    """(list of words, the rest), or None if it is not complete."""
    found = take_line(data)
    if found is None:
        return None
    line, rest = found
    if not line.startswith(b"*"):
        return line.split(), rest
    count, words = read_number(line[1:]), []
    if count > WORDS:
        raise ValueError("too many words")
    for _ in range(count):
        found = take_word(rest)
        if found is None:
            return None
        word, rest = found
        words.append(word)
    return words, rest


def write_word(word):
    """The bytes for a word, or for None: there is nothing."""
    return b"$-1\r\n" if word is None else b"$%d\r\n%s\r\n" % (len(word), word)


def write_reply(value):
    """The bytes for an answer: text like OK, a number, an error, or a word."""
    if isinstance(value, str):
        return b"+%s\r\n" % value.encode()
    if isinstance(value, int):
        return b":%d\r\n" % value
    if isinstance(value, Exception):
        return b"-ERR %s\r\n" % str(value).encode()
    return write_word(value)
