"""A pretend language model that answers only from its prompt. (Given, not an exercise.)

No model can be downloaded here, and a real one would make every number change from run to
run. FakeLLM is deterministic and behaves like a small, careful model:

  * it reads the sources in the prompt: lines that start with "[source id] ", in order;
  * it reads at most `window` of them (the rest of a long prompt is not really read);
  * it answers with the one sentence of those sources that shares the most content words
    with the question (a word counts by its first four letters: "refund" meets "refunds"),
    and cites that source;
  * if no sentence shares at least `min_overlap` content words, it says "I don't know."

So it can fail in the ways a real model fails: the answer was in a source it did not read,
or another sentence looked more like the question than the right one did.

    llm = FakeLLM()
    llm("[a#0] Shops open at 9 am. Parking is free.\\nQuestion: When do shops open?")
    -> {"text": "Shops open at 9 am.", "cites": ["a#0"]}
"""

import re

_WORD = re.compile(r"[a-z0-9]+")
_STOP = {"a", "an", "and", "are", "at", "be", "by", "can", "do", "does", "for", "from", "how", "i", "in",
         "is", "it", "many", "much", "my", "of", "on", "or", "should", "the", "there", "to", "was", "what",
         "when", "where", "which", "who", "with", "you", "your", "must", "long", "until", "get", "any"}


def _content(text):
    return {w for w in _WORD.findall(text.lower()) if w not in _STOP}


def _stems(text):
    return {w[:4] for w in _content(text)}


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


class FakeLLM:
    def __init__(self, window=3, min_overlap=2):
        self.window, self.min_overlap, self.calls = window, min_overlap, 0

    def __call__(self, prompt):
        self.calls += 1
        sources, question = [], ""
        for line in prompt.splitlines():
            found = re.match(r"\[([^\]]+)\] (.*)", line)
            if found:
                sources.append((found.group(1), found.group(2)))
            elif line.startswith("Question: "):
                question = line[len("Question: "):]
        asked = _stems(question)
        best, best_overlap = None, self.min_overlap - 1
        for source_id, text in sources[:self.window]:
            for sentence in _sentences(text):
                overlap = len(asked & _stems(sentence))
                if overlap > best_overlap:
                    best, best_overlap = (sentence, source_id), overlap
        if best is None:
            return {"text": "I don't know.", "cites": []}
        return {"text": best[0], "cites": [best[1]]}
