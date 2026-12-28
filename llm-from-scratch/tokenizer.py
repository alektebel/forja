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
    # TODO: stage 1: Text becomes numbers
    raise NotImplementedError("text_to_ids")


def count_pairs(ids: List[int]) -> Dict[Pair, int]:
    """How often each pair of neighbours appears: {(left, right): count}."""
    # TODO: stage 2: Count neighbours
    raise NotImplementedError("count_pairs")


def best_pair(counts: Dict[Pair, int]) -> Optional[Pair]:
    """The most frequent pair; the smallest pair on a tie; None if there are none."""
    # TODO: stage 3: Choose the pair to merge
    raise NotImplementedError("best_pair")


def merge(ids: List[int], pair: Pair, new_id: int) -> List[int]:
    """A copy of `ids` where each `pair`, found left to right, becomes `new_id`."""
    # TODO: stage 4: Merge one pair
    raise NotImplementedError("merge")


def train_bpe(text: str, num_merges: int) -> Dict[Pair, int]:
    """Learn up to `num_merges` merges: {pair: new_id}, with ids from 256 up.

    Stops early when no pairs are left.
    """
    # TODO: stage 5: Learn a vocabulary
    raise NotImplementedError("train_bpe")


def encode(text: str, merges: Dict[Pair, int]) -> List[int]:
    """Tokenize `text`: keep applying the known merge with the lowest id."""
    # TODO: stage 6: Tokenize new text
    raise NotImplementedError("encode")


def expand(token: int, merges: Dict[Pair, int]) -> bytes:
    """The bytes one token stands for."""
    # TODO: stage 7: Open one token
    raise NotImplementedError("expand")


def decode(ids: List[int], merges: Dict[Pair, int]) -> str:
    """The text of `ids`. Bytes that are not valid UTF-8 become U+FFFD."""
    # TODO: stage 8: Numbers become text
    raise NotImplementedError("decode")


if __name__ == "__main__":
    import corpus
    merges = train_bpe(corpus.TRAIN_TEXT, 64)
    ids = encode(corpus.VAL_TEXT, merges)
    print(f"{len(merges)} merges; {len(corpus.VAL_TEXT)} bytes -> {len(ids)} tokens")
    print("round trip exact:", decode(ids, merges) == corpus.VAL_TEXT)
