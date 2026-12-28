"""
Fingerprints: one short text that stands for any amount of data.
"""

from hashlib import sha256


def encode(value):
    """A value as bytes. Other texts, or the same texts in other lists, give other bytes.

    A list or tuple: b"L", the length of its contents in 4 bytes, then the contents.
    Anything else: b"V", the length of its text in 4 bytes, then the text. So 7 and "7" are the same.
    """
    # TODO: stage 1: The same bytes for all
    raise NotImplementedError("encode")


def digest(value):
    """The fingerprint of a value: SHA-256 of its bytes, as 64 hex digits."""
    # TODO: stage 2: A fingerprint
    raise NotImplementedError("digest")


def level_up(ids):
    """One row of the tree above `ids`: the digest of each pair [left, right].

    If the last one has no partner, it goes up as it is.
    """
    # TODO: stage 3: Two become one
    raise NotImplementedError("level_up")


def merkle_root(ids):
    """The one fingerprint at the top of the tree."""
    # TODO: stage 4: Up to the top
    raise NotImplementedError("merkle_root")


def proof(ids, index):
    """The partners that you need to get from ids[index] to the root, from the bottom up.

    Each is (side, id). The side is "left" or "right": where the partner stands.
    """
    # TODO: stage 5: A short proof
    raise NotImplementedError("proof")


def check_proof(id, partners, root):
    """Whether these partners lead from `id` to `root`."""
    # TODO: stage 6: Believe nobody
    raise NotImplementedError("check_proof")
