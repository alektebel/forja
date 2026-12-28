"""One check per stage. Reading this file gives the answers away: try the stage first."""

import struct
from random import Random

from world import (ACK, ANSWER, ARP, ECHO, EVERYBODY, FIN, IP, MSS, NOBODY, PING, PSH, QUESTION, REPLY, RST, SYN, TCP,
                   TOO_OLD, UDP, Arp, Datagram, Frame, Packet, Ping, Route, Segment)

TOP = 2 ** 32
FLAGS = ((SYN, "SYN"), (FIN, "FIN"), (RST, "RST"), (PSH, "PSH"), (ACK, "ACK"))


# --- helpers, written without your code -------------------------------------------

def _short(x):
    if isinstance(x, Segment):
        names = "+".join(name for flag, name in FLAGS if x.flags & flag) or "no flags"
        return f"[{names} seq={x.seq} ack={x.ack} window={x.window} data={_short(x.data)}]"
    if isinstance(x, list) and len(x) < 5:
        return "[" + ", ".join(map(_short, x)) + "]"
    if isinstance(x, tuple) and hasattr(x, "_fields"):
        return type(x).__name__ + "(" + ", ".join(f"{k}={_short(v)}" for k, v in zip(x._fields, x)) + ")"
    if isinstance(x, (bytes, bytearray)) and len(x) > 24:
        return f"{bytes(x[:12])!r}... ({len(x)} bytes)"
    text = repr(x)
    return text if len(text) < 200 else text[:197] + "..."


def _ask(name, work, *args):
    """work(*args). If it stops with an error, that is explained with the input."""
    try:
        return work(*args)
    except NotImplementedError:
        raise
    except (ArithmeticError, LookupError, TypeError, ValueError, AttributeError, RecursionError, UnboundLocalError,
            StopIteration, RuntimeError, struct.error) as error:
        raise AssertionError(f"{name} stopped with {type(error).__name__}: {error}") from None


def _same(name, got, want, why=""):
    why = f". {why}" if why else ""
    if hasattr(want, "_fields") and isinstance(got, type(want)):
        for field, a, b in zip(want._fields, got, want):
            assert a == b and type(a) == type(b), f"{name}: {field} should be {_short(b)}; got {_short(a)}{why}"
    assert got == want and type(got) in (type(want), bytearray), f"{name} should be {_short(want)}; got {_short(got)}{why}"


def _bytes(name, got, want, parts):
    """Compare bytes, and say in which part they differ. parts: (name, first byte, end)."""
    assert isinstance(got, (bytes, bytearray)), f"{name} should be bytes; got {_short(got)}"
    for part, start, end in parts:
        a, b = got[start:end], want[start:end]
        assert a == b, f"{name}: bytes {start} to {min(end, len(want)) - 1} are {part}, and should be {_hex(b)}; got {_hex(a)}"
    assert got == want, f"{name} should have {len(want)} bytes; got {len(got)}"


def _hex(data):
    return (data[:16].hex(" ") + (f" ... ({len(data)} bytes)" if len(data) > 16 else "")) or "nothing"


def _ip(text):
    return bytes(map(int, text.split(".")))


def _mac(text):
    return bytes(int(part, 16) for part in text.split(":"))


def _check(data):
    data += b"\0" * (len(data) % 2)
    total = sum(data[i] * 256 + data[i + 1] for i in range(0, len(data), 2)) % 0xFFFF
    return 0xFFFF - (total or 0xFFFF * any(data))


def _put(data, place, number):
    return data[:place] + number.to_bytes(2, "big") + data[place + 2:]


