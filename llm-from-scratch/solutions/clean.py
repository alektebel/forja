"""
Cleaning: a page from the web has a menu on top, notes below, and maybe nothing in between.

These rules look only at the form of a text. They cannot tell if it is true or worth reading.

DESIGN DECISION — throw away the line or the page?
  CHOSEN: both. A cookie note says nothing about the story beside it, so only the line goes.
  A page that is mostly a list is a list, so the page goes.
"""

NOTES = ("terms of use", "privacy policy", "cookie policy", "uses cookies", "use of cookies",
         "use cookies", "javascript")


def drop_lines(text):
    """The text without lines that belong to the website: fewer than 3 words, or one of NOTES."""
    return "\n".join(line for line in text.split("\n")
                     if len(line.split()) >= 3 and not any(note in line.lower() for note in NOTES))


def is_list(text):
    """True if at most 12% of the lines end a sentence, or at least 67% are shorter than 30."""
    lines = text.split("\n")
    ends = sum(line.rstrip().endswith((".", "!", "?")) for line in lines)
    short = sum(len(line) < 30 for line in lines)
    return ends / len(lines) <= 0.12 or short / len(lines) >= 0.67


def repeated_lines(text):
    """The share of the characters that are in lines which were there before."""
    seen, again, total = set(), 0, 0
    for line in text.split("\n"):
        total += len(line)
        if line in seen:
            again += len(line)
        seen.add(line)
    return again / max(1, total)


def repeated_words(text, n):
    """The share of the words that are in groups of n words which were there before.

    After a hit, go on behind the group: no word counts twice.
    """
    words, seen, again, i = text.split(), set(), 0, 0
    while i + n <= len(words):
        group = tuple(words[i:i + n])
        hit = group in seen
        seen.add(group)
        again += n * hit
        i += n if hit else 1
    return again / max(1, len(words))


def tidy(text):
    """The clean page, or None if nothing is worth keeping.

    Gone: pages with "{" or fewer than 5 sentences, lists, more than 10% repeated
    lines, more than 15% repeated groups of 5 words.
    """
    if "{" in text:
        return None
    text = drop_lines(text)
    if sum(text.count(end) for end in ".!?") < 5 or is_list(text):
        return None
    if repeated_lines(text) > 0.1 or repeated_words(text, 5) > 0.15:
        return None
    return text


if __name__ == "__main__":
    from web import pages
    found = pages()
    kept = [page for page in found if tidy(page.text)]
    print(f"{len(found)} pages, {len(kept)} left. One of them:\n\n{tidy(kept[0].text)}")
