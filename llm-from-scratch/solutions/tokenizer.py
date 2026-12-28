"""
Byte-pair encoding: turn text into numbers, and numbers back into text.

A model never sees letters. It sees ids from a vocabulary that this file learns.

DESIGN DECISION — start from characters or from bytes?
  Characters need an [UNK] token for anything unseen, and [UNK] cannot be undone.
  CHOSEN: bytes. All 256 are always in the vocabulary, so any string round-trips.

DESIGN DECISION — which merge goes first when encoding?
  Sweeping left to right merges whatever comes first in the text.
  CHOSEN: the lowest id first, because that is the order training learned them in.

DESIGN DECISION — what if two pairs are equally common?
  Leaving it to dict order makes the tokenizer depend on an accident.
  CHOSEN: the smallest pair wins.
"""

from typing import Dict, List, Optional, Tuple

Pair = Tuple[int, int]


def text_to_ids(text: str) -> List[int]:
    """The UTF-8 bytes of `text`, as a list of ints from 0 to 255."""
    return list(text.encode("utf-8"))


def count_pairs(ids: List[int]) -> Dict[Pair, int]:
    """How often each pair of neighbours appears: {(left, right): count}."""
    counts: Dict[Pair, int] = {}
    for pair in zip(ids, ids[1:]):
        counts[pair] = counts.get(pair, 0) + 1
    return counts


def best_pair(counts: Dict[Pair, int]) -> Optional[Pair]:
    """The most frequent pair; the smallest pair on a tie; None if there are none."""
    if not counts:
        return None
    return min(counts, key=lambda pair: (-counts[pair], pair))


def merge(ids: List[int], pair: Pair, new_id: int) -> List[int]:
    """A copy of `ids` where each `pair`, found left to right, becomes `new_id`."""
    out, i = [], 0
    while i < len(ids):
        if tuple(ids[i:i + 2]) == pair:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def train_bpe(text: str, num_merges: int) -> Dict[Pair, int]:
    """Learn up to `num_merges` merges: {pair: new_id}, with ids from 256 up.

    Stops early when no pairs are left.
    """
    ids = text_to_ids(text)
    merges: Dict[Pair, int] = {}
    for new_id in range(256, 256 + num_merges):
        pair = best_pair(count_pairs(ids))
        if pair is None:
            break
        ids = merge(ids, pair, new_id)
        merges[pair] = new_id
    return merges


def encode(text: str, merges: Dict[Pair, int]) -> List[int]:
    """Tokenize `text`: keep applying the known merge with the lowest id."""
    ids = text_to_ids(text)
    while True:
        known = [pair for pair in zip(ids, ids[1:]) if pair in merges]
        if not known:
            return ids
        pair = min(known, key=merges.get)
        ids = merge(ids, pair, merges[pair])


def expand(token: int, merges: Dict[Pair, int]) -> bytes:
    """The bytes one token stands for."""
    if token < 256:
        return bytes([token])
    for (left, right), new_id in merges.items():
        if new_id == token:
            return expand(left, merges) + expand(right, merges)
    raise ValueError(f"unknown token {token}")


def decode(ids: List[int], merges: Dict[Pair, int]) -> str:
    """The text of `ids`. Bytes that are not valid UTF-8 become U+FFFD."""
    return b"".join(expand(i, merges) for i in ids).decode("utf-8", errors="replace")


if __name__ == "__main__":
    import corpus
    merges = train_bpe(corpus.TRAIN_TEXT, 64)
    ids = encode(corpus.VAL_TEXT, merges)
    print(f"{len(merges)} merges; {len(corpus.VAL_TEXT)} bytes -> {len(ids)} tokens")
    print("round trip exact:", decode(ids, merges) == corpus.VAL_TEXT)
