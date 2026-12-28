"""
The lowest layer: frames on one wire, and the question who has which address.

DESIGN DECISION: how do two layers with different addresses find each other?
  A big table for all computers would be wrong after a day.
  CHOSEN: ask everybody on the wire, as real networks do. Only the owner answers.
"""

from world import Arp, Frame, ip_bytes, ip_text, mac_bytes, mac_text


def write_frame(frame):
    """to (6 bytes), sender (6), kind (2), data. Filled up with zeros to 60 bytes."""
    # TODO: stage 1: Bytes on a wire
    raise NotImplementedError("write_frame")


def read_frame(data):
    """The Frame in these bytes, or None if there are too few. The zeros at the end stay."""
    # TODO: stage 2: What did arrive?
    raise NotImplementedError("read_frame")


ARP_HEAD = bytes([0, 1, 8, 0, 6, 4])        # Ethernet, IPv4, and the lengths of their addresses


def write_arp(arp):
    """ARP_HEAD, kind (2 bytes), then mac, ip, to_mac, to_ip."""
    # TODO: stage 3: Who has 10.0.1.1?
    raise NotImplementedError("write_arp")


def read_arp(data):
    """The Arp in these bytes, or None if they are too few or begin with something else."""
    # TODO: stage 4: Read the question
    raise NotImplementedError("read_arp")
