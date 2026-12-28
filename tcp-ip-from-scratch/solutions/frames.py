"""
The lowest layer: frames on one wire, and the question who has which address.

DESIGN DECISION: how do two layers with different addresses find each other?
  A big table for all computers would be wrong after a day.
  CHOSEN: ask everybody on the wire, as real networks do. Only the owner answers.
"""

from world import Arp, Frame, ip_bytes, ip_text, mac_bytes, mac_text


def write_frame(frame):
    """to (6 bytes), sender (6), kind (2), data. Filled up with zeros to 60 bytes."""
    head = mac_bytes(frame.to) + mac_bytes(frame.sender) + frame.kind.to_bytes(2, "big")
    return (head + frame.data).ljust(60, b"\0")


def read_frame(data):
    """The Frame in these bytes, or None if there are too few. The zeros at the end stay."""
    if len(data) < 14:
        return None
    return Frame(mac_text(data[:6]), mac_text(data[6:12]), int.from_bytes(data[12:14], "big"), data[14:])


ARP_HEAD = bytes([0, 1, 8, 0, 6, 4])        # Ethernet, IPv4, and the lengths of their addresses


def write_arp(arp):
    """ARP_HEAD, kind (2 bytes), then mac, ip, to_mac, to_ip."""
    return (ARP_HEAD + arp.kind.to_bytes(2, "big") + mac_bytes(arp.mac) + ip_bytes(arp.ip)
            + mac_bytes(arp.to_mac) + ip_bytes(arp.to_ip))


def read_arp(data):
    """The Arp in these bytes, or None if they are too few or begin with something else."""
    if len(data) < 28 or data[:6] != ARP_HEAD:
        return None
    return Arp(int.from_bytes(data[6:8], "big"), mac_text(data[8:14]), ip_text(data[14:18]),
               mac_text(data[18:24]), ip_text(data[24:28]))
