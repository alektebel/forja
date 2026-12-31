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
    # TODO: stage 49: Not part of the page
    raise NotImplementedError("drop_lines")


def is_list(text):
    """True if at most 12% of the lines end a sentence, or at least 67% are shorter than 30."""
    # TODO: stage 50: A list is not a text
    raise NotImplementedError("is_list")


def repeated_lines(text):
    """The share of the characters that are in lines which were there before."""
    # TODO: stage 51: The same line again
    raise NotImplementedError("repeated_lines")


def repeated_words(text, n):
    """The share of the words that are in groups of n words which were there before.

    After a hit, go on behind the group: no word counts twice.
    """
    # TODO: stage 52: The same words again
    raise NotImplementedError("repeated_words")


def tidy(text):
    """The clean page, or None if nothing is worth keeping.

    Gone: pages with "{" or fewer than 5 sentences, lists, more than 10% repeated
    lines, more than 15% repeated groups of 5 words.
    """
    # TODO: stage 53: Keep it or not
    raise NotImplementedError("tidy")


if __name__ == "__main__":
    from web import pages
    found = pages()
    kept = [page for page in found if tidy(page.text)]
    print(f"{len(found)} pages, {len(kept)} left. One of them:\n\n{tidy(kept[0].text)}")
