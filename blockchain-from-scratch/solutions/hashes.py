"""
Fingerprints: one short text that stands for any amount of data.
"""

from hashlib import sha256


def encode(value):
    """A value as bytes. Other texts, or the same texts in other lists, give other bytes.

    A list or tuple: b"L", the length of its contents in 4 bytes, then the contents.
    Anything else: b"V", the length of its text in 4 bytes, then the text. So 7 and "7" are the same.
    """
    if isinstance(value, (list, tuple)):
        mark, body = b"L", b"".join(encode(part) for part in value)
    else:
        mark, body = b"V", str(value).encode()
    return mark + len(body).to_bytes(4, "big") + body


def digest(value):
    """The fingerprint of a value: SHA-256 of its bytes, as 64 hex digits."""
    return sha256(encode(value)).hexdigest()


def level_up(ids):
    """One row of the tree above `ids`: the digest of each pair [left, right].

    If the last one has no partner, it goes up as it is.
    """
    row = [digest([left, right]) for left, right in zip(ids[::2], ids[1::2])]
    return row + ids[-1:] if len(ids) % 2 else row


def merkle_root(ids):
    """The one fingerprint at the top of the tree."""
    while len(ids) > 1:
        ids = level_up(ids)
    return ids[0]


def proof(ids, index):
    """The partners that you need to get from ids[index] to the root, from the bottom up.

    Each is (side, id). The side is "left" or "right": where the partner stands.
    """
    partners = []
    while len(ids) > 1:
        partner = index ^ 1
        if partner < len(ids):
            partners.append(("left" if partner < index else "right", ids[partner]))
        ids, index = level_up(ids), index // 2
    return partners


def check_proof(id, partners, root):
    """Whether these partners lead from `id` to `root`."""
    for side, partner in partners:
        id = digest([partner, id] if side == "left" else [id, partner])
    return id == root
