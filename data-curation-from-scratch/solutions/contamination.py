"""Benchmark contamination: training text that contains an evaluation item.

A model that saw the test question during training scores well for the wrong
reason. The usual screen flags any training document sharing a long word
n-gram with an evaluation item (GPT-3 used 13-grams; this course uses 8).

DESIGN DECISION — why does a short document produce no n-grams?
A text shorter than n words cannot contain an n-word overlap. Padding it into
one "short shingle", as shingles() does, would flag every short training
document that shares a few common words with a question.
"""

from normalize import normalize


def ngrams(text, n=8):
    """The set of n-word tuples of the normalized text. Fewer than n words: empty."""
    words = normalize(text).split()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def contaminated(train, evals, n=8):
    """{train_id: sorted eval ids it shares an n-gram with}, flagged docs only."""
    index = {}
    for eval_id, text in evals:
        for gram in ngrams(text, n):
            index.setdefault(gram, set()).add(eval_id)
    out = {}
    for train_id, text in train:
        hits = set()
        for gram in ngrams(text, n):
            hits |= index.get(gram, set())
        if hits:
            out[train_id] = sorted(hits)
    return out
