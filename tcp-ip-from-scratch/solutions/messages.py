"""
What can be in a packet: a ping, or data for a program behind a port.
"""

import struct

from packets import checksum
from world import Datagram, Ping, UDP, ip_bytes


def write_ping(ping):
    """kind (1 byte), 0 (1), checksum of all (2), id (2), number (2), data."""
    whole = struct.pack(">BBHHH", ping.kind, 0, 0, ping.id, ping.number) + ping.data
    return whole[:2] + checksum(whole).to_bytes(2, "big") + whole[4:]


def read_ping(data):
    """The Ping in these bytes, or None if they are too few or the checksum is wrong."""
    if len(data) < 8 or checksum(data):
        return None
    kind, _, _, id, number = struct.unpack(">BBHHH", data[:8])
    return Ping(kind, id, number, data[8:])


def port_checksum(sender, to, protocol, data):
    """The checksum of data for a port. The addresses of the packet count too, so a wrong way is noticed."""
    return checksum(ip_bytes(sender) + ip_bytes(to) + struct.pack(">HH", protocol, len(data)) + data)


def write_datagram(sender, to, datagram):
    """from_port, to_port, length of all, checksum (2 bytes each), data. A checksum of 0 becomes 0xFFFF."""
    head = struct.pack(">HHH", datagram.from_port, datagram.to_port, 8 + len(datagram.data))
    total = port_checksum(sender, to, UDP, head + b"\0\0" + datagram.data) or 0xFFFF
    return head + total.to_bytes(2, "big") + datagram.data


def read_datagram(packet):
    """The Datagram in this packet, or None. A checksum of 0 means: the sender did not make one."""
    data = packet.data
    if len(data) < 8:
        return None
    from_port, to_port, length, total = struct.unpack(">HHHH", data[:8])
    if not 8 <= length <= len(data) or total and port_checksum(packet.sender, packet.to, UDP, data[:length]):
        return None
    return Datagram(from_port, to_port, data[8:length])
