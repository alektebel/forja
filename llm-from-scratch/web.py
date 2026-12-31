"""Provided, not an exercise: a very small web, as dirty as the real one.

`pages()` gives what a crawler found in three visits (dumps). Some pages tell the stories of
corpus.py. Around the stories there are menus and cookie notes, and beside those pages there are
lists, spam, chatter, code, and many copies.

    Page(dump, url, text)       text has lines

`GRADED` is a small sample that somebody read: (text, 1 if it is worth learning from, else 0).
"""

from collections import namedtuple
from random import Random

from corpus import COLOURS, NAMES, PLACES, TOYS, VAL_TEXT

Page = namedtuple("Page", "dump url text")

MENU = ("Home", "About us", "Log in", "Next page", "Share", "Top 10", "Contact")
NOTES = ("We use cookies to make this site better.", "Please enable JavaScript to see this page.",
         "Read our privacy policy before you go on.", "By reading this you accept our terms of use.")
FRIENDS = ("this story was told to us by the friends of the old park, who meet every week to read and "
           "to drink tea. if you like it, tell it to your own friends, to your family and to the "
           "people in your street, and come to see us one day. the door is always open, and there is "
           "tea for everybody who can tell a story that we have not heard before.")
TALK = ("lol", "haha", "omg", "who cares", "so boring", "whatever", "first comment", "nice pic")


def _story(rng):
    who, other = rng.choice(NAMES), rng.choice(NAMES)
    thing = f"the {rng.choice(COLOURS)} {rng.choice(TOYS)}"
    return f"{who} has {thing}. {other} is in the {rng.choice(PLACES)}. {who} still has {thing}."


def _stories(rng):
    return [_story(rng) for _ in range(rng.randint(3, 6))]


def _around(rng, lines):
    """The lines of a page, with a menu on top and notes below."""
    return rng.sample(MENU, rng.randint(1, 3)) + lines + rng.sample(NOTES, rng.randint(0, 2))


def _chatter(rng):
    say = lambda: rng.choice((
        f"{rng.choice(TALK)} {rng.choice(NAMES)} has the {rng.choice(TOYS)} {rng.choice(TALK)}.",
        f"{rng.choice(NAMES)} is in the {rng.choice(TOYS)} {rng.choice(TALK)}.",
        f"{rng.choice(TALK)} the {rng.choice(PLACES)} still has {rng.choice(NAMES)}."))
    return [" ".join(say() for _ in range(3)) for _ in range(rng.randint(3, 6))]


def _list(rng):
    return [f"the {rng.choice(COLOURS)} {rng.choice(TOYS)}" for _ in range(rng.randint(8, 16))]


def _spam(rng):
    thing = f"{rng.choice(COLOURS)} {rng.choice(TOYS)}"
    return [f"buy the best {thing} here today. " * rng.randint(4, 8) for _ in range(3)]


def _code(rng):
    return [f"function show(page) {{ return page + {rng.randint(1, 99)}; }}",
            "The function above shows the page. It is short. It is old. It works. Try it."]


KINDS = {"story": (_stories, 60), "talk": (_chatter, 70), "list": (_list, 40), "spam": (_spam, 40),
         "code": (_code, 15)}


def pages(seed=0):
    """What the crawler found, dump after dump."""
    rng, found = Random(seed), []
    old = []
    for dump in ("2024-10", "2024-18", "2024-26"):
        new = []
        for kind, (make, count) in KINDS.items():
            for i in range(count):
                lines = make(rng)
                if kind == "story" and i % 3 == 0:
                    lines.append(FRIENDS)
                new.append((f"{kind}{rng.randrange(10 ** 6)}.example", lines))
        test = VAL_TEXT.splitlines()
        new.append(("answers.example", rng.sample(test, 10)))
        copies = [(f"copy{rng.randrange(10 ** 6)}.example", lines) for _, lines in rng.choices(new, k=60)]
        everything = new + copies + rng.sample(old, len(old) // 3)
        rng.shuffle(everything)
        found += [Page(dump, url, "\n".join(_around(rng, lines))) for url, lines in everything]
        old += new
    return found


def _graded():
    rng = Random(1)
    made = [("\n".join(make(rng)), good) for make, good in ((_stories, 1), (_chatter, 0)) for _ in range(40)]
    rng.shuffle(made)
    return made


GRADED = _graded()


if __name__ == "__main__":
    found = pages()
    print(len(found), "pages,", sum(len(page.text) for page in found), "characters\n")
    for page in found[:4]:
        print(page.dump, page.url, page.text, sep="\n", end="\n\n")