def _packet(p, extra=b"", version=4, more=0):
    head = struct.pack(">BBHHHBBH", version * 16 + 5 + len(extra) // 4, 0, 20 + len(extra) + len(p.data) + more, 0, 0x4000, p.ttl, p.protocol, 0)
    head += _ip(p.sender) + _ip(p.to) + extra
    return _put(head, 10, _check(head)) + p.data


def _ping(p):
    data = struct.pack(">BBHHH", p.kind, 0, 0, p.id, p.number) + p.data
    return _put(data, 2, _check(data))


def _pseudo(sender, to, protocol, data):
    return _check(_ip(sender) + _ip(to) + bytes([0, protocol]) + len(data).to_bytes(2, "big") + data)


def _datagram(sender, to, d):
    data = struct.pack(">HHHH", d.from_port, d.to_port, 8 + len(d.data), 0) + d.data
    return _put(data, 6, _pseudo(sender, to, 17, data) or 0xFFFF)


def _segment(sender, to, s, extra=b""):
    data = struct.pack(">HHIIBBHHH", s.from_port, s.to_port, s.seq, s.ack, (5 + len(extra) // 4) * 16, s.flags, s.window, 0, 0) + extra + s.data
    return _put(data, 16, _pseudo(sender, to, 6, data))


def _arp(a):
    return bytes([0, 1, 8, 0, 6, 4, 0, a.kind]) + _mac(a.mac) + _ip(a.ip) + _mac(a.to_mac) + _ip(a.to_ip)


M1, M2, M3 = "02:00:00:00:00:01", "02:00:00:00:00:0a", "0c:9f:12:ab:00:ff"
A, B, C, D = "10.0.1.2", "10.0.1.1", "192.168.7.200", "10.0.2.9"


# --- frames.py -------------------------------------------------------------------

def s01():
    from frames import write_frame
    for to, sender, kind, data in ((M1, M2, IP, b"hello"), (EVERYBODY, M3, ARP, bytes(range(28))), (M3, M1, IP, b""), (M2, M1, IP, b"x" * 46), (M2, M1, 0x86DD, b"y" * 47), (M1, M3, IP, b"z" * 1500)):
        want = (_mac(to) + _mac(sender) + kind.to_bytes(2, "big") + data).ljust(60, b"\0")
        frame = Frame(to, sender, kind, data)
        _bytes(f"write_frame({_short(frame)})", _ask("write_frame", write_frame, frame), want,
               [("the receiver", 0, 6), ("the sender", 6, 12), ("the kind", 12, 14), ("the data", 14, 14 + len(data)), ("zeros, to fill it up", 14 + len(data), 60)])


def s02():
    from frames import read_frame
    for to, sender, kind, data in ((M1, M2, IP, b"hello" + bytes(41)), (EVERYBODY, M3, ARP, bytes(range(46))), (M3, M1, 0x86DD, b""), (M1, M3, IP, b"z" * 1500)):
        raw = _mac(to) + _mac(sender) + kind.to_bytes(2, "big") + data
        _same(f"read_frame of {len(raw)} bytes", _ask("read_frame", read_frame, raw), Frame(to, sender, kind, data))
    for count in (0, 6, 13):
        _same(f"read_frame of only {count} bytes", _ask(f"read_frame of only {count} bytes", read_frame, bytes(count)), None)


ARPS = [Arp(QUESTION, M1, A, NOBODY, B), Arp(ANSWER, M3, C, M2, D), Arp(ANSWER, M2, "0.0.0.255", M3, "255.254.0.1")]


def s03():
    from frames import write_arp
    for arp in ARPS:
        _bytes(f"write_arp({_short(arp)})", _ask("write_arp", write_arp, arp), _arp(arp),
               [("ARP_HEAD", 0, 6), ("the kind", 6, 8), ("mac", 8, 14), ("ip", 14, 18), ("to_mac", 18, 24), ("to_ip", 24, 28)])


def s04():
    from frames import read_arp
    for arp in ARPS:
        for end in (b"", bytes(18)):
            _same(f"read_arp of {28 + len(end)} bytes", _ask("read_arp", read_arp, _arp(arp) + end), arp)
    good = _arp(ARPS[0])
    for count in (0, 6, 27):
        _same(f"read_arp of only {count} bytes", _ask(f"read_arp of only {count} bytes", read_arp, good[:count]), None)
    for place in range(6):
        bad = good[:place] + bytes([good[place] + 1]) + good[place + 1:]
        _same(f"read_arp, if byte {place} is {bad[place]} and not {good[place]},", _ask("read_arp", read_arp, bad), None, "It does not begin with ARP_HEAD")


# --- packets.py ------------------------------------------------------------------

def s05():
    from packets import checksum
    for name, data in (("[0, 1, 0, 2]", bytes([0, 1, 0, 2])), ("the example of the standard, 00 01 f2 03 f4 f5 f6 f7,", bytes.fromhex("0001f203f4f5f6f7")), ("no bytes", b""), ("[1, 2, 3], so 0x0102 + 0x0300,", bytes([1, 2, 3])),
                       ("4 times 0xFF", b"\xff" * 4), ("zeros", bytes(10)), ("300 times 0xFF 0xFE", b"\xff\xfe" * 300), ("70000 times 0xFF 0x01. Fold as often as it needs. It", b"\xff\x01" * 70000), ("0xFFFF and 0x0001", b"\xff\xff\0\1"), ("0x8000 and 0x8000", b"\x80\0\x80\0"), ("0xFFFF, 0xFFFF and 0x0001 in a sum with two folds", b"\xff\xff" * 65537)):
        _same(f"The checksum of {name}", _ask("checksum", checksum, data), _check(data))
    head = _packet(Packet(A, D, UDP, b"data"))[:20]
    _same("The checksum of a head that has its own checksum inside", checksum(head), 0)


PACKETS = [Packet(A, D, UDP, b"hello", 64), Packet(C, B, TCP, b"", 1), Packet("1.2.3.4", "255.0.128.7", PING, bytes(range(256)) * 5, 255), Packet(B, A, 99, b"odd", 7)]


def s06():
    from packets import write_packet
    for p in PACKETS:
        _bytes(f"write_packet({_short(p)})", _ask("write_packet", write_packet, p), _packet(p),
               [("0x45 and 0", 0, 2), ("the length of head and data", 2, 4), ("0 and 0x4000", 4, 8), ("ttl", 8, 9), ("the protocol", 9, 10), ("the sender", 12, 16), ("the receiver", 16, 20), ("the checksum of the 20 bytes, made with 0 in its place,", 10, 12), ("the data", 20, 1500)])


def s07():
    from packets import read_packet
    for p in PACKETS:
        for name, raw in (("", _packet(p)), (", followed by 9 zeros that filled up the frame,", _packet(p) + bytes(9)), (", with a head of 28 bytes,", _packet(p, b"options.")), (", with a head of 60 bytes,", _packet(p, b"x" * 40))):
            _same(f"read_packet of a packet with {len(p.data)} bytes of data{name}", _ask("read_packet", read_packet, raw), p)
    p = PACKETS[0]
    good = _packet(p)
    short = bytes([0x44]) + good[1:10] + b"\0\0" + good[12:]
    short = _put(short, 10, _check(short[:16]))
    few = _packet(p._replace(data=b""), more=-1) + b"hello"
    for name, raw in (("no bytes", b""), ("19 bytes", good[:19]), ("version 6 in the first byte", _packet(p, version=6)), ("a wrong checksum", _put(good, 10, _check(good[:20]) ^ 1)), ("a wrong ttl, so the checksum does not fit,", good[:8] + b"\x05" + good[9:]),
                      ("a length of 25, but only 24 bytes", good[:-1]), ("a length of 19, less than its head,", few), ("a head of 16 bytes", short), ("a head of 28 bytes, but only 24", _packet(p, b"options.")[:24])):
        _same(f"read_packet of {name}", _ask(f"read_packet of {name}", read_packet, raw), None)
    bad = good[:-1] + b"!"
    _same("read_packet, if a byte of the data is wrong. The checksum is only for the head. It", _ask("read_packet", read_packet, bad), p._replace(data=b"hell!"))


def s08():
    from packets import inside
    for ip, net, want in ((A, "10.0.1.0/24", True), (D, "10.0.1.0/24", False), (D, "10.0.0.0/16", True), (C, "10.0.0.0/8", False), (C, "0.0.0.0/0", True), (A, "10.0.1.2/32", True), (B, "10.0.1.2/32", False), ("10.0.1.127", "10.0.1.0/25", True), ("10.0.1.128", "10.0.1.0/25", False),
                          ("10.0.3.1", "10.0.2.0/23", True), ("10.0.4.1", "10.0.2.0/23", False), ("10.0.1.6", "10.0.1.4/30", True), ("10.0.1.8", "10.0.1.4/30", False), ("11.0.1.2", "10.0.1.0/24", False), ("110.0.1.2", "10.0.1.0/24", False), ("10.0.10.2", "10.0.1.0/24", False), (A, "10.0.1.77/24", True)):
        _same(f"inside({ip!r}, {net!r})", _ask("inside", inside, ip, net), want)


def s09():
    from packets import best_route
    routes = [Route(net, via, None) for net, via in (("10.0.1.0/24", None), ("0.0.0.0/0", B), ("10.0.0.0/8", "10.0.1.7"), ("10.0.1.128/25", "10.0.1.9"), ("9.0.0.0/9", "10.0.1.8"))]
    for some in (routes, routes[::-1]):
        for ip, i in ((A, 0), (C, 1), (D, 2), ("10.0.1.200", 3), ("9.1.1.1", 4), ("9.200.1.1", 1)):
            _same(f"The nets are {[r.net for r in some]}. The best route to {ip}", _ask("best_route", best_route, list(some), ip), routes[i], "If several fit, take the one with the most fixed bits")
    _same(f"best_route to {C}, if no net fits,", _ask("best_route without a route that fits", best_route, routes[:1], C), None)
    _same("best_route without any routes", _ask("best_route without any routes", best_route, [], C), None)
    mine = list(routes)
    best_route(mine, A)
    assert mine == routes, "best_route should not change the list of routes."


# --- messages.py -----------------------------------------------------------------

PINGS = [Ping(ECHO, 7, 1, b"abc"), Ping(REPLY, 65535, 300, b""), Ping(TOO_OLD, 0, 0, bytes(range(28))), Ping(ECHO, 258, 772, b"four")]


def s10():
    from messages import write_ping
    for ping in PINGS:
        _bytes(f"write_ping({_short(ping)})", _ask("write_ping", write_ping, ping), _ping(ping),
               [("the kind", 0, 1), ("0", 1, 2), ("the id", 4, 6), ("the number", 6, 8), ("the data", 8, 100), ("the checksum of everything, made with 0 in its place,", 2, 4)])


def s11():
    from messages import read_ping
    for ping in PINGS + [Ping(0, 50000, 40000, b"abc")]:
        _same(f"read_ping of {_hex(_ping(ping))}", _ask("read_ping", read_ping, _ping(ping)), ping)
    good = _ping(PINGS[0])
    for name, raw in (("no bytes", b""), ("7 bytes", _put(good[:7], 2, _check(_put(good[:7], 2, 0)))), ("a ping with a wrong byte at the end", good[:-1] + b"x"), ("a ping with a wrong checksum", _put(good, 2, 0))):
        _same(f"read_ping of {name}", _ask(f"read_ping of {name}", read_ping, raw), None)


def s12():
    from messages import port_checksum
    for sender, to, protocol, data in ((A, D, UDP, b"hello"), (C, B, TCP, b"x" * 1000), (B, C, TCP, b""), ("1.2.3.4", "255.0.128.7", UDP, b"12345678"), (A, D, TCP, b"\xff" * 70)):
        got = _ask("port_checksum", port_checksum, sender, to, protocol, data)
        assert got != _check(data) or not data, f"port_checksum gives {got}. That is the checksum of the data alone. Put the 12 bytes with the addresses in front."
        _same(f"port_checksum({sender!r}, {to!r}, {protocol}, {_short(data)})", got, _pseudo(sender, to, protocol, data))
    zero = _pseudo(A, D, UDP, b"ab\0\0").to_bytes(2, "big")
    _same("port_checksum of data that already has its right checksum in it", port_checksum(A, D, UDP, b"ab" + zero), 0, "0 is a result like any other here")


def _zero_datagram():
    """A datagram whose checksum would be 0."""
    d = Datagram(5000, 53, b"\0\0")
    rest = _pseudo(A, D, 17, struct.pack(">HHHH", 5000, 53, 10, 0) + b"\0\0")
    return d._replace(data=rest.to_bytes(2, "big"))


DATAGRAMS = [Datagram(5000, 53, b"hello"), Datagram(1, 65535, b""), Datagram(258, 772, b"x" * 700)]


def s13():
    from messages import write_datagram
    for sender, to in ((A, D), (C, B)):
        for d in DATAGRAMS + [_zero_datagram()]:
            _bytes(f"write_datagram({sender!r}, {to!r}, {_short(d)})", _ask("write_datagram", write_datagram, sender, to, d), _datagram(sender, to, d),
                   [("from_port", 0, 2), ("to_port", 2, 4), ("the length, with these 8 bytes,", 4, 6), ("the data", 8, 1000), ("port_checksum of everything, made with 0 in its place (and 0xFFFF if it is 0)", 6, 8)])


def s14():
    from messages import read_datagram
    for d in DATAGRAMS + [_zero_datagram()]:
        raw = _datagram(A, D, d)
        for name, data in (("", raw), (", without a checksum (0),", _put(raw, 6, 0)), (", with 3 more bytes behind its end,", raw + b"abc")):
            _same(f"read_datagram of a datagram with {len(d.data)} bytes{name}", _ask("read_datagram", read_datagram, Packet(A, D, UDP, data)), d)
    raw = _datagram(A, D, DATAGRAMS[0])
    small = _put(_put(raw, 4, 7), 6, 0)
    for name, packet in (("no bytes", Packet(A, D, UDP, b"")), ("7 bytes", Packet(A, D, UDP, raw[:7])), ("a wrong byte", Packet(A, D, UDP, raw[:-1] + b"x")), ("a packet that was meant for another address", Packet(A, C, UDP, raw)), ("a packet from another address", Packet(C, D, UDP, raw)),
                         ("a datagram that lost its last byte", Packet(A, D, UDP, _put(raw, 6, 0)[:-1])), ("a length of 7, less than its head,", Packet(A, D, UDP, small))):
        _same(f"read_datagram of {name}", _ask(f"read_datagram of {name}", read_datagram, packet), None)


# --- host.py ---------------------------------------------------------------------

class _Card:
    """A card that writes down what goes out, read again without your code."""

    def __init__(self, mac, ip, net):
        self.mac, self.ip, self.net, self.out = mac, ip, net, []

    def plug(self, receive):
        self.receive = receive

    def send(self, data):
        kind, rest = int.from_bytes(data[12:14], "big"), data[14:]
        if kind == ARP:
            what = Arp(rest[7], rest[8:14].hex(":"), ".".join(map(str, rest[14:18])), rest[18:24].hex(":"), ".".join(map(str, rest[24:28])))
        else:
            what = Packet(".".join(map(str, rest[12:16])), ".".join(map(str, rest[16:20])), rest[9], rest[20:int.from_bytes(rest[2:4], "big")], rest[8])
        self.out.append((data[:6].hex(":"), what))


def _host(router=False, known=True):
    """A computer with the cards 10.0.1.1 and 10.0.2.1. Beyond 10.0.2.7 are 10.0.3.0/24 and all others."""
    from host import Host
    cards = [_Card(M1, B, "10.0.1.0/24"), _Card(M2, "10.0.2.1", "10.0.2.0/24")]
    host = Host(None, cards, [Route("10.0.3.0/24", "10.0.2.7", cards[1]), Route("0.0.0.0/2", "10.0.1.7", cards[0])], router)
    if known:
        host.macs.update({A: M3, "10.0.1.7": "02:00:00:00:00:17", "10.0.2.7": "02:00:00:00:00:27", D: "02:00:00:00:00:29"})
    return host, *cards


def _out(what, card, want, why=""):
    """What this card sent since the last look."""
    got, card.out[:] = list(card.out), []
    name = f"{what}: the card {card.ip}"
    if not want:
        assert not got, f"{name} should send nothing; it sent {_out_text(got)}" + (f". {why}" if why else "")
    assert len(got) == len(want), f"{name} should send {_out_text(want)}; it sent {_out_text(got)}" + (f". {why}" if why else "")
    for (mac, a), (to, b) in zip(got, want):
        assert type(a) is type(b), f"{name} should send {_out_text(want)}; it sent {_out_text(got)}"
        _same(f"{name} sends {type(b).__name__}", a, b, why)
        assert mac == to, f"{name} should send {_short(b)} to {to}; it went to {mac}" + (f". {why}" if why else "")


def _out_text(items):
    return " and ".join(f"{_short(what)} to {mac}" for mac, what in items) or "nothing"


def s15():
    host, left, right = _host(known=False)
    host.macs[A] = M3
    p, q, r = Packet(B, A, UDP, b"one"), Packet(C, D, UDP, b"two", 9), Packet(C, "10.0.3.3", UDP, b"three")
    _ask("hand_over", host.hand_over, left, A, p)
    _out(f"hand_over to {A}, whose mac is known,", left, [(M3, p)])
    _same("waiting, if the mac was known,", host.waiting, {})
    _ask("hand_over", host.hand_over, right, "10.0.2.7", q)
    question = (EVERYBODY, Arp(QUESTION, M2, "10.0.2.1", NOBODY, "10.0.2.7"))
    _out("hand_over to 10.0.2.7, whose mac is not known,", right, [question], "Ask everybody who has this ip")
    _out("The same", left, [], "Ask on the wire of the card that you get")
    host.hand_over(right, "10.0.2.7", r)
    _same("waiting, after two packets for 10.0.2.7, one for the computer behind it,", host.waiting, {"10.0.2.7": [q, r]}, "The key is the ip that you asked for, and both wait")
    _out("hand_over of the second packet", right, [question], "The first question may be lost, so ask again")
    host.macs["10.0.1.7"], far = M2, Packet(B, A, UDP, b"far")
    host.hand_over(left, "10.0.1.7", far)
    _out(f"A packet for {A} goes to the router 10.0.1.7 first, and both macs are known. hand_over", left, [(M2, far)], "Use the mac of the ip that you get, not that of packet.to")
    host.hand_over(right, D, q)
    _same("waiting, after one more for another ip,", host.waiting, {"10.0.2.7": [q, r], D: [q]})
    host.hand_over(right, "10.0.2.7", q)
    _same("waiting, after a third packet for 10.0.2.7,", host.waiting["10.0.2.7"], [q, r, q], "All of them wait, in their order")


def s16():
    host, left, right = _host(known=False)
    p, q, other = Packet(B, A, UDP, b"one"), Packet(C, A, UDP, b"two", 9), Packet(B, "10.0.1.50", UDP, b"x")
    host.waiting = {A: [p, q], "10.0.1.50": [other]}
    _ask("on_arp", host.on_arp, left, Arp(ANSWER, M3, A, M1, B))
    _same("macs after an answer for us", host.macs, {A: M3})
    _out("The answer that two packets waited for", left, [(M3, p), (M3, q)], "Send them in their order. And an answer needs no answer")
    _same("waiting after that", host.waiting, {"10.0.1.50": [other]}, "What was sent does not wait any more")
    _ask("on_arp", host.on_arp, left, Arp(QUESTION, M3, A, NOBODY, "10.0.1.99"))
    _out("A question for 10.0.1.99, which is not us,", left, [], "Only the owner answers")
    _ask("on_arp", host.on_arp, left, Arp(QUESTION, M3, A, NOBODY, "10.0.2.1"))
    _out("A question on the left wire for 10.0.2.1, our card on the other wire,", left, [], "Compare with the ip of this card")
    _ask("on_arp", host.on_arp, right, Arp(QUESTION, "02:00:00:00:00:29", D, NOBODY, "10.0.2.1"))
    _out(f"A question from {D} for our card 10.0.2.1", right, [("02:00:00:00:00:29", Arp(ANSWER, M2, "10.0.2.1", "02:00:00:00:00:29", D))], "The answer goes only to the one who asked")
    _out("The same", left, [])
    _same("macs after that question", host.macs, {A: M3, D: "02:00:00:00:00:29"}, "Who asks us will soon send something. Learn their mac too")
    host.waiting["10.0.1.50"] = [other]
    _ask("on_arp", host.on_arp, left, Arp(QUESTION, "02:00:00:00:00:50", "10.0.1.50", NOBODY, B))
    _out("A question from somebody for whom a packet waits", left, [("02:00:00:00:00:50", other), ("02:00:00:00:00:50", Arp(ANSWER, M1, B, "02:00:00:00:00:50", "10.0.1.50"))] if left.out and isinstance(left.out[0][1], Packet)
         else [("02:00:00:00:00:50", Arp(ANSWER, M1, B, "02:00:00:00:00:50", "10.0.1.50")), ("02:00:00:00:00:50", other)], "A question tells us their mac as well")
    _ask("on_arp", host.on_arp, left, Arp(ANSWER, "02:00:00:00:00:77", A, M1, B))
    _same(f"The mac of {A}, after it got a new card,", host.macs[A], "02:00:00:00:00:77")
    far = Packet(B, "10.0.3.3", UDP, b"far")
    host.waiting["10.0.2.7"] = [far]
    left.out.clear()
    _ask("on_arp", host.on_arp, right, Arp(ANSWER, "02:00:00:00:00:27", "10.0.2.7", M2, "10.0.2.1"))
    _out("A packet for 10.0.3.3 waits for the router 10.0.2.7, which answers now", right, [("02:00:00:00:00:27", far)], "Hand it over to the ip that has answered, on the card where the answer came")
    _out("The same", left, [])


def s17():
    host, left, right = _host()
    for to, card, mac, sender in ((A, left, M3, B), (D, right, "02:00:00:00:00:29", "10.0.2.1"), ("10.0.3.3", right, "02:00:00:00:00:27", "10.0.2.1"), ("8.8.8.8", left, "02:00:00:00:00:17", B)):
        _same(f"send to {to}", _ask("send", host.send, to, UDP, b"hi"), True)
        _out(f"send to {to}", card, [(mac, Packet(sender, to, UDP, b"hi", 64))], "The packet keeps the ip of the one it is for. The mac is that of the next step. The sender is the card that it leaves from")
        _out(f"send to {to}", right if card is left else left, [])
    host.send(A, PING, b"x", ttl=3)
    _out("send with ttl=3", left, [(M3, Packet(B, A, PING, b"x", 3))])
    _same(f"send to {C}, where no route leads,", _ask("send without a route", host.send, C, UDP, b"hi"), False)
    _out("send without a route", left, [])
    host, left, right = _host(known=False)
    assert host.send(D, UDP, b"x", 200) is True, "send should return True if there is a route, even if the packet has to wait for a mac."
    _same("The ttl of a packet that was sent with ttl 200", [p.ttl for p in host.waiting[D]], [200])


def s18():
    host, left, right = _host(router=True)
    for ttl in (64, 2):
        for to, mac in ((D, "02:00:00:00:00:29"), ("10.0.3.3", "02:00:00:00:00:27")):
            p = Packet(A, to, TCP, b"data", ttl)
            _ask("pass_on", host.pass_on, p)
            _out(f"pass_on from {A} to {to} with ttl {ttl}", right, [(mac, p._replace(ttl=ttl - 1))], "Only ttl changes. The sender stays")
            _out(f"pass_on from {A} to {to}", left, [])
    for ttl in (1, 0):
        p = Packet(A, D, UDP, b"0123456789", ttl)
        _ask("pass_on", host.pass_on, p)
        _out(f"pass_on with ttl {ttl}", right, [], "It has no step left")
        _out(f"pass_on with ttl {ttl}", left, [(M3, Packet(B, A, PING, _ping(Ping(TOO_OLD, 0, 0, _packet(p)[:28])), 64))],  "The sender gets a Ping of kind TOO_OLD, with the first 28 bytes of the packet as it came. In hex: " + _packet(p)[:28].hex())
    _ask("pass_on without a route", host.pass_on, Packet(A, C, UDP, b"x", 9))
    _out(f"pass_on to {C}, where no route leads,", left, [])
    _out(f"pass_on to {C}, where no route leads,", right, [])
    p = Packet(D, A, TCP, b"back", 9)
    _ask("pass_on", host.pass_on, p)
    _out(f"pass_on from {D} to {A}, the other direction,", left, [(M3, p._replace(ttl=8))], "The card is that of the route")
    _out("The same", right, [])
    p = Packet(A, C, UDP, b"0123456789", 1)
    _ask("pass_on", host.pass_on, p)
    _out("pass_on with ttl 1 to an address without a route", left, [(M3, Packet(B, A, PING, _ping(Ping(TOO_OLD, 0, 0, _packet(p)[:28])), 64))], "Look at ttl first")


def s19():
    host, left, right = _host()
    for ping in (Ping(ECHO, 7, 3, b"abc"), Ping(ECHO, 900, 0, b"")):
        _ask("on_ping", host.on_ping, Packet(A, B, PING, _ping(ping), 9))
        _out(f"on_ping with {_short(ping)}", left, [(M3, Packet(B, A, PING, _ping(ping._replace(kind=REPLY)), 64))])
    _same("pings after an ECHO", host.pings, [])
    for ping in (Ping(REPLY, 7, 3, b"abc"), Ping(TOO_OLD, 0, 0, b"x" * 28)):
        host.on_ping(Packet(D, B, PING, _ping(ping)))
        _same(f"The last of pings after {_short(ping)}", host.pings[-1:], [(D, ping)])
    _out("on_ping with a REPLY", right, [], "If a reply got a reply, this would never end")
    _ask("on_ping with a broken ping", host.on_ping, Packet(A, B, PING, _ping(PINGS[0])[:-1] + b"x"))
    _out("on_ping with a broken ping", left, [])
    _same("The number of pings after a broken one", len(host.pings), 2)
    host, left, right = _host()
    _ask("on_ping", host.on_ping, Packet(D, "10.0.2.1", PING, _ping(Ping(ECHO, 7, 1, b"hi"))))
    _out(f"A ping from {D}, on the other wire,", right, [("02:00:00:00:00:29", Packet("10.0.2.1", D, PING, _ping(Ping(REPLY, 7, 1, b"hi")), 64))], "self.send finds the way")


def s20():
    host, left, right = _host()
    got = []
    host.ports = {53: lambda who, d: got.append((53, who, d)), 7: lambda who, d: got.append((7, who, d))}
    for port in (53, 7):
        d = Datagram(5000, port, b"who?")
        _ask("on_datagram", host.on_datagram, Packet(A, B, UDP, _datagram(A, B, d)))
        _same(f"What the program at port {port} gets", got[-1:], [(port, A, d)])
    _ask("on_datagram for a port where nobody waits", host.on_datagram, Packet(A, B, UDP, _datagram(A, B, Datagram(53, 99, b"x"))))
    _ask("on_datagram with a broken datagram", host.on_datagram, Packet(A, B, UDP, _datagram(A, D, Datagram(5000, 53, b"x"))))
    _same("The number of datagrams that programs got", len(got), 2, "Nobody waits at port 99, and one was broken")
    for data in (b"", b"again"):
        _ask("on_datagram", host.on_datagram, Packet(A, B, UDP, _datagram(A, B, Datagram(5000, 53, data))))
        _same(f"What the program at port 53 gets for one more datagram, with the data {data!r},", got[-1], (53, A, Datagram(5000, 53, data)), "It stays at its port, and a datagram can be empty")
        got.append(None)


def s21():
    for router in (False, True):
        host, left, right = _host(router)
        got, passed = [], []
        host.handlers, host.pass_on = {6: lambda p: got.append((6, p)), 17: lambda p: got.append((17, p))}, passed.append
        for to in (B, "10.0.2.1"):
            for protocol in (6, 17):
                p = Packet(A, to, protocol, b"x", 1)
                _ask("on_packet", host.on_packet, p)
                _same(f"on_packet for {to}, one of our cards, with protocol {protocol}: the handlers get", got[-1:], [(protocol, p)])
        _ask("on_packet with a protocol that nobody handles", host.on_packet, Packet(A, B, 99, b"x"))
        _same("The number of packets that the handlers got", len(got), 4)
        _same("What was passed on of these", passed, [], "They were all for us")
        p = Packet(A, D, 17, b"x")
        host.on_packet(p)
        _same(f"A packet for {D}. This computer is {'a' if router else 'no'} router. What it passes on", passed, [p] if router else [])
        _same("The number of packets that the handlers got after that", len(got), 4)


def s22():
    host, left, right = _host()
    arps, packets = [], []
    host.on_arp, host.on_packet = (lambda card, arp: arps.append((card, arp))), packets.append
    a, p = Arp(QUESTION, M3, A, NOBODY, B), Packet(A, B, UDP, b"hello")

    def frame(to, kind, data):
        return (_mac(to) + _mac(M3) + kind.to_bytes(2, "big") + data).ljust(60, b"\0")
    for i, to in enumerate((M1, EVERYBODY), 1):
        _ask("on_frame", host.on_frame, left, frame(to, ARP, _arp(a)))
        assert len(arps) == i and arps[-1] == (left, a), f"A frame to {to} with an Arp: call self.on_arp(card, arp). It was called {len(arps)} times after {i} frames"
        _ask("on_frame", host.on_frame, left, frame(to, IP, _packet(p)))
        _same(f"The packets for on_packet, after {i} frames for us,", packets, [p] * i)
    for name, data in ((f"a frame for {M2}, our other card,", frame(M2, IP, _packet(p))), (f"a frame for {M3}, somebody else,", frame(M3, ARP, _arp(a))), ("5 bytes", b"hello"), ("a broken packet", frame(M1, IP, _packet(p)[:-20])), ("a broken Arp", frame(M1, ARP, bytes(28))), ("a frame of kind 0x86DD", frame(M1, 0x86DD, _packet(p))),
                       ("a frame of kind ARP with a packet in it", frame(M1, ARP, _packet(p))), ("a frame of kind IP with an Arp in it", frame(M1, IP, _arp(a)))):
        _ask(f"on_frame with {name}", host.on_frame, left, data)
        assert len(arps) == len(packets) == 2, f"on_frame with {name}: ignore it. It called on_arp or on_packet."
    _ask("on_frame", host.on_frame, right, frame(M2, ARP, _arp(a)))
    assert len(arps) == 3 and arps[-1] == (right, a), "An Arp came to the second card: call self.on_arp with that card."


# --- segments.py -----------------------------------------------------------------

SEGMENTS = [Segment(50000, 80, 1000, 0, SYN, 8000), Segment(80, 50000, TOP - 1, 1001, SYN | ACK, 65535), Segment(258, 772, 7, 9, ACK | PSH, 0, b"hello"), Segment(1, 2, 3, 4, FIN | ACK, 5, b"x" * 999), Segment(5, 6, 0, 0, RST, 0)]


def s23():
    from segments import write_segment
    for sender, to in ((A, D), (C, B)):
        for s in SEGMENTS:
            _bytes(f"write_segment({sender!r}, {to!r}, {_short(s)})", _ask("write_segment", write_segment, sender, to, s), _segment(sender, to, s),
                   [("from_port", 0, 2), ("to_port", 2, 4), ("seq", 4, 8), ("ack", 8, 12), ("0x50, five times 4 bytes of head,", 12, 13), ("the flags", 13, 14), ("the window", 14, 16), ("0", 18, 20), ("the data", 20, 1500), ("port_checksum of everything, made with 0 in its place,", 16, 18)])


def s24():
    from segments import read_segment
    for s in SEGMENTS:
        for extra in (b"", b"\2\4\5\xb4", b"o" * 40):
            _same(f"read_segment of {_short(s)}, with a head of {20 + len(extra)} bytes,", _ask("read_segment", read_segment, Packet(A, D, TCP, _segment(A, D, s, extra))), s)
    good = _segment(A, D, SEGMENTS[2])

    def start(n):
        raw = _put(good[:12] + bytes([n * 16]) + good[13:], 16, 0)
        return _put(raw, 16, _pseudo(A, D, 6, raw))
    few = _put(good[:19], 16, 0)
    for name, packet in (("no bytes", Packet(A, D, TCP, b"")), ("4 bytes", Packet(A, D, TCP, _put(b"\0\0ab", 0, _pseudo(A, D, 6, b"\0\0ab")))), ("19 bytes", Packet(A, D, TCP, _put(few, 16, _pseudo(A, D, 6, few)))), ("a wrong byte in the data", Packet(A, D, TCP, good[:-1] + b"x")), ("a packet that was meant for another address", Packet(A, C, TCP, good)),
                         ("a head of 16 bytes", Packet(A, D, TCP, start(4))), ("a head of 28 bytes, but only 25 bytes in all", Packet(A, D, TCP, start(7)))):
        _same(f"read_segment of {name}", _ask(f"read_segment of {name}", read_segment, packet), None)
    raw = _put(good[:12] + bytes([0x5F]) + good[13:], 16, 0)
    _same("read_segment, if the low half of byte 12 is not 0,", _ask("read_segment", read_segment, Packet(A, D, TCP, _put(raw, 16, _pseudo(A, D, 6, raw)))), SEGMENTS[2], "Only the high half says where the data begins")


def s25():
    from segments import ahead
    for a, b in ((10, 7), (7, 10), (5, 5), (3, TOP - 2), (TOP - 2, 3), (0, TOP - 1), (TOP - 1, 0), (2 ** 31, 1), (1, 2 ** 31), (100000, TOP - 100000), (0, 0), (3 * 10 ** 9, 2 * 10 ** 9)):
        want = a - b
        want += TOP if want < -TOP / 2 else -TOP if want > TOP / 2 else 0
        _same(f"ahead({a}, {b})", _ask("ahead", ahead, a, b), want, "After 4294967295 comes 0" if abs(a - b) > TOP / 2 else "")


def s26():
    from segments import size
    for flags, data, want in ((0, b"", 0), (ACK, b"", 0), (SYN, b"", 1), (SYN | ACK, b"", 1), (FIN | ACK, b"", 1), (ACK | PSH, b"hello", 5), (FIN | ACK, b"abc", 4), (SYN | FIN, b"ab", 4), (RST, b"", 0), (RST | ACK, b"", 0)):
        s = Segment(1, 2, 3, 4, flags, 5, data)
        _same(f"size({_short(s)})", _ask("size", size, s), want)


# --- connection.py ---------------------------------------------------------------

class _Clock:
    def __init__(self, now=100.0):
        self.now = now

    def __call__(self):
        return self.now


def _new(start=1000, **facts):
    """A connection. What it sends is in .out, and its clock is .clock."""
    from connection import Connection
    out = []
    c = Connection(50000, 80, start, out.append, _Clock())
    c.out = out
    for name, fact in facts.items():
        assert hasattr(c, name), name
        setattr(c, name, fact)
    return c


def _open(start=1000, wanted=5000, window=8000, **facts):
    """The same, after the greetings. Numbers are where they are after SYN."""
    return _new(start, **{"wanted": wanted, "window": window, "speed": 1e6, **facts})


def _fly(c, *pieces):
    """Put these on their way, without your code. A piece is data or flags. Returns the segments."""
    from connection import Flight
    for piece in pieces:
        flags, data = (ACK | PSH, piece) if isinstance(piece, bytes) else (piece | (ACK if c.wanted is not None else 0), b"")
        s = Segment(50000, 80, c.next, c.wanted or 0, flags, 8000, data)
        c.flight.append(Flight(s, c.clock()))
        c.next = (c.next + len(data) + bool(flags & SYN) + bool(flags & FIN)) % TOP
    return [f.segment for f in c.flight]


def _only(what, c, work, *args, may=""):
    """Do work(*args), and see that it changes nothing but these facts."""
    skip = {"out", "clock", *may.split()}
    def facts():
        return {k: list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v for k, v in vars(c).items() if k not in skip and not callable(v)}
    before = facts()
    result = _ask(what, work, *args)
    for name, now in facts().items():
        assert now == before[name], f"{what} should not change {name}: it was {_short(before[name])}, and now it is {_short(now)}"
    return result


def _sent(what, c, want, why=""):
    got, c.out[:] = list(c.out), []
    why = f". {why}" if why else ""
    if not want:
        assert not got, f"{what}: nothing should be sent; got {_short(got)}{why}"
    assert len(got) == len(want), f"{what}: it should send {_short(want) if len(want) < 5 else f'{len(want)} segments'}; it sent {_short(got) if len(got) < 5 else f'{len(got)} segments'}{why}"
    for a, b in zip(got, want):
        _same(f"{what}: it sends a Segment", a, b, why[2:])


def _s(seq, ack, flags, window, data=b""):
    return Segment(50000, 80, seq % TOP, ack % TOP, flags, window, data)


def _t(seq, ack, flags=ACK, data=b"", window=8000):
    """A segment from the other end."""
    return Segment(80, 50000, seq % TOP, ack % TOP, flags, window, data)


def s27():
    from connection import ROOM
    for count in (0, 1, 1000, ROOM - 1, ROOM, ROOM + 500):
        _same(f"There is room for {ROOM} bytes, and {count} wait for the program. free()", _ask("free", _new(received=b"x" * count).free), max(0, ROOM - count))
    c = _open(received=b"x" * 100, todo=b"y" * 500, early={6000: b"z" * 300})
    _same("free() with 100 bytes in received, 500 in todo and 300 in early", c.free(), ROOM - 100, "Only received counts")


def s28():
    from connection import ROOM
    c = _new()
    _ask("emit(SYN)", c.emit, SYN)
    _sent("emit(SYN), before we know their numbers (wanted is None),", c, [_s(1000, 0, SYN, ROOM)], "No ACK yet")
    _same("next after a SYN", c.next, 1001)
    _same("oldest after a SYN", c.oldest, 1000, "It is not confirmed yet")
    assert len(c.flight) == 1 and c.flight[0].segment == _s(1000, 0, SYN, ROOM) and c.flight[0].sent == 100 and not c.flight[0].again, "The SYN uses a number, so Flight(segment, self.clock()) should be in flight."
    _same("The alarm, at time 100 with a timeout of 1.0,", c.alarm, 101.0, "The list was empty, so set it")
    c = _open(received=b"x" * 300, timeout=0.5)
    c.emit()
    _sent("emit(), an ACK alone,", c, [_s(1000, 5000, ACK, ROOM - 300)], "The window is self.free()")
    _same("next after an ACK alone", c.next, 1000)
    _same("flight after an ACK alone", c.flight, [], "It uses no number, so nobody will confirm it")
    _same("The alarm after an ACK alone", c.alarm, 0.0, "Nothing is in flight, so do not set it")
    c.emit(PSH, b"hello")
    c.clock.now = 100.25
    c.emit(PSH, b"abc")
    c.emit(FIN)
    _sent("emit(PSH, b'hello'), emit(PSH, b'abc') and emit(FIN)", c, [_s(1000, 5000, PSH | ACK, ROOM - 300, b"hello"), _s(1005, 5000, PSH | ACK, ROOM - 300, b"abc"), _s(1008, 5000, FIN | ACK, ROOM - 300)])
    _same("next after them", c.next, 1009)
    _same("The times of the three in flight", [f.sent for f in c.flight], [100.0, 100.25, 100.25])
    _same("The alarm", c.alarm, 100.5, "It belongs to the oldest one. Set it only if the list was empty")
    c = _open(TOP - 2)
    c.emit(PSH, b"hello")
    _same("next after 5 bytes from number 4294967294", c.next, 3, "After 4294967295 comes 0")
    c = _open(wanted=0)
    c.emit()
    _sent("emit(), if the number that we want is 0,", c, [_s(1000, 0, ACK, ROOM)], "0 is a number like any other. Only None means: not known")


def s29():
    from connection import ROOM
    for seq, window in ((7000, 512), (TOP - 1, 8000)):
        c = _new()
        _ask("on_syn", c.on_syn, _t(seq, 0, SYN, window=window))
        _same(f"wanted, after a SYN with seq {seq},", c.wanted, (seq + 1) % TOP, "The SYN itself used this number")
        _same("window after it", c.window, window)
        _sent("A SYN for a connection that has not said anything yet", c, [_s(1000, seq + 1, SYN | ACK, ROOM)], "emit adds the ACK")
        _same("oldest after it", c.oldest, 1000)
        c.on_syn(_t(seq, 0, SYN, window=9))
        _sent("The same SYN again", c, [], "Their first number is known. on_segment sends the ACK")
        _same("next after the same SYN again", c.next, 1001)
        _same("window after the same SYN again", c.window, window, "If wanted is known, do nothing")
        c.on_syn(_t(seq + 50, 0, SYN, window=9))
        _same("wanted, after another SYN with another seq,", c.wanted, (seq + 1) % TOP, "Only the first one counts")
    c = _new()
    _fly(c, SYN)
    c.on_syn(_t(7000, 1001, SYN | ACK, window=512))
    _same("wanted, after the answer to our own SYN,", c.wanted, 7001)
    _sent("The answer to our own SYN", c, [], "Our SYN is out already. on_segment sends the ACK")
    c = _new()
    _fly(c, SYN)
    _only("on_syn", c, c.on_syn, _t(7000, 0, SYN, b"hello", 512), may="wanted window")
    _same("wanted, after a SYN with 5 bytes of data,", c.wanted, 7001, "Only the SYN is counted here")
    _sent("Both said SYN at the same time. on_syn", c, [], "Our SYN is out already")


def s30():
    for start in (1000, TOP - 7):
        c = _open(start, timeout=0.5)
        a, b, d = _fly(c, b"hello", b"abc", FIN)
        c.alarm, c.clock.now = 100.5, 100.25
        for ack, window, what in ((start - 1, 1, "a number from before"), (start + 10, 1, "a number that we never sent")):
            _same(f"5 + 3 bytes and a FIN are in flight, from {start}. on_ack with {what}, {ack % TOP},", _ask("on_ack", c.on_ack, _t(5000, ack, window=window)), 0)
            _same("window after that", c.window, 8000, "Do not believe anything in this segment")
        assert len(c.flight) == 3 and c.oldest == start, "Such a number confirms nothing."
        _same("on_ack with the number that is known already", c.on_ack(_t(5000, start, window=700)), 0)
        _same("window after it", c.window, 700, "This number is fine, so the window is new")
        _same("The alarm after it", c.alarm, 100.5, "Nothing new was confirmed")
        _same(f"on_ack for the first 5 bytes, {(start + 5) % TOP},", c.on_ack(_t(5000, start + 5, window=600)), 5)
        _same("flight after it", [f.segment for f in c.flight], [b, d])
        _same("oldest after it", c.oldest, (start + 5) % TOP)
        _same("The alarm, at 100.25 with a timeout of 0.5,", c.alarm, 100.75, "Something came through, so begin again to wait")
        _same("on_ack in the middle of a segment", c.on_ack(_t(5000, start + 7, window=600)), 2)
        _same("flight after it", [f.segment for f in c.flight], [b, d], "b'abc' is not confirmed completely, so it stays")
        _same("on_ack for all data, but not the FIN,", c.on_ack(_t(5000, start + 8, window=600)), 1)
        _same("flight after it", [f.segment for f in c.flight], [d], "The FIN uses a number too, and it is not confirmed")
        _same("on_ack for the FIN", c.on_ack(_t(5000, start + 9, window=0)), 1)
        _same("flight after it", c.flight, [])
        _same("window after it", c.window, 0)
    c = _open(timeout=0.5)
    *_, last = _fly(c, b"one", b"two", b"three", b"four")
    c.clock.now = 200.0
    got = _only("on_ack", c, c.on_ack, _t(5000, 1011), may="window oldest flight alarm")
    _same("One ack confirms the first three of four segments. on_ack", got, 11)
    _same("flight after it", [f.segment for f in c.flight], [last], "Everything before this number has arrived")
    c.clock.now = 300.0
    c.on_ack(_t(5000, 1015))
    _same("The alarm, at 300 with a timeout of 0.5, after the last ack", c.alarm, 300.5)


def s31():
    for start in (1000, TOP - 3):
        for window, speed, pieces, want in ((8000, 1e6, [], 8000), (8000, 2500.7, [], 2500), (8000, 1e6, [b"x" * 1000, b"y" * 500], 6500), (2000, 9000.0, [b"x" * 1000], 1000), (8000, 2000.0, [b"x" * 1000], 1000), (500, 1e6, [b"x" * 1000], 0), (1000, 1e6, [b"x" * 1000], 0), (0, 2000.0, [], 0)):
            c = _open(start, window=window, speed=speed)
            _fly(c, *pieces)
            _same(f"window is {window}, speed is {speed}, and {sum(map(len, pieces))} bytes are on their way. allowed()", _ask("allowed", c.allowed), want)


def s32():
    data = Random(1).randbytes(9000)
    for size, window, pieces in ((5, 8000, [5]), (MSS, 8000, [MSS]), (2500, 8000, [1000, 1000, 500]), (2500, 1300, [1000, 300]), (9000, 3000, [1000] * 3), (1001, 8000, [1000, 1]), (0, 8000, []), (700, 0, [])):
        c = _open(window=window)
        c.todo = data[:size]
        _ask("push", c.push)
        want, at = [], 0
        for n in pieces:
            want.append(_s(1000 + at, 5000, PSH | ACK, 8000, data[at:at + n]))
            at += n
        _sent(f"{size} bytes in todo, and {window} are allowed. push()", c, want)
        _same(f"todo after it. {at} of {size} bytes are out. It", c.todo, data[at:size])
    c = _open(window=8000, speed=2000.0)
    c.todo = data[:5000]
    _fly(c, b"x" * 1500)
    c.push()
    _sent("1500 bytes are on their way, and speed is 2000. push()", c, [_s(2500, 5000, PSH | ACK, 8000, data[:500])])
    c = _new(todo=b"hello", window=100)
    _ask("push", c.push)
    _sent("push() before we know their numbers (wanted is None)", c, [], "The connection is not open yet")
    _same("todo after it", c.todo, b"hello")
    for name, facts in (("The number that we want is 0", {"wanted": 0}), ("The program has called close()", {"closing": True}), ("Their end has come", {"ended": True}), ("The program has not read everything", {"received": b""  b"abc"})):
        c = _open(todo=b"hello", **facts)
        _only("push", c, c.push, may="todo flight next alarm")
        _sent(f"{name}. push()", c, [_s(1000, c.wanted, PSH | ACK, 8000 - len(c.received), b"hello")], "What is in todo has to go out")


def s33():
    for w in (5000, TOP - 2):
        c = _open(wanted=w, received=b"old ")
        for seq, data, want, received, after in ((w, b"hello", True, b"old hello", 5), (w, b"hello", True, b"old hello", 5), (w + 3, b"lo you", True, b"old hello you", 9), (w + 10, b"!", False, b"old hello you", 9), (w + 1, b"ell", True, b"old hello you", 9), (w + 9, b"", True, b"old hello you", 9), (w + 9, b"!", True, b"old hello you!", 10)):
            got = _ask("take", c.take, seq % TOP, data)
            what = f"take({seq % TOP}, {data!r}), if {w % TOP} was the first number that we wanted,"
            assert got is want, f"{what} should return {want}; got {got!r}. " + ("Something before it is missing" if not want else "Nothing before it is missing")
            _same("received after " + what, c.received, received)
            _same("wanted after " + what, c.wanted, (w + after) % TOP)
    c = _open(received=b"x" * 7990)
    c.take(5000, b"0123456789abc")
    _same("There is room for 10 bytes, and 13 come. The end of received", c.received[7990:], b"0123456789", "Take only as much as there is room for")
    _same("wanted after it", c.wanted, 5010, "So they will send the rest again")
    c = _open(received=b"x" * 7600)
    assert _ask("take", c.take, 4500, b"o" * 500 + b"n" * 500) is True, "500 bytes are old, 500 are new, and there is room for 400. Return True, also if not all fits."
    _same("There is room for 400 bytes. After 500 old and 500 new ones, received", c.received[7600:], b"n" * 400, "First skip the old ones, then cut")
    c = _open(received=b"x" * 8000)
    assert _ask("take", c.take, 5000, b"abc") is True, "There is no room, but nothing is missing before these bytes. Return True."
    _same("wanted, if there was no room,", c.wanted, 5000)


def s34():
    text = b"the quick brown fox jumps over"
    random = Random(4)
    for w in (5000, TOP - 11):
        for turn in range(12):
            pieces = [(i, text[i:i + 5]) for i in range(0, 30, 5)]
            random.shuffle(pieces)
            pieces += pieces[:2]
            c = _open(wanted=w)
            have, order = set(), [at for at, _ in pieces]
            late = "The numbers begin again at 0 on the way, so sort by how far they are ahead of wanted" if w > 5000 else ""
            for at, piece in pieces:
                _ask("on_data", c.on_data, _t(w + at, 1000, ACK | PSH, piece))
                have.add(at)
                count = next(i for i in range(0, 40, 5) if i not in have)
                _same(f"The first piece has number {w}. The pieces came in the order {order}. After {sorted(have)}, received", c.received, text[:count], late)
                _same("wanted after it", c.wanted, (w + count) % TOP)
            _same("early, when all has come,", c.early, {}, "What was taken is not needed any more")
    c = _open()
    for at, piece in ((8, b"ijklm"), (5, b"fghij"), (0, b"abcdefg")):
        c.on_data(_t(5000 + at, 1000, ACK, piece))
    _same("Pieces that overlap: 8 to 12, 5 to 9, and 0 to 6. received", c.received, b"abcdefghijklm")
    c = _open()
    _ask("on_data without data", c.on_data, _t(5003, 1000))
    _same("early after a segment without data", c.early, {})
    c.on_data(_t(5000 + 8000, 1000, ACK, b"far"))
    c.on_data(_t(5000 - 8000, 1000, ACK, b"far"))
    _same("early after pieces that are 8000 (ROOM) or more away", c.early, {}, "We have no room for them")
    c = _open(ended=True)
    c.on_data(_t(5000, 1000, ACK, b"more"))
    _same("received, if data comes after their end,", c.received, b"")
    assert not c.early, "Nothing can come after their end, so do not keep it."
    c = _open(received=b"x" * 7990)
    c.on_data(_t(5000, 1000, ACK, b"y" * 1000))
    c.received = b""
    c.on_data(_t(5010, 1000, ACK, b"y" * 990))
    _same("Only 10 of 1000 bytes had room. The program read, and the rest came again. received", c.received, b"y" * 990)
    c = _open(wanted=5010, closed=True)
    c.on_data(_t(5000, 1000, ACK, b"y" * 10 + b"z" * 990))
    _same("10 bytes were taken already, and all 1000 come again. received", c.received, b"z" * 990, "It begins before wanted, but the rest is new")
    c = _open()
    c.on_data(_t(5003, 1000, ACK, b"d"))
    c.on_data(_t(5003, 1000, ACK, b"def"))
    c.on_data(_t(5000, 1000, ACK, b"abc"))
    _same("received, after 5003: b'd', 5003: b'def', and 5000: b'abc',", c.received, b"abcdef")


def s35():
    c = _open(received=b"hello you")
    _same("read(5)", _ask("read", c.read, 5), b"hello")
    _same("received after read(5)", c.received, b" you")
    _same("read()", c.read(), b" you")
    _same("read(), if there is nothing,", c.read(), b"")
    _sent("read(), if there was a lot of room before,", c, [], "They know that already")
    for waiting, most, want in ((8000, 8000, True), (7500, 600, True), (7500, 400, False), (7001, 1, True), (7000, 500, False), (8000, 999, False), (8000, 1000, True)):
        c = _open(received=b"x" * waiting)
        c.read(most)
        _sent(f"{waiting} of 8000 bytes are full, and the program reads {most}: the room was {8000 - waiting}, and is {8000 - waiting + most}. MSS is 1000", c, [_s(1000, 5000, ACK, 8000 - waiting + most)] if want else [])
    c = _open(received=b"x" * 8000, closed=True)
    c.read()
    _sent("We have sent our FIN, but they still send. read() of 8000 bytes", c, [_s(1000, 5000, ACK, 8000)], "They have to know that there is room")


def s36():
    for ended in (False, True):
        c = _open(closing=True, ended=ended)
        _ask("finish", c.finish)
        _sent("The program wants to close, and all is sent. finish()", c, [_s(1000, 5000, FIN | ACK, 8000)])
        assert c.closed is True, "After the FIN, closed should be True."
        assert c.waits is (not ended), f"Their FIN has {'' if ended else 'not '}come before, so waits should be {not ended}. It means: we closed first; got {c.waits}"
        c.ended = True
        c.finish()
        _sent("finish() a second time", c, [], "One FIN is enough")
        assert c.waits is (not ended), "A second finish() must not change waits."
    for name, c in (("The program does not want to close", _open()), ("There is still data in todo", _open(closing=True, todo=b"x")), ("We do not know their numbers yet", _new(closing=True))):
        _ask("finish", c.finish)
        _sent(f"{name}. finish()", c, [])
        assert not c.closed, f"{name}: closed should stay False."
    c = _open(closing=True)
    _fly(c, b"data")
    c.finish()
    _sent("All is sent, but not confirmed. finish()", c, [_s(1004, 5000, FIN | ACK, 8000)], "The FIN need not wait. It has its own number")
    for name, facts in (("The number that we want is 0", {"wanted": 0}), ("They have no room", {"window": 0}), ("The program has not read everything", {"received": b"abc"}), ("Their end has come", {"ended": True}), ("Some data is not confirmed yet", {})):
        c = _open(closing=True, **facts)
        if not facts:
            _fly(c, b"data")
        at = c.next
        _only("finish", c, c.finish, may="closed waits flight next alarm")
        _sent(f"{name}. finish()", c, [_s(at, c.wanted, FIN | ACK, 8000 - len(c.received))], "Nothing of this stops a FIN")
        assert c.waits is (not c.ended), f"{name}: waits should be {not c.ended}; got {c.waits}"


def s37():
    for w in (5000, TOP - 1, TOP - 4, TOP + 1):
        for seq, data, flags, want in ((w, b"", FIN | ACK, True), (w - 3, b"abc", FIN | ACK, True), (w, b"", ACK, False), (w + 1, b"", FIN | ACK, False), (w, b"abc", FIN | ACK, False), (w - 1, b"", FIN | ACK, False)):
            c = _open(wanted=w % TOP)
            _ask("on_fin", c.on_fin, _t(seq, 1000, flags, data))
            what = f"We want number {w % TOP}. on_fin with {_short(_t(seq, 1000, flags, data))}:"
            assert c.ended is want, f"{what} ended should be {want}; got {c.ended}." + (" It is a FIN with exactly the number that we want." if want else "")
            _same(f"{what} wanted", c.wanted, (w + want) % TOP, "The FIN uses a number too" if want else "")
    c.ended, c.wanted = True, 5000
    c.on_fin(_t(5000, 1000, FIN | ACK))
    _same("wanted, after a FIN when their end was known already,", c.wanted, 5000)
    for name, flags, facts in (("a FIN with PSH", FIN | PSH | ACK, {}), ("a FIN, but the program has not read everything", FIN | ACK, {"received": b"abc"}), ("a FIN after ours", FIN | ACK, {"closed": True, "closing": True, "waits": True}), ("a FIN while our data is in flight", FIN | ACK, {"todo": b"x"})):
        c = _open(**facts)
        if "todo" in facts:
            _fly(c, b"data")
        _only("on_fin", c, c.on_fin, _t(5000, 1000, flags), may="ended wanted")
        assert c.ended is True, f"on_fin with {name}: ended should be True"
        _sent("on_fin", c, [], "on_segment sends the ACK")


def s38():
    def case(want, why, passed=0.0, flight=(), **facts):
        c = _open(**facts)
        _fly(c, *flight)
        c.heard, c.clock.now = 100.0, 100.0 + passed
        got = _ask("over", c.over)
        assert bool(got) is want, f"{why}: over() should be {want}; got {got!r}"
    case(False, "Nobody has closed")
    case(False, "Only we have closed", 1000, closed=True, waits=True)
    case(False, "Only they have closed", 1000, ended=True)
    case(False, "Both have closed, but our FIN is not confirmed", 1000, [FIN], closed=True, ended=True)
    case(True, "They closed first, and our FIN is confirmed. Nothing is left to do", 0, closed=True, ended=True)
    case(False, "We closed first, and heard something 59 seconds ago. Our last ACK may be lost", 59, closed=True, ended=True, waits=True)
    case(True, "We closed first, and heard nothing for 60 seconds", 60, closed=True, ended=True, waits=True)
    case(True, "The connection is dead", 0, [b"data"], dead="reset")
    case(False, "We closed first, but our FIN is not confirmed", 1000, [FIN], closed=True, ended=True, waits=True)
    case(True, "Both have closed. The program has not read everything, but the connection is not needed for that", 0, closed=True, ended=True, received=b"abc")


def s39():
    for name, c, segment, want in (("Our SYN is out. The RST confirms it", _new(), _t(0, 1001, RST | ACK), True), ("Our SYN is out. The RST has another ack", _new(), _t(0, 1000, RST | ACK), False), ("Our SYN is out. The RST has no ACK", _new(), _t(0, 1001, RST), False),
                                   ("The connection is open, and the RST has the number that we want", _open(), _t(5000, 0, RST), True), ("The connection is open, and the RST has a wrong number", _open(), _t(5001, 1000, RST), False), ("The connection is open. The RST has the right ack, but a wrong seq", _open(), _t(4999, 1000, RST | ACK), False),
                                   ("The connection is open, and the RST has the right seq and an ACK", _open(), _t(5000, 1000, RST | ACK), True)):
        if c.wanted is None:
            _fly(c, SYN)
        _ask("on_reset", c.on_reset, segment)
        assert c.dead == ("reset" if want else None), f"{name}: dead should be {'reset' if want else None!r}; got {c.dead!r}." + ("" if want else " Everybody could send such a segment.")
        _sent(f"{name}. on_reset", c, [], "Nobody answers a RST")
    for name, facts, segment, want in (("The number that we want is 0", {"wanted": 0}, _t(0, 0, RST), True), ("The number that we want is 0, and the RST has only the right ack", {"wanted": 0}, _t(9, 1004, RST | ACK), False), ("We have closed", {"closed": True}, _t(5000, 0, RST), True), ("Data is in flight, and the RST has only the right ack", {}, _t(9, 1004, RST | ACK), False), ("Data is in flight, and the RST has the right seq", {}, _t(5000, 0, RST), True)):
        c = _open(**facts)
        _fly(c, b"data")
        _only("on_reset", c, c.on_reset, segment, may="dead")
        assert c.dead == ("reset" if want else None), f"{name}: dead should be {'reset' if want else None!r}; got {c.dead!r}"
    c = _new(next=1001)
    c.on_reset(_t(0, 1002, RST | ACK))
    assert c.dead is None, "Our SYN is out, and next is 1001. A RST with ack 1002 is not right."


def s40():
    c = _open()
    first, _ = _fly(c, b"hello", b"you")
    c.wanted, c.received = 6000, b"x" * 100
    _ask("resend", c.resend)
    _sent("Two are in flight. Since then we got more, so now we want 6000. resend()", c, [first._replace(ack=6000, window=7900)], "The oldest one goes out, with what is true now in ack and window")
    assert [f.again for f in c.flight] == [True, False], f"Remember that the first was sent again: again should be [True, False]; got {[f.again for f in c.flight]}"
    assert len(c.flight) == 2 and c.next == 1008, "It has the same numbers as before, so it is not a new one in flight, and next does not change."
    c = _new()
    _fly(c, SYN)
    c.resend()
    _sent("resend() of a SYN, before we know their numbers,", c, [_s(1000, 0, SYN, 8000)])
    for w in (7001, 0):
        c.wanted = w
        c.resend()
        _sent(f"resend() of a SYN that went out without ACK. Now wanted is {w}. It", c, [_s(1000, w, SYN | ACK, 8000)], "Only None means: not known")
    for name, piece, facts in (("a FIN", FIN, {}), ("1000 bytes", b"x" * 1000, {}), ("data, and we want number 0", b"hello", {"wanted": 0}), ("10 bytes, of which 4 are confirmed", b"abcdefghij", {})):
        c = _open(**facts)
        first, = _fly(c, piece)
        if "4" in name:
            c.oldest += 4
        _only("resend", c, c.resend)
        _sent(f"In flight is {name}. resend()", c, [first], "The same seq, flags and data as the first time")


def s41():
    for timeout, want in ((0.2, 0.4), (1.0, 2.0), (3.7, 7.4), (29.0, 58.0), (30.0, 60.0), (31.0, 60.0), (60.0, 60.0)):
        c = _open(timeout=timeout, tries=3)
        _only("wait_longer", c, c.wait_longer, may="timeout")
        got = c.timeout
        assert isinstance(got, (int, float)) and abs(got - want) < 1e-9, f"The timeout was {timeout}. After wait_longer() it should be {want}; got {got!r}. Twice as long, but never more than 60"


def s42():
    from connection import TRIES
    for name, pieces in (("two pieces of data", (b"hello", b"you")), ("a SYN", (SYN,)), ("a FIN", (FIN,))):
        c = _new(timeout=0.5) if SYN in pieces else _open(timeout=0.5)
        called = []
        c.slower, c.probe = lambda silence: called.append(("slower", silence)), lambda: called.append("probe")
        flying = _fly(c, *pieces)
        c.alarm, c.clock.now = 100.5, 100.4
        _ask("on_time", c.on_time)
        _sent("The alarm is at 100.5, and it is 100.4. on_time()", c, [])
        now, timeout = 100.5, 0.5
        for i in range(1, TRIES + 1):
            c.clock.now = now
            _ask("on_time", c.on_time)
            _sent(f"In flight: {name}. The alarm rings, and tries was {i - 1}. on_time()", c, flying[:1], "Send the oldest again, and only that")
            _same("tries after it", c.tries, i)
            assert called == [("slower", True)] * i, f"Call later(self.slower, True) each time when you repeat. The calls so far, after {i}: {_short(called)}"
            timeout = min(60, 2 * timeout)
            _same("timeout after it", float(c.timeout), float(timeout), "Call self.wait_longer()")
            now += timeout
            assert abs(c.alarm - now) < 1e-6, f"The timeout is {timeout} now, and it is {c.clock.now}, so the next alarm is at {now}; got {c.alarm}"
            c.clock.now = now - 0.01
            c.on_time()
            _sent("on_time() a little before the next alarm", c, [])
        _same("flight after all this", [f.segment for f in c.flight], flying, "They are still not confirmed")
        _same(f"dead after {TRIES} tries", c.dead, None)
        c.clock.now = now
        c.on_time()
        _same(f"dead, when the alarm rings after {TRIES} tries,", c.dead, "no answer")
        _sent("on_time() after giving up", c, [])
        c.clock.now += 1000
        c.on_time()
        _sent("on_time() for a dead connection", c, [])
    c = _open(dead="reset")
    _fly(c, b"hello")
    c.on_time()
    _sent("on_time() for a connection that was reset, with something in flight", c, [])
    c = _open(heard=100.0)
    called = []
    c.slower, c.probe = lambda silence: called.append("slower"), lambda: called.append("probe")
    c.clock.now = 5000
    _only("on_time, if nothing is in flight,", c, c.on_time, may="alarm")
    _sent("Nothing is in flight. on_time()", c, [])
    assert called == ["probe"], f"Nothing is in flight: call later(self.probe), and nothing else; the calls were {called}"
    assert c.alarm == 5001, f"Nothing is in flight: the next alarm is one timeout later, at 5001; got {c.alarm}"


def s43():
    for times in ([0.1], [0.1] * 30, [0.1, 0.5, 0.1, 0.3], [2.0, 2.2, 1.7], [0.01] * 5, [1.0, 0.1, 0.1, 0.1]):
        c = _open()
        usual = spread = None
        for i, t in enumerate(times):
            _ask("measure", c.measure, t)
            if usual is None:
                usual, spread = t, t / 2
            else:
                spread = 3 / 4 * spread + abs(t - usual) / 4
                usual = 7 / 8 * usual + t / 8
            for name, want in (("usual", usual), ("spread", spread), ("timeout", max(0.2, usual + 4 * spread))):
                got = getattr(c, name)
                assert isinstance(got, (int, float)) and abs(got - want) < 1e-9, f"After answers that took {times[:i + 1]} seconds, {name} should be {want:.6g}; got {got if got is None else format(got, '.6g')}. A difference is never negative, and spread moves before usual"


def s44():
    c = _open(window=0, todo=b"hello")
    _ask("probe", c.probe)
    _sent("They have no room, and 5 bytes wait in todo. probe()", c, [_s(1000, 5000, PSH | ACK, 8000, b"h")], "One byte, so that they have to answer")
    _same("todo after it", c.todo, b"ello")
    for name, c in (("There is nothing in todo", _open(window=0)), ("They have room", _open(window=100, todo=b"hello")), ("We do not know their numbers yet", _new(todo=b"hello"))):
        kept = c.todo
        _ask("probe", c.probe)
        _sent(f"{name}. probe()", c, [])
        _same(f"{name}: todo after probe()", c.todo, kept)
    for name, facts in (("The number that we want is 0", {"wanted": 0}), ("The program has called close()", {"closing": True}), ("Their end has come", {"ended": True})):
        c = _open(window=0, todo=b"hello", **facts)
        _only("probe", c, c.probe, may="todo flight next alarm")
        _sent(f"{name}. They have no room, and 5 bytes wait. probe()", c, [_s(1000, c.wanted, PSH | ACK, 8000, b"h")])


def s45():
    for speed, enough, confirmed, want in ((2000.0, 1e9, 1000, 3000), (2000.0, 1e9, 300, 2300), (2000.0, 1e9, 5000, 3000), (4000.0, 4000.0, 1000, 4250), (10000.0, 4000.0, 1000, 10100), (10000.0, 4000.0, 10, 10100), (3999.0, 4000.0, 1000, 4999)):
        c = _open(speed=speed, enough=enough)
        _ask("faster", c.faster, confirmed)
        assert abs(c.speed - want) < 1e-6, f"speed is {speed:g}, enough is {enough:g}, and {confirmed} bytes were confirmed. After faster, speed should be {want}; got {c.speed}"
        _same("enough after faster", c.enough, enough)


def s46():
    for flying, silence, enough, speed in ((8, True, 4000, 1000), (8, False, 4000, 4000), (5, False, 2500, 2500), (3, True, 2000, 1000), (1, False, 2000, 2000), (4, True, 2000, 1000)):
        c = _open(TOP - 1500, speed=9000.0)
        _fly(c, *[b"x" * 1000] * flying)
        c.enough = 1000.0
        _only("slower", c, c.slower, silence, may="hole enough speed")
        what = f"{flying * 1000} bytes are on their way, and something was lost. slower({silence}):"
        assert c.enough == enough, f"{what} enough should be {enough}, half of them, but at least 2 * MSS; got {c.enough}"
        assert c.speed == speed, f"{what} speed should be {speed}; got {c.speed}"
        _same(f"{what} hole", c.hole, c.next, "All that is on its way now may be lost")


def s47():
    c = _open(speed=9000.0)
    first = _fly(c, *[b"x" * 1000] * 6)[0]
    same = _t(5000, 1000)
    for i in (1, 2):
        _ask("on_repeat", c.on_repeat, same)
        _sent(f"The same ack, {i} of 3. on_repeat", c, [], "It may only be late")
    for name, other in (("another ack", _t(5000, 999)), ("data", _t(5000, 1000, ACK, b"data")), ("a FIN", _t(5000, 1000, FIN | ACK))):
        c.on_repeat(other)
        _sent(f"A segment with {name}. on_repeat", c, [], "It does not count")
    _same("repeats after two that count", c.repeats, 2)
    c.on_repeat(same)
    _sent("The same ack, 3 of 3. on_repeat", c, [first], "Now it is lost, very probably. Send the oldest again")
    _same("hole after that", c.hole, 7000, "self.slower sets it")
    assert (c.enough, c.speed) == (3000, 3000), f"Call slower(False): 6000 bytes were on their way, so enough and speed should be 3000; got {c.enough} and {c.speed}"
    for _ in range(4):
        c.on_repeat(same)
    _sent("Four more. on_repeat", c, [], "One repair at a time")
    assert c.speed == 3000, f"speed should still be 3000 after them; got {c.speed}"
    c.repeats = 0
    for _ in range(3):
        c.on_repeat(same)
    _sent("Three new ones during a repair. on_repeat", c, [])
    c = _open()
    for _ in range(5):
        _ask("on_repeat, if nothing is in flight,", c.on_repeat, same)
    _sent("Nothing is in flight, and the same ack comes 5 times. on_repeat", c, [], "Nothing is missing")
    _same("repeats, if nothing is in flight,", c.repeats, 0)
    for name, start, facts in (("hole is 0", 1000, {"hole": 0}), ("We have sent our FIN", 1000, {"closed": True, "closing": True})):
        c = _open(start, **facts)
        _fly(c, b"one", b"two")
        for i in range(3):
            _only("on_repeat", c, c.on_repeat, same, may="repeats hole enough speed")
        _sent(f"{name}. The same ack, three times. on_repeat", c, [] if "hole" in facts else [c.flight[0].segment], "Only None means that there is no repair" if "hole" in facts else "")


def s48():
    for start in (1000, TOP - 2500):
        c = _open(start, repeats=5)
        flying = _fly(c, *[b"x" * 1000] * 4)
        c.hole, c.next = c.next, (c.next + 1000) % TOP          # one more was sent later
        c.oldest, c.flight = (start + 1000) % TOP, c.flight[1:]
        assert _only("fill_hole", c, c.fill_hole, may="repeats") is True, "A part is confirmed, but not all up to hole: one more is missing. Return True."
        _sent("A part is confirmed, but not all up to hole. fill_hole()", c, [flying[1]], "Do not wait for the alarm. Send the oldest again")
        _same("repeats after fill_hole", c.repeats, 0)
        _same("hole, while something is missing,", c.hole, (start + 4000) % TOP)
        c.next = (c.next + 1000) % TOP
        c.oldest, c.flight, c.repeats = c.hole, [], 2
        assert _ask("fill_hole after the repair", c.fill_hole) is False, "All up to hole is confirmed, so the repair is done. Return False."
        _same("hole after the repair", c.hole, None)
        _same("repeats after the repair", c.repeats, 0)
        _sent("The repair is done. fill_hole()", c, [])
        c.hole, c.oldest = (start + 4000) % TOP, (start + 5000) % TOP
        assert _ask("fill_hole, when one ack has confirmed more than the hole,", c.fill_hole) is False, "One ack can jump over hole. The repair is done then too. Return False."
        _same("hole after an ack that jumped over it", c.hole, None)
        c.repeats = 2
        assert c.fill_hole() is False, "There was no hole. Return False."
        _same("repeats after fill_hole without a hole", c.repeats, 0, "Something new was confirmed, so count from 0")
    c = _open(speed=4000.0)
    flying = _fly(c, *[b"x" * 1000] * 4)
    c.oldest, c.flight, c.hole = 3000, c.flight[2:], 2500
    assert _only("fill_hole", c, c.fill_hole, may="repeats hole") is False, "All up to hole is confirmed. What is in flight was sent later. Return False."
    _same("hole after it", c.hole, None)
    _sent("The repair is done, and newer segments are in flight. fill_hole()", c, [])
    assert c.fill_hole() is False, "There is no hole, although something is in flight. Return False."
    c.hole = 3500
    c.flight[0].again = True
    assert _ask("fill_hole", c.fill_hole) is True, "hole is 500 bytes away, so something is missing. Return True."
    _sent("hole is 500 bytes away, and the oldest was sent twice already. fill_hole()", c, [flying[2]], "It can get lost again")


# --- stack.py --------------------------------------------------------------------

class _World:
    now, random = 100.0, Random(5)


def _stack():
    from stack import Stack
    card = _Card(M1, B, "10.0.1.0/24")
    stack = Stack(_World(), [card])
    stack.macs.update({A: M3, "10.0.1.5": M2})
    return stack, card


def _tcp(sender, to, s):
    return Packet(sender, to, TCP, _segment(sender, to, s))


def _tcp_out(what, card, want, why=""):
    got, card.out[:] = list(card.out), []
    assert len(got) == len(want), f"{what}: it should send {_short(want) if want else 'nothing'}; it sent {len(got)} packets. {why}"
    for (_, p), (to, s) in zip(got, want):
        d = p.data
        a, b, seq, ack, _, flags, window, _, _ = struct.unpack(">HHIIBBHHH", d[:20])
        _same(f"{what}: it sends a Segment", Segment(a, b, seq, ack, flags, window, d[20:]), s, why)
        assert p == _tcp(B, to, s)._replace(ttl=64), f"{what}: the packet should go from {B} to {to}, with the right checksum; got {_short(p)}"


def s49():
    stack, card = _stack()
    for s, want in ((Segment(50000, 81, 7000, 0, SYN, 8000), Segment(81, 50000, 0, 7001, RST | ACK, 0)), (Segment(50000, 81, 7000, 1234, ACK, 8000, b"hello"), Segment(81, 50000, 1234, 0, RST, 0)), (Segment(9, 81, TOP - 1, 0, SYN, 8000), Segment(81, 9, 0, 0, RST | ACK, 0)),
                    (Segment(9, 81, 50, 0, FIN, 8000, b"abc"), Segment(81, 9, 0, 54, RST | ACK, 0)), (Segment(9, 81, 50, 77, FIN | ACK, 8000), Segment(81, 9, 77, 0, RST, 0)), (Segment(9, 81, 50, 0, ACK, 8000), Segment(81, 9, 0, 0, RST, 0))):
        _ask("refuse", stack.refuse, _tcp(A, B, s), s)
        _tcp_out(f"refuse of {_short(s)}", card, [(A, want)])
    for flags in (RST, RST | ACK):
        s = Segment(50000, 81, 1, 2, flags, 0)
        stack.refuse(_tcp(A, B, s), s)
        _tcp_out("refuse of a RST", card, [], "Two computers would send it to each other for ever")


def s50():
    stack, card = _stack()
    seen = []
    stack.servers = {80: lambda c: seen.append((80, c)), 81: lambda c: seen.append((81, c))}

    class Fake:
        app = None

        def __init__(self):
            self.got = []

        def on_segment(self, s):
            self.got.append(s)
    keys = [(80, A, 5000), (80, A, 5001), (80, "10.0.1.5", 5000), (90, A, 5000)]
    fakes = {key: Fake() for key in keys}
    stack.connections = dict(fakes)
    for key in keys:
        s = Segment(key[2], key[0], 1, 2, ACK, 3, b"x")
        _ask("on_tcp", stack.on_tcp, _tcp(key[1], B, s))
        got = [k for k in keys if fakes[k].got]
        assert got == [key] and fakes[key].got == [s], f"A segment from {key[1]}, port {key[2]}, to our port {key[0]}. The connection {key} should get it; it went to {got or 'none'}. All three count."
        fakes[key].got.clear()
    s = Segment(5000, 80, 7, 0, SYN, 8000)
    stack.on_tcp(_tcp(A, B, s))
    assert fakes[80, A, 5000].got == [s] and len(stack.connections) == 4, "A SYN for a connection that exists goes to it. Do not make a new one."
    fakes[90, A, 5000].got.clear()
    fakes[90, A, 5000].app = lambda c: seen.append(("app", c)) if c.got else None
    stack.on_tcp(_tcp(A, B, Segment(5000, 90, 1, 2, ACK, 3)))
    assert seen == [("app", fakes[90, A, 5000])], "After on_segment, call connection.app(connection), if there is an app."
    _tcp_out("Segments for connections that exist", card, [])
    seen.clear()
    for port in (81, 80):
        s = Segment(6000, port, 7000, 0, SYN, 4000)
        stack.on_tcp(_tcp(A, B, s))
        c = stack.connections.get((port, A, 6000))
        assert c, f"A SYN for the server at port {port}: the key ({port}, {A!r}, 6000) should be in connections. Use self.make."
        assert c.wanted == 7001, "The new connection should get the SYN too: call its on_segment."
        assert seen and seen[-1] == (port, c), f"The app of the new connection should be servers[{port}], and it is called after each segment."
        assert card.out, "The new connection should answer the SYN."
        card.out.clear()
    for name, s, refuse in (("a SYN for port 99, where no server waits", Segment(6000, 99, 7000, 0, SYN, 1), True), ("data for port 80 from a connection that we do not know", Segment(6001, 80, 1, 2, ACK, 1, b"x"), True), ("SYN + ACK that nobody asked for", Segment(6001, 80, 1, 2, SYN | ACK, 1), True), ("SYN + RST", Segment(6001, 80, 1, 2, SYN | RST, 1), False)):
        count = len(stack.connections)
        _ask(f"on_tcp with {name}", stack.on_tcp, _tcp(A, B, s))
        assert len(stack.connections) == count, f"{name}: this must not make a connection."
        assert len(card.out) == refuse, f"{name}: call self.refuse(packet, segment), once; {len(card.out)} packets were sent."
        card.out.clear()
    broken = _tcp(A, B, Segment(5000, 99, 1, 2, ACK, 3, b"abc"))
    _ask("on_tcp with a broken segment", stack.on_tcp, broken._replace(data=broken.data[:-1] + b"x"))
    _tcp_out("on_tcp with a broken segment", card, [], "Ignore it. Nobody knows what it was")
    stack, card = _stack()
    stack.servers = {80: None, 81: seen.append}
    made = []

    def make(port, ip, to_port, app):
        c = stack.connections[port, ip, to_port] = Fake()
        c.app, c.dead = app, "reset"
        made.append(c)
        return c
    stack.make = make
    for port, flags, what in ((80, SYN, "a SYN for a server without a function (None)"), (81, SYN | 0xC0, "a SYN with two more flags, 0xC0, as Linux may send it")):
        s = Segment(6000, port, 7000, 0, flags, 4000)
        _ask(f"on_tcp with {what}", stack.on_tcp, _tcp(A, B, s))
        assert len(made) == port - 79, f"on_tcp with {what}: it should make a connection. Look only at SYN, ACK and RST, and if the port is in servers."
        assert made[-1].got == [s], f"on_tcp with {what}: the new connection should get it once; it got {len(made[-1].got)}"
    assert seen[-1:] == made[-1:], "Call the app after on_segment, also if the connection is dead now. The program wants to know."


def s51():
    stack, card = _stack()
    calls = []
    app = calls.append
    c = _ask("connect", stack.connect, A, 80, app)
    ports = [key for key in stack.connections]
    assert len(ports) == 1 and stack.connections[ports[0]] is c and ports[0][1:] == (A, 80), f"connect should return the connection that self.make has put into connections; the keys are {ports}"
    assert 50000 <= ports[0][0] < 65536, f"Take a port from 50000 to 65535; got {ports[0][0]}"
    assert c.app is app, "The connection should get the app."
    assert not calls, "Nothing has happened yet, so do not call the app."
    _tcp_out("connect", card, [(A, Segment(ports[0][0], 80, c.oldest, 0, SYN, 8000))], "A connection begins with a SYN")
    for _ in range(20):
        stack.connect(A, 80)
    assert len(stack.connections) == 21, f"21 connections to the same server need 21 ports; there are {len(stack.connections)} connections"
    card.out.clear()
    gone = next(iter(stack.connections))
    del stack.connections[gone]
    stack.connect(A, 80)
    assert len(stack.connections) == 21, "Do not take a port that is in use for this ip and port."
    for key in [(p, A, 443) for p in range(50000, 65536) if p != 65535]:
        stack.connections[key] = None
    _ask("connect, when only one port is left,", stack.connect, A, 443)
    assert stack.connections.get((65535, A, 443)), "Only port 65535 was free for this server. Look until you find it."


def s52():
    stack, card = _stack()

    class Fake:
        def __init__(self, over, rings=False):
            self.gone, self.rings, self.calls = over, rings, 0

        def on_time(self):
            self.calls += 1
            self.gone = self.gone or self.rings

        def over(self):
            return self.gone
    a, b, c, d = Fake(False), Fake(True), Fake(False), Fake(False, True)
    stack.connections = {(1, A, 2): a, (3, A, 4): b, (5, A, 6): c, (7, A, 8): d}
    _ask("tick", stack.tick)
    assert a.calls == c.calls == d.calls == 1, f"tick should call on_time once for each connection; got {[x.calls for x in (a, b, c, d)]}"
    assert (3, A, 4) not in stack.connections, "A connection that is over() should be gone."
    assert (7, A, 8) not in stack.connections, "This one gave up in on_time, so it is over() after it. Look at the alarms first, then forget."
    assert stack.connections == {(1, A, 2): a, (5, A, 6): c}, f"The others should stay; the keys are {list(stack.connections)}"
    _ask("tick without connections", _stack()[0].tick)


# --- web.py ----------------------------------------------------------------------

def s53():
    from web import read_request
    for data, want in ((b"GET / HTTP/1.1\r\nHost: x\r\n\r\n", "/"), (b"GET /a/b?c=d HTTP/1.1\r\n\r\n", "/a/b?c=d"), (b"GET /x HTTP/1.0\r\nA: b\r\nC: GET /y z\r\n\r\nmore", "/x"),
                       (b"", None), (b"GET /", None), (b"GET / HTTP/1.1\r\nHost: x\r\n", None), (b"GET / HTTP/1.1\r\n", None), (b"GET / HTTP/1.1\r\nHost: x\r\n\r", None),
                       (b"POST / HTTP/1.1\r\n\r\n", ""), (b"hello\r\n\r\n", ""), (b"\r\n\r\n", ""), (b"GET /\r\n\r\n", ""), (b"\xff\xfe\r\n\r\n", ""), (b"GET /a b HTTP/1.1\r\n\r\n", ""), (b"GET  / HTTP/1.1\r\n\r\n", ""), (b"GET /a\tb HTTP/1.1\r\n\r\n", "/a\tb"), (b"get / HTTP/1.1\r\n\r\n", ""), (b"FORGET / HTTP/1.1\r\n\r\n", ""), (b"GET cats please\r\n\r\n", "cats")):
        _same(f"read_request({data!r})", _ask(f"read_request({data!r})", read_request, data), want, "" if want else "The empty line has not come yet" if want is None else "It is complete, but it is no GET with three words")
    for data in (b"GET /\xff HTTP/1.1\r\n\r\n", b"GET / HTTP/1.1\r\nName: \xff\xe9\r\n\r\n"):
        got = _ask(f"read_request({data!r})", read_request, data)
        assert isinstance(got, str) and got.startswith("/"), f"read_request({data!r}) should be the path as text, whatever the strange byte becomes; got {got!r}"


def s54():
    from web import answer
    pages = {"/": b"<h1>Hello</h1>", "/long": bytes(range(256)) * 20, "/empty": b""}
    kept = dict(pages)
    for path in (*kept, "/no", ""):
        body = kept.get(path, b"There is no such page.\n")
        got = _ask("answer", answer, pages, path)
        assert isinstance(got, bytes), f"answer should return bytes; got {_short(got)}"
        head, empty, rest = got.partition(b"\r\n\r\n")
        assert empty, f"answer(pages, {path!r}): an empty line, \\r\\n\\r\\n, should come after the head; got {_short(got)}"
        lines = head.decode("latin-1").split("\r\n")
        _same(f"answer(pages, {path!r}): the first line", lines[0], "HTTP/1.1 200 OK" if path in kept else "HTTP/1.1 404 Not Found")
        for line in (f"Content-Length: {len(body)}", "Connection: close"):
            assert line in lines[1:], f"answer(pages, {path!r}): the line {line!r} should be in the head; got {lines[1:]}"
        _same(f"answer(pages, {path!r}): what comes after the empty line", rest, body)
        assert pages == kept, "answer should not change pages."


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 55)]
