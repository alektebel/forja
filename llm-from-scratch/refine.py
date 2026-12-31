"""
From the web to a text: the whole pipeline, and an honest way to compare two of them.

DESIGN DECISION — how do you know that a filter is good?
  You could read a few pages and be content.
  CHOSEN: train. The same model, the same number of steps, only the data is different. Then look
  at the loss on text that was in neither of them.
"""

from clean import tidy
from copies import clean_split, drop_copies
from engine import Config, init_params
from judge import best, features, grade
from train import evaluate, train


def refine(pages, weights, share, test):
    """One text from many pages: tidy, without copies, best `share`, without the test lines."""
    # TODO: stage 70: From the web to a text
    raise NotImplementedError("refine")


def try_out(ids, test, cfg, steps=200, seeds=(0, 1)):
    """The mean loss on `test` of models that learned from `ids`, one for each seed.

    The seed decides the first weights and the order of the text.
    """
    # TODO: stage 71: Did it help?
    raise NotImplementedError("try_out")


if __name__ == "__main__":
    import corpus
    import web
    from judge import study
    from tokenizer import encode, train_bpe
    merges = train_bpe(corpus.TRAIN_TEXT, 64)
    test, found = encode(corpus.VAL_TEXT, merges), web.pages()
    texts = {"everything": "\n".join(page.text for page in found[::4]),
             "tidy": "\n".join(tidy(page.text) for page in found if tidy(page.text)),
             "refined": refine(found, study(web.GRADED), 0.5, corpus.VAL_TEXT.splitlines())}
    for name, text in texts.items():
        ids = encode(text, merges)
        print(f"{name:<11}{len(ids):>8} tokens   loss {try_out(ids, test, Config(vocab=320)):.3f}")
