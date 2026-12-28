"""Functions written another way: (kind, description, file, target, stage, change).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
A change is a new body, or a pair (text in the function, new text).
"""

V = []


def _for(file, target, stage):
    def add(kind, about, *change):
        V.append((kind, about, file, target, stage, change if len(change) == 2 else change[0]))
    return add


a = _for("frames.py", "write_frame", 1)
a("W", "sender first", ("mac_bytes(frame.to) + mac_bytes(frame.sender)", "mac_bytes(frame.sender) + mac_bytes(frame.to)"))
a("W", "small end first", ('to_bytes(2, "big")', 'to_bytes(2, "little")'))
a("W", "not filled up", ('.ljust(60, b"\\0")', ""))
a("W", "filled up with spaces", ('b"\\0"', 'b" "'))
a("W", "zeros in front", ("ljust", "rjust"))
a("W", "only the data is filled up", ('(head + frame.data).ljust(60, b"\\0")', 'head + frame.data.ljust(60, b"\\0")'))
a("W", "filled up to 64", ("60", "64"))
a("W", "cut at 60", ('.ljust(60, b"\\0")', '.ljust(60, b"\\0")[:60]'))
a("W", "kind is always IP", ("frame.kind", "0x0800"))
a("C", "with a sum", 'raw = b"".join([mac_bytes(frame.to), mac_bytes(frame.sender), bytes(divmod(frame.kind, 256)), frame.data])\nreturn raw + bytes(max(0, 60 - len(raw)))')
a = _for("frames.py", "read_frame", 2)
a("W", "one too few is fine", ("< 14", "< 13"))
a("W", "14 are too few", ("< 14", "<= 14"))
a("W", "zeros are cut", ("data[14:]", 'data[14:].rstrip(b"\\0")'))
a("W", "only 60 bytes", ("data[14:]", "data[14:60]"))
a("W", "sender and receiver exchanged", ("mac_text(data[:6]), mac_text(data[6:12])", "mac_text(data[6:12]), mac_text(data[:6])"))
a("W", "bytes as addresses", ("mac_text(data[:6])", "data[:6]"))
a("W", "short ones are not noticed", ("len(data) < 14", "not data"))
a("W", "small end first", ('"big"', '"little"'))
a("C", "with struct", 'import struct\nif len(data) >= 14:\n    to, sender, kind = struct.unpack(">6s6sH", data[:14])\n    return Frame(mac_text(to), mac_text(sender), kind, data[14:])\nreturn None')
a = _for("frames.py", "write_arp", 3)
a("W", "always a question", ("arp.kind.to_bytes(2, \"big\")", "b'\\0\\1'"))
a("W", "kind in one byte", ("to_bytes(2", "to_bytes(1"))
a("W", "without the head", ("ARP_HEAD + ", ""))
a("W", "ip first", ("mac_bytes(arp.mac) + ip_bytes(arp.ip)", "ip_bytes(arp.ip) + mac_bytes(arp.mac)"))
a("W", "the two exchanged", "return (ARP_HEAD + arp.kind.to_bytes(2, 'big') + mac_bytes(arp.to_mac) + ip_bytes(arp.to_ip) + mac_bytes(arp.mac) + ip_bytes(arp.ip))")
a("W", "nobody as receiver", ("mac_bytes(arp.to_mac)", "bytes(6)"))
a("C", "with join", 'return b"".join([ARP_HEAD, bytes([0, arp.kind]), mac_bytes(arp.mac), ip_bytes(arp.ip), mac_bytes(arp.to_mac), ip_bytes(arp.to_ip)])')
a = _for("frames.py", "read_arp", 4)
a("W", "the head is not looked at", (" or data[:6] != ARP_HEAD", ""))
a("W", "only two bytes of the head", ("data[:6] != ARP_HEAD", "data[:2] != ARP_HEAD[:2]"))
a("W", "only 28 bytes", ("< 28", "!= 28"))
a("W", "short ones", ("len(data) < 28 or ", ""))
a("W", "kind of the address", ("data[6:8]", "data[2:4]"))
a("W", "the rest in to_ip", ("data[24:28]", "data[24:]"))
a("W", "27 are enough", ("< 28", "< 27"))
a("C", "with struct", 'import struct\nif len(data) < 28 or not data.startswith(ARP_HEAD):\n    return None\nkind, a, b, c, d = struct.unpack(">H6s4s6s4s", data[6:28])\nreturn Arp(kind, mac_text(a), ip_text(b), mac_text(c), ip_text(d))')

a = _for("packets.py", "checksum", 5)
a("W", "folded once", ("while total", "if total"))
a("W", "the rest is thrown away", ("(total & 0xFFFF) + (total >> 16)", "total & 0xFFFF"))
a("W", "not turned around", ("0xFFFF - total", "total"))
a("W", "a last byte is ignored", ('data += b"\\0"', 'data = data[:-1]'))
a("W", "zero before the last byte", ('data += b"\\0"', 'data = data[:-1] + b"\\0" + data[-1:]'))
a("W", "small end first", ('f">', 'f"<'))
a("W", "minus instead of 0", ("0xFFFF - total", "~total"))
a("W", "single bytes", "total = sum(data)\nwhile total > 0xFFFF:\n    total = (total & 0xFFFF) + (total >> 16)\nreturn 0xFFFF - total")
a("W", "0 becomes 0xFFFF", ("0xFFFF - total", "0xFFFF - total or 0xFFFF"))
a("C", "with a loop", "total = 0\nfor i in range(0, len(data), 2):\n    total += int.from_bytes(data[i:i + 2].ljust(2, b'\\0'), 'big')\n    total = (total & 0xFFFF) + (total >> 16)\nreturn total ^ 0xFFFF")
a = _for("packets.py", "write_packet", 6)
a("W", "without a checksum", ("checksum(head)", "(0)"))
a("W", "checksum with the data", ("checksum(head)", "checksum(head + packet.data)"))
a("W", "length of the data", ("20 + len(packet.data)", "len(packet.data)"))
a("W", "ttl always 64", ("packet.ttl", "64"))
a("W", "sender and receiver exchanged", ("ip_bytes(packet.sender), ip_bytes(packet.to)", "ip_bytes(packet.to), ip_bytes(packet.sender)"))
a("W", "the head is longer", ("head[12:]", "head[10:]"))
a("W", "always udp", ("packet.protocol", "17"))
a("W", "without 0x4000", ("0x4000", "0"))
a("C", "made twice", "def head(total):\n    return struct.pack(HEAD, 69, 0, 20 + len(packet.data), 0, 0x4000, packet.ttl, packet.protocol, total, ip_bytes(packet.sender), ip_bytes(packet.to))\nreturn head(checksum(head(0))) + packet.data")
a = _for("packets.py", "read_packet", 7)
a("W", "zeros at the end stay", ("data[size:length]", "data[size:]"))
a("W", "head always 20", ("data[0] % 16 * 4", "20"))
a("W", "options are data", ("data[size:length]", "data[20:length]"))
a("W", "checksum not looked at", (" or checksum(data[:size])", ""))
a("W", "checksum of 20 bytes", ("checksum(data[:size])", "checksum(data[:20])"))
a("W", "checksum of everything", ("checksum(data[:size])", "checksum(data)"))
a("W", "version not looked at", (" or data[0] >> 4 != 4", ""))
a("W", "length not looked at", ("not size <= length <= len(data)", "size > len(data)"))
a("W", "less than the head", ("size <= length <= len(data)", "length <= len(data)"))
a("W", "small heads", ("size < 20 or ", ""))
a("W", "short ones", ("len(data) < 20 or ", ""))
a("W", "ttl one less", ("data[8])", "data[8] - 1)"))
a("C", "with struct", "if len(data) < 20:\n    return None\nfirst, _, length, _, _, ttl, protocol, _, sender, to = struct.unpack(HEAD, data[:20])\nsize = (first & 15) << 2\nif first >> 4 != 4 or size < 20 or length < size or length > len(data):\n    return None\nif checksum(data[:size]) != 0:\n    return None\nreturn Packet(ip_text(sender), ip_text(to), protocol, data[size:length], ttl)")
a = _for("packets.py", "inside", 8)
a("W", "text", "start, bits = net.split('/')\nreturn ip.split('.')[:int(bits) // 8] == start.split('.')[:int(bits) // 8]")
a("W", "always 24", ("32 - int(bits)", "8"))
a("W", "text begins the same", "return ip.startswith(net.split('.0')[0])")
a("W", "bits from the right", ("32 - int(bits)", "int(bits)"))
a("W", "the net must be given exactly", (">> other == int.from_bytes(ip_bytes(start), \"big\") >> other", ">> other << other == int.from_bytes(ip_bytes(start), 'big')"))
a("W", "one bit too few", ("32 - int(bits)", "min(32, 33 - int(bits))"))
a("C", "with bits as text", "start, bits = net.split('/')\na, b = (''.join(f'{x:08b}' for x in ip_bytes(t)) for t in (ip, start))\nreturn a[:int(bits)] == b[:int(bits)]")
a("C", "with ipaddress", "import ipaddress\nreturn ipaddress.ip_address(ip) in ipaddress.ip_network(net, strict=False)")
a = _for("packets.py", "best_route", 9)
a("W", "the first one", "return next((r for r in routes if inside(ip, r.net)), None)")
a("W", "the last one", "fits = [r for r in routes if inside(ip, r.net)]\nreturn fits[-1] if fits else None")
a("W", "the largest net", ("max(", "min("))
a("W", "bits as text", ('int(route.net.split("/")[1])', 'route.net.split("/")[1]'))
a("W", "the longest text", ('int(route.net.split("/")[1])', "len(route.net)"))
a("W", "stops without a route", (", default=None", ""))
a("W", "only the next step", "fits = [r for r in routes if inside(ip, r.net)]\nbest = max(fits, key=lambda r: int(r.net.split('/')[1]), default=None)\nreturn best and best.via")
a("C", "with a loop", "best, most = None, -1\nfor r in routes:\n    bits = int(r.net.rpartition('/')[2])\n    if bits > most and inside(ip, r.net):\n        best, most = r, bits\nreturn best")

a = _for("messages.py", "write_ping", 10)
a("W", "checksum of the head", ("checksum(whole)", "checksum(whole[:8])"))
a("W", "without a checksum", ("checksum(whole)", "(0)"))
a("W", "id and number exchanged", ("ping.id, ping.number", "ping.number, ping.id"))
a("W", "always an echo", ("ping.kind", "8"))
a("W", "data twice", ("whole[4:]", "whole[4:] + ping.data"))
a("C", "made twice", "def make(total):\n    return struct.pack('>BBHHH', ping.kind, 0, total, ping.id, ping.number) + ping.data\nreturn make(checksum(make(0)))")
a = _for("messages.py", "read_ping", 11)
a("W", "checksum not looked at", (" or checksum(data)", ""))
a("W", "short ones", ("len(data) < 8 or ", ""))
a("W", "8 are too few", ("< 8", "<= 8"))
a("W", "checksum of the head", ("checksum(data)", "checksum(data[:8])"))
a("W", "only echo and reply", ("return Ping(", "return None if kind not in (0, 8) else Ping("))
a("C", "with slices", "if len(data) >= 8 and checksum(data) == 0:\n    return Ping(data[0], int.from_bytes(data[4:6], 'big'), int.from_bytes(data[6:8], 'big'), data[8:])")
a = _for("messages.py", "port_checksum", 12)
a("W", "without the addresses", ("ip_bytes(sender) + ip_bytes(to) + ", ""))
a("W", "only the receiver", ("ip_bytes(sender) + ", ""))
a("W", "without the length", ('struct.pack(">HH", protocol, len(data))', 'struct.pack(">H", protocol)'))
a("W", "always udp", ("protocol, len", "17, len"))
a("W", "length with 12 more", ("len(data))", "len(data) + 12)"))
a("W", "data not counted", (" + data)", ")"))
a("C", "other order", 'return checksum(struct.pack(">HH", len(data), protocol) + ip_bytes(to) + ip_bytes(sender) + data)')
a = _for("messages.py", "write_datagram", 13)
a("W", "0 stays 0", (" or 0xFFFF", ""))
a("W", "length of the data", ("8 + len", "len"))
a("W", "checksum without the ports", ('head + b"\\0\\0" + datagram.data', 'datagram.data'))
a("W", "checksum without data", ('b"\\0\\0" + datagram.data', 'b"\\0\\0"'))
a("W", "ports exchanged", ("datagram.from_port, datagram.to_port", "datagram.to_port, datagram.from_port"))
a("W", "as tcp", ("UDP", "6"))
a("W", "without a checksum", ("port_checksum(sender, to, UDP, head + b\"\\0\\0\" + datagram.data) or 0xFFFF", "0"))
a("C", "made twice", "def make(total):\n    return struct.pack('>HHHH', *datagram[:2], len(datagram.data) + 8, total) + datagram.data\nreturn make(port_checksum(sender, to, UDP, make(0)) or 65535)")
a = _for("messages.py", "read_datagram", 14)
a("W", "a checksum of 0 is wrong", ("total and port_checksum", "port_checksum"))
a("W", "checksum not looked at", (" or total and port_checksum(packet.sender, packet.to, UDP, data[:length])", ""))
a("W", "what comes after belongs to it", ("data[8:length]", "data[8:]"))
a("W", "checksum with what comes after", ("data[:length])", "data)"))
a("W", "length not looked at", ("not 8 <= length <= len(data) or ", ""))
a("W", "small lengths", ("8 <= length", "0 <= length"))
a("W", "short ones", ("len(data) < 8", "not data"))
a("W", "addresses exchanged is fine, one is not used", ("packet.sender, packet.to", "packet.sender, packet.sender"))
a("C", "with several ifs", "data = packet.data\nif len(data) < 8:\n    return None\na, b, n, total = struct.unpack('>4H', data[:8])\nif n < 8 or n > len(data):\n    return None\ndata = data[:n]\nif total != 0:\n    if port_checksum(packet.sender, packet.to, packet.protocol, data) != 0:\n        return None\nreturn Datagram(a, b, data[8:])")

a = _for("host.py", "Host.hand_over", 15)
a("W", "never asks", ("            self.transmit(card, EVERYBODY, ARP, write_arp(Arp(QUESTION, card.mac, card.ip, NOBODY, ip)))\n", ""))
a("W", "the packet is lost", ("            self.waiting.setdefault(ip, []).append(packet)\n", ""))
a("W", "only the last one waits", ("self.waiting.setdefault(ip, []).append(packet)", "self.waiting[ip] = [packet]"))
a("W", "waits for the end", ("setdefault(ip, [])", "setdefault(packet.to, [])"))
a("W", "asks for the end", ("NOBODY, ip)", "NOBODY, packet.to)"))
a("W", "the sender of the packet asks", ("card.mac, card.ip, NOBODY", "card.mac, packet.sender, NOBODY"))
a("W", "asks only the first time", ("            self.waiting.setdefault(ip, []).append(packet)\n", "            self.waiting.setdefault(ip, []).append(packet)\n            if len(self.waiting[ip]) > 1:\n                return\n"))
a("W", "asks with its own card", ("self.transmit(card, EVERYBODY", "self.transmit(self.cards[0], EVERYBODY"))
a("W", "mac of the end", ("self.macs[ip]", "self.macs.get(packet.to, self.macs[ip])"))
a("W", "sends to everybody", ("self.transmit(card, self.macs[ip], IP", "self.transmit(card, EVERYBODY, IP"))
a("C", "with get", "mac = self.macs.get(ip)\nif mac is None:\n    if ip not in self.waiting:\n        self.waiting[ip] = []\n    self.waiting[ip] += [packet]\n    self.transmit(card, EVERYBODY, ARP, write_arp(Arp(QUESTION, card.mac, card.ip, NOBODY, ip)))\n    return\nself.transmit(card, mac, IP, write_packet(packet))")
a = _for("host.py", "Host.on_arp", 16)
a("W", "answers for others", ("if arp.to_ip != card.ip:", "if False:"))
a("W", "answers for all its cards", ("arp.to_ip != card.ip", "arp.to_ip not in [c.ip for c in self.cards]"))
a("W", "answers answers", ("if arp.kind == QUESTION:", "if True:"))
a("W", "does not learn", ("self.macs[arp.ip] = arp.mac", "self.macs.setdefault(arp.ip, arp.mac)"))
a("W", "learns only from answers", "if arp.to_ip != card.ip:\n    return\nif arp.kind == QUESTION:\n    self.transmit(card, arp.mac, ARP, write_arp(Arp(ANSWER, card.mac, card.ip, arp.mac, arp.ip)))\n    return\nself.macs[arp.ip] = arp.mac\nfor packet in self.waiting.pop(arp.ip, []):\n    self.hand_over(card, arp.ip, packet)")
a("W", "what waits goes nowhere", ("        for packet in self.waiting.pop(arp.ip, []):\n            self.hand_over(card, arp.ip, packet)\n", ""))
a("W", "goes on waiting", ("self.waiting.pop(arp.ip, [])", "self.waiting.get(arp.ip, [])"))
a("W", "only one packet", ("self.waiting.pop(arp.ip, [])", "self.waiting.pop(arp.ip, [])[:1]"))
a("W", "last first", ("self.waiting.pop(arp.ip, [])", "self.waiting.pop(arp.ip, [])[::-1]"))
a("W", "all that waits", ("for packet in self.waiting.pop(arp.ip, []):", "for packet in [p for ip in list(self.waiting) for p in self.waiting.pop(ip)]:"))
a("W", "answer to everybody", ("self.transmit(card, arp.mac, ARP", 'self.transmit(card, "ff:ff:ff:ff:ff:ff", ARP'))
a("W", "answer with the addresses of the other", ("Arp(ANSWER, card.mac, card.ip, arp.mac, arp.ip)", "Arp(ANSWER, arp.mac, arp.ip, card.mac, card.ip)"))
a("C", "answers first", "if arp.to_ip == card.ip:\n    if arp.kind == QUESTION:\n        self.transmit(card, arp.mac, ARP, write_arp(Arp(ANSWER, card.mac, card.ip, arp.mac, arp.ip)))\n    self.macs[arp.ip] = arp.mac\n    if arp.ip in self.waiting:\n        for packet in self.waiting.pop(arp.ip):\n            self.hand_over(card, arp.ip, packet)")
a = _for("host.py", "Host.send", 17)
a("W", "always to the end", ("route.via or to", "to"))
a("W", "stops without a route", ("if route is None:", "if False:"))
a("W", "returns nothing", ("return True", "return"))
a("W", "None without a route", ("return False", "return"))
a("W", "first card as sender", ("Packet(route.card.ip", "Packet(self.cards[0].ip"))
a("W", "packet for the next step", ("Packet(route.card.ip, to,", "Packet(route.card.ip, route.via or to,"))
a("W", "ttl is ignored", ("data, ttl)", "data)"))
a("W", "first card", ("self.hand_over(route.card,", "self.hand_over(self.cards[0],"))
a("C", "with if", "route = best_route(self.routes, to)\nif not route:\n    return False\nstep = to\nif route.via is not None:\n    step = route.via\npacket = Packet(sender=route.card.ip, to=to, protocol=protocol, data=data, ttl=ttl)\nself.hand_over(route.card, step, packet)\nreturn True")
a = _for("host.py", "Host.pass_on", 18)
a("W", "ttl stays", ("packet._replace(ttl=packet.ttl - 1)", "packet"))
a("W", "1 is enough", ("packet.ttl <= 1", "packet.ttl <= 0"))
a("W", "2 is too little", ("packet.ttl <= 1", "packet.ttl <= 2"))
a("W", "nobody is told", ("self.send(packet.sender, PING, write_ping(Ping(TOO_OLD, 0, 0, write_packet(packet)[:28])))", "pass"))
a("W", "the receiver is told", ("self.send(packet.sender,", "self.send(packet.to,"))
a("W", "the whole packet", ("[:28]", ""))
a("W", "only the head", ("[:28]", "[:20]"))
a("W", "a new sender", ("packet._replace(ttl=packet.ttl - 1)", "packet._replace(ttl=packet.ttl - 1, sender=route.card.ip)"))
a("W", "never via", ("route.via or packet.to", "packet.to"))
a("W", "stops without a route", ("elif route:", "else:"))
a("W", "with send, so ttl is new", ("self.hand_over(route.card, route.via or packet.to, packet._replace(ttl=packet.ttl - 1))", "self.send(packet.to, packet.protocol, packet.data)"))
a("W", "message as echo", ("TOO_OLD", "ECHO"))
a("C", "with returns", "if packet.ttl < 2:\n    self.send(packet.sender, PING, write_ping(Ping(TOO_OLD, 0, 0, write_packet(packet)[:28])))\n    return\nroute = best_route(self.routes, packet.to)\nif route is not None:\n    self.hand_over(route.card, route.via if route.via else packet.to, packet._replace(ttl=packet.ttl - 1))")
a = _for("host.py", "Host.on_ping", 19)
a("W", "answers everything", ("if ping and ping.kind == ECHO:", "if ping:"))
a("W", "an echo comes back as echo", ("ping._replace(kind=REPLY)", "ping"))
a("W", "without the data", ("ping._replace(kind=REPLY)", "ping._replace(kind=REPLY, data=b'')"))
a("W", "stops for a broken one", ("elif ping:", "else:"))
a("W", "keeps only replies", ("elif ping:", "elif ping and ping.kind == REPLY:"))
a("W", "keeps echoes too", ("        if ping and ping.kind == ECHO:\n", "        if ping:\n            self.pings.append((packet.sender, ping))\n        if ping and ping.kind == ECHO:\n"))
a("W", "without the sender", ("(packet.sender, ping)", "ping"))
a("W", "to itself", ("self.send(packet.sender", "self.send(packet.to"))
a("C", "with returns", "ping = read_ping(packet.data)\nif ping is None:\n    return\nif ping.kind != ECHO:\n    self.pings.append((packet.sender, ping))\n    return\nself.send(packet.sender, PING, write_ping(Ping(REPLY, ping.id, ping.number, ping.data)))")
a = _for("host.py", "Host.on_datagram", 20)
a("W", "by the port of the sender", "datagram = read_datagram(packet)\nif datagram and datagram.from_port in self.ports:\n    self.ports[datagram.from_port](packet.sender, datagram)")
a("W", "stops for an unknown port", (" and datagram.to_port in self.ports", ""))
a("W", "stops for a broken one", ("datagram and datagram.to_port", "datagram.to_port"))
a("W", "only the data", ("(packet.sender, datagram)", "(packet.sender, datagram.data)"))
a("W", "the packet", ("(packet.sender, datagram)", "(packet, datagram)"))
a("W", "to all programs", ("            self.ports[datagram.to_port](packet.sender, datagram)", "            for work in self.ports.values():\n                work(packet.sender, datagram)"))
a("C", "with get", "d = read_datagram(packet)\nif d is not None:\n    work = self.ports.get(d.to_port)\n    if work:\n        work(packet.sender, d)")
a = _for("host.py", "Host.on_packet", 21)
a("W", "only the first card", ("[card.ip for card in self.cards]", "[self.cards[0].ip]"))
a("W", "everybody passes on", ("elif self.router:", "else:"))
a("W", "nobody passes on", ("elif self.router:", "elif False:"))
a("W", "routers pass on everything", "if self.router:\n    self.pass_on(packet)\nelif packet.to in [c.ip for c in self.cards] and packet.protocol in self.handlers:\n    self.handlers[packet.protocol](packet)")
a("W", "stops for an unknown protocol", ("if packet.protocol in self.handlers:", "if True:"))
a("W", "unknown protocols are passed on", "if packet.to in [c.ip for c in self.cards] and packet.protocol in self.handlers:\n    self.handlers[packet.protocol](packet)\nelif self.router:\n    self.pass_on(packet)")
a("W", "only the data", ("](packet)", "](packet.data)"))
a("W", "takes everything", "if packet.protocol in self.handlers:\n    self.handlers[packet.protocol](packet)\nelif self.router:\n    self.pass_on(packet)")
a("C", "with any", "if any(card.ip == packet.to for card in self.cards):\n    self.handlers.get(packet.protocol, lambda p: None)(packet)\n    return\nif self.router:\n    self.pass_on(packet)")
a = _for("host.py", "Host.on_frame", 22)
a("W", "takes all frames", (" or frame.to not in (card.mac, EVERYBODY)", ""))
a("W", "not for everybody", ("not in (card.mac, EVERYBODY)", "!= card.mac"))
a("W", "takes those for other cards", ("(card.mac, EVERYBODY)", "[EVERYBODY] + [c.mac for c in self.cards]"))
a("W", "stops for a short frame", ("frame is None or ", ""))
a("W", "broken packets", ("elif frame.kind == IP and (packet := read_packet(frame.data)):\n            self.on_packet(packet)", "elif frame.kind == IP:\n            self.on_packet(read_packet(frame.data))"))
a("W", "broken arps", ("if frame.kind == ARP and (arp := read_arp(frame.data)):\n            self.on_arp(card, arp)", "if frame.kind == ARP:\n            self.on_arp(card, read_arp(frame.data))"))
a("W", "the kind is not looked at", ("frame.kind == IP and ", ""))
a("W", "the kind of an arp is not looked at", ("frame.kind == ARP and ", ""))
a("W", "without the card", ("self.on_arp(card, arp)", "self.on_arp(self.cards[-1], arp)"))
a("C", "with returns", "frame = read_frame(data)\nif not frame:\n    return\nif frame.to != card.mac and frame.to != EVERYBODY:\n    return\nif frame.kind == ARP:\n    arp = read_arp(frame.data)\n    if arp:\n        self.on_arp(card, arp)\nif frame.kind == IP:\n    packet = read_packet(frame.data)\n    if packet:\n        self.on_packet(packet)")

a = _for("segments.py", "write_segment", 23)
a("W", "as udp", ("TCP, head", "17, head"))
a("W", "checksum without data", ("head + segment.data)\n    return", "head)\n    return"))
a("W", "without a checksum", ("total.to_bytes", "(0).to_bytes"))
a("W", "seq and ack exchanged", ("segment.seq, segment.ack", "segment.ack, segment.seq"))
a("W", "window always 8000", ("segment.window", "8000"))
a("W", "head of 24 bytes", ("0x50", "0x60"))
a("W", "without data", (" + segment.data\n", "\n") if False else ("head[18:] + segment.data", "head[18:]"))
a("W", "addresses not used", ("port_checksum(sender, to,", "port_checksum(sender, sender,"))
a("C", "made twice", "def make(total):\n    return struct.pack(HEAD, *segment[:4], 80, segment.flags, segment.window, total, 0) + segment.data\nreturn make(port_checksum(sender, to, TCP, make(0)))")
a = _for("segments.py", "read_segment", 24)
a("W", "options are data", ("data[start:]", "data[20:]"))
a("W", "checksum not looked at", (" or port_checksum(packet.sender, packet.to, TCP, data)", ""))
a("W", "short ones", ("len(data) < 20", "not data"))
a("W", "short heads", ("20 <= start", "0 <= start"))
a("W", "heads that are too long", ("start <= len(data)", "start <= 60"))
a("W", "low half", ("data[12] // 16 * 4", "data[12] % 16 * 4 or 20"))
a("W", "steps of 8", ("// 16 * 4", "// 16 * 8"))
a("W", "flags with the byte before", ("ack, flags, window, data[start:]", "ack, flags & 0x12, window, data[start:]"))
a("C", "with shifts", "data = packet.data\nif len(data) >= 20 and port_checksum(packet.sender, packet.to, packet.protocol, data) == 0:\n    values = struct.unpack(HEAD, data[:20])\n    start = (values[4] >> 4) << 2\n    if start >= 20 and start <= len(data):\n        return Segment(*values[:4], values[5], values[6], data[start:])\nreturn None")
a = _for("segments.py", "ahead", 25)
a("W", "only minus", "return a - b")
a("W", "never behind", "return (a - b) % 2 ** 32")
a("W", "never negative", "return abs((a - b + 2 ** 31) % 2 ** 32 - 2 ** 31)")
a("W", "16 bits", "return (a - b + 2 ** 15) % 2 ** 16 - 2 ** 15")
a("W", "turned around", ("a - b + ", "b - a + "))
a("W", "one too few", "return (a - b + 2 ** 31) % (2 ** 32 - 1) - 2 ** 31")
a("C", "with if", "way = (a - b) % 2 ** 32\nif way >= 2 ** 31:\n    way -= 2 ** 32\nreturn way")
a = _for("segments.py", "size", 26)
a("W", "only data", "return len(segment.data)")
a("W", "without FIN", (" + bool(segment.flags & FIN)", ""))
a("W", "without SYN", (" + bool(segment.flags & SYN)", ""))
a("W", "flags as numbers", "return len(segment.data) + (segment.flags & SYN) + (segment.flags & FIN)")
a("W", "one at least", "return len(segment.data) or 1")
a("W", "SYN or FIN once", "return len(segment.data) + bool(segment.flags & (SYN | FIN))")
a("W", "only if the flags are exactly this", "return len(segment.data) + (segment.flags == SYN) + (segment.flags == FIN)")
a("C", "with if", "count = len(segment.data)\nfor flag in (SYN, FIN):\n    if segment.flags & flag:\n        count += 1\nreturn count")

a = _for("connection.py", "Connection.free", 27)
a("W", "below 0", "return ROOM - len(self.received)")
a("W", "always all", "return ROOM")
a("W", "what is full", "return len(self.received)")
a("W", "early counts as waiting only", "return max(0, ROOM - sum(map(len, self.early.values())))")
a("C", "with if", "left = ROOM - len(self.received)\nif left < 0:\n    return 0\nreturn left")
a = _for("connection.py", "Connection.emit", 28)
a("W", "never an ACK", ("flags |= ACK", "pass"))
a("W", "always an ACK", ("if self.wanted is not None:", "if True:"))
a("W", "no ACK for 0", ("if self.wanted is not None:", "if self.wanted:"))
a("W", "next stays", ("            self.next = (self.next + size(segment)) % 2 ** 32\n", ""))
a("W", "next grows for ever", (" % 2 ** 32", ""))
a("W", "next by the data only", ("self.next + size(segment)", "self.next + len(data)"))
a("W", "everything flies", ("if size(segment):", "if True:"))
a("W", "nothing flies", ("            self.flight.append(Flight(segment, self.clock()))\n", ""))
a("W", "the alarm is always moved", ("if not self.flight:", "if True:"))
a("W", "the alarm is never set", ("self.alarm = self.clock() + self.timeout", "pass"))
a("W", "alarm of one second", ("self.clock() + self.timeout", "self.clock() + 1.0"))
a("W", "window is always ROOM", ("self.free()", "ROOM"))
a("W", "not sent", ("self.transmit(segment)", "pass"))
a("W", "alarm set after it flies", "if self.wanted is not None:\n    flags |= ACK\nsegment = Segment(self.from_port, self.to_port, self.next, self.wanted or 0, flags, self.free(), data)\nif size(segment):\n    self.flight.append(Flight(segment, self.clock()))\n    if not self.flight:\n        self.alarm = self.clock() + self.timeout\n    self.next = (self.next + size(segment)) % 2 ** 32\nself.transmit(segment)")
a("C", "sent first", "known = self.wanted is not None\ns = Segment(self.from_port, self.to_port, self.next, self.wanted if known else 0, flags | (ACK if known else 0), self.free(), data)\nself.transmit(s)\nn = size(s)\nif n > 0:\n    now = self.clock()\n    if len(self.flight) == 0:\n        self.alarm = now + self.timeout\n    self.flight += [Flight(s, now)]\n    self.next = (s.seq + n) & 0xFFFFFFFF")
a = _for("connection.py", "Connection.on_syn", 29)
a("W", "wants the SYN again", ("(segment.seq + 1) % 2 ** 32", "segment.seq"))
a("W", "grows for ever", (" % 2 ** 32", ""))
a("W", "their ack", ("(segment.seq + 1) % 2 ** 32", "segment.ack"))
a("W", "each SYN counts", ("if self.wanted is not None:", "if False:"))
a("W", "window forgotten", ("self.window = segment.window", "pass"))
a("W", "always a SYN", ("if self.next == self.oldest:", "if True:"))
a("W", "never a SYN", ("self.emit(SYN)", "pass"))
a("W", "an ACK without SYN", ("self.emit(SYN)", "self.emit()"))
a("W", "emits before it knows", "if self.wanted is not None:\n    return\nif self.next == self.oldest:\n    self.emit(SYN)\nself.wanted = (segment.seq + 1) % 2 ** 32\nself.window = segment.window")
a("C", "looks at flight", "if self.wanted is None:\n    self.window, self.wanted = segment.window, (segment.seq + 1) & 0xFFFFFFFF\n    if not self.flight:\n        self.emit(SYN)")
a = _for("connection.py", "Connection.on_ack", 30)
a("W", "old ones count", ("new < 0 or ", ""))
a("W", "the future counts", (" or ahead(segment.ack, self.next) > 0", ""))
a("W", "compared with <", "if segment.ack < self.oldest or segment.ack > self.next:\n    return 0\nnew = segment.ack - self.oldest\nself.window = segment.window\nif new:\n    self.oldest = segment.ack\n    self.flight = [f for f in self.flight if f.segment.seq + size(f.segment) > segment.ack]\n    self.alarm = self.clock() + self.timeout\nreturn new")
a("W", "window forgotten", ("self.window = segment.window", "pass"))
a("W", "window only with something new", "new = ahead(segment.ack, self.oldest)\nif new <= 0 or ahead(segment.ack, self.next) > 0:\n    return 0\nself.window = segment.window\nself.oldest = segment.ack\nself.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]\nself.alarm = self.clock() + self.timeout\nreturn new")
a("W", "window first", "self.window = segment.window\nnew = ahead(segment.ack, self.oldest)\nif new < 0 or ahead(segment.ack, self.next) > 0:\n    return 0\nif new:\n    self.oldest = segment.ack\n    self.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]\n    self.alarm = self.clock() + self.timeout\nreturn new")
a("W", "only the first leaves", ("[f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]", "self.flight[1:]"))
a("W", "leaves if it begins before", ("f.segment.seq + size(f.segment), segment.ack) > 0", "f.segment.seq, segment.ack) >= 0"))
a("W", "one too long", ("segment.ack) > 0]", "segment.ack) >= 0]"))
a("W", "FIN has no size", ("size(f.segment)", "len(f.segment.data)"))
a("W", "oldest stays", ("            self.oldest = segment.ack\n", ""))
a("W", "alarm stays", ("            self.alarm = self.clock() + self.timeout\n", ""))
a("W", "alarm always", "new = ahead(segment.ack, self.oldest)\nif new < 0 or ahead(segment.ack, self.next) > 0:\n    return 0\nself.window = segment.window\nself.alarm = self.clock() + self.timeout\nif new:\n    self.oldest = segment.ack\n    self.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]\nreturn new")
a("W", "returns True", ("return new", "return bool(new)"))
a("C", "with a loop", "new = ahead(segment.ack, self.oldest)\nif not 0 <= new <= ahead(self.next, self.oldest):\n    return 0\nself.window = segment.window\nif new > 0:\n    while self.flight and ahead(segment.ack, self.flight[0].segment.seq) >= size(self.flight[0].segment):\n        self.flight.pop(0)\n    self.oldest, self.alarm = segment.ack, self.clock() + self.timeout\nreturn new")
a = _for("connection.py", "Connection.allowed", 31)
a("W", "below 0", "return min(self.window, int(self.speed)) - ahead(self.next, self.oldest)")
a("W", "speed is ignored", ("min(self.window, int(self.speed))", "self.window"))
a("W", "window is ignored", ("min(self.window, int(self.speed))", "int(self.speed)"))
a("W", "what flies is ignored", (" - ahead(self.next, self.oldest)", ""))
a("W", "with a fraction", ("int(self.speed)", "self.speed"))
a("W", "only minus", ("ahead(self.next, self.oldest)", "(self.next - self.oldest)"))
a("W", "the larger one", ("min(self.window", "max(self.window"))
a("C", "with a sum", "flying = sum(size(f.segment) for f in self.flight)\nreturn max(0, min(self.window, int(self.speed)) - flying)")
a = _for("connection.py", "Connection.push", 32)
a("W", "one piece", ("while self.wanted", "if self.wanted"))
a("W", "too large pieces", ("min(MSS, len(self.todo), self.allowed())", "min(len(self.todo), self.allowed())"))
a("W", "without a limit", ("min(MSS, len(self.todo), self.allowed())", "min(MSS, len(self.todo))"))
a("W", "before it is open", ("self.wanted is not None and ", ""))
a("W", "todo stays", "data = self.todo\nwhile self.wanted is not None and data and (count := min(MSS, len(data), self.allowed())):\n    self.emit(PSH, data[:count])\n    data = data[count:]")
a("W", "asks once", "if self.wanted is None:\n    return\nmay = self.allowed()\nwhile self.todo and may:\n    piece, self.todo = self.todo[:min(MSS, may)], self.todo[min(MSS, may):]\n    may -= MSS\n    self.emit(PSH, piece)")
a("W", "only whole pieces", ("(count := min(MSS, len(self.todo), self.allowed()))", "(count := min(MSS, len(self.todo))) <= self.allowed()"))
a("W", "without PSH", ("self.emit(PSH, data)", "self.emit(0, data)"))
a("W", "the end first", ("self.todo[:count], self.todo[count:]", "self.todo[-count:], self.todo[:-count]"))
a("C", "with break", "if self.wanted is None:\n    return\nwhile True:\n    count = min(MSS, self.allowed())\n    data = self.todo[:count]\n    if not data:\n        break\n    self.todo = self.todo[len(data):]\n    self.emit(PSH, data)")
a = _for("connection.py", "Connection.take", 33)
a("W", "gaps are ignored", ("if known < 0:", "if False:"))
a("W", "only exactly what we want", ("if known < 0:", "if known != 0:"))
a("W", "repeated bytes are added", ("data[known:]", "data"))
a("W", "more than there is room", ("[:self.free()]", ""))
a("W", "wanted by all", ("self.wanted + len(new)", "self.wanted + len(data)"))
a("W", "wanted grows for ever", (" % 2 ** 32", ""))
a("W", "only minus", ("ahead(self.wanted, seq)", "self.wanted - seq"))
a("W", "returns nothing", ("return True", "return"))
a("W", "old data is false", ("        self.received += new\n", "        if not new:\n            return False\n        self.received += new\n"))
a("W", "in front", ("self.received += new", "self.received = new + self.received"))
a("C", "with if", "gap = ahead(seq, self.wanted)\nif gap > 0:\n    return False\nif -gap < len(data):\n    new = data[-gap:]\n    new = new[:self.free()]\n    self.received = self.received + new\n    self.wanted = (self.wanted + len(new)) & 0xFFFFFFFF\nreturn True")
a = _for("connection.py", "Connection.on_data", 34)
a("W", "early ones are lost", "if segment.data:\n    self.take(segment.seq, segment.data)")
a("W", "in the order of coming", ("sorted(self.early, key=lambda seq: ahead(seq, self.wanted))", "list(self.early)"))
a("W", "sorted as plain numbers", ("sorted(self.early, key=lambda seq: ahead(seq, self.wanted))", "sorted(self.early)"))
a("W", "taken ones stay", ("                del self.early[seq]", "                pass"))
a("W", "too far away", (" and ahead(segment.seq, self.wanted) < ROOM", ""))
a("C", "not far behind either", ("ahead(segment.seq, self.wanted) < ROOM", "-ROOM < ahead(segment.seq, self.wanted) < ROOM"))
a("W", "after their end", ("not self.ended and ", ""))
a("W", "without data too", ("segment.data and ", ""))
a("W", "only the one that came", ("for seq in sorted(self.early, key=lambda seq: ahead(seq, self.wanted)):", "for seq in [segment.seq] if segment.seq in self.early else []:"))
a("W", "largest first", ("key=lambda seq: ahead(seq, self.wanted)", "key=lambda seq: -ahead(seq, self.wanted)"))
a("C", "with a while loop", "if segment.data and not self.ended and abs(ahead(segment.seq, self.wanted)) < ROOM:\n    self.early[segment.seq] = segment.data\nfound = True\nwhile found:\n    found = False\n    for seq in list(self.early):\n        if self.take(seq, self.early[seq]):\n            self.early.pop(seq)\n            found = True")
a = _for("connection.py", "Connection.read", 35)
a("W", "tells every time", ("if full and self.free() >= MSS:", "if True:"))
a("W", "never tells", ("if full and self.free() >= MSS:", "if False:"))
a("W", "nothing is removed", ("data, self.received = self.received[:most], self.received[most:]", "data = self.received[:most]"))
a("W", "all is removed", ("self.received[most:]", "b''"))
a("W", "tells when it was exactly full", ("self.free() < MSS", "self.free() == 0"))
a("W", "tells for one byte", ("self.free() >= MSS", "self.free() > 0"))
a("W", "MSS was too little before", ("full = self.free() < MSS", "full = self.free() <= MSS"))
a("W", "tells before it reads", "full = self.free() < MSS\ndata = self.received[:most]\nif full and self.free() + len(data) >= MSS:\n    self.emit()\nself.received = self.received[most:]\nreturn data")
a("C", "other names", "before = self.free()\ndata = self.received[:most]\nself.received = self.received[len(data):]\nif before < MSS <= self.free():\n    self.emit()\nreturn data")
a = _for("connection.py", "Connection.finish", 36)
a("W", "without closing", ("self.closing and ", ""))
a("W", "again and again", ("not self.closed and ", ""))
a("W", "before all is sent", (" and not self.todo", ""))
a("W", "before it is open", (" and self.wanted is not None", ""))
a("W", "always waits", ("not self.ended", "True"))
a("W", "waits the other way", ("True, not self.ended", "True, self.ended"))
a("W", "without a FIN", ("self.emit(FIN)", "self.emit()"))
a("W", "only when all is confirmed", ("not self.todo", "not self.todo and not self.flight"))
a("W", "closed is forgotten", ("self.closed, self.waits = True, not self.ended", "self.waits = not self.ended"))
a("C", "with returns", "if not self.closing or self.closed or self.todo or self.wanted is None:\n    return\nself.waits = not self.ended\nself.emit(FIN)\nself.closed = True")
a = _for("connection.py", "Connection.on_fin", 37)
a("W", "each FIN counts", (" and ahead(segment.seq + len(segment.data), self.wanted) == 0", ""))
a("W", "without the data", ("segment.seq + len(segment.data)", "segment.seq"))
a("W", "without a FIN", ("segment.flags & FIN and ", ""))
a("W", "wanted stays", ("            self.wanted = (self.wanted + 1) % 2 ** 32\n", ""))
a("W", "wanted grows for ever", ("(self.wanted + 1) % 2 ** 32", "self.wanted + 1"))
a("W", "twice", ("not self.ended and ", ""))
a("W", "compared with ==", ("ahead(segment.seq + len(segment.data), self.wanted) == 0", "segment.seq + len(segment.data) == self.wanted"))
a("W", "old ones count", ("self.wanted) == 0", "self.wanted) <= 0"))
a("C", "with returns", "if self.ended or not segment.flags & FIN:\n    return\nif (segment.seq + len(segment.data)) % 2 ** 32 != self.wanted:\n    return\nself.ended, self.wanted = True, (self.wanted + 1) % 2 ** 32")
a = _for("connection.py", "Connection.over", 38)
a("W", "never waits", "return bool(self.dead) or self.ended and self.closed and not self.flight")
a("W", "always waits", ("not self.waits or ", ""))
a("W", "dead ones stay", ("if self.dead:", "if False:"))
a("W", "one end is enough", ("self.ended and self.closed", "(self.ended or self.closed)"))
a("W", "only we", ("self.ended and self.closed", "self.closed"))
a("W", "FIN not confirmed", (" and not self.flight", ""))
a("W", "from the beginning", ("self.clock() - self.heard", "self.clock()"))
a("W", "two minutes", (">= WAIT", ">= 2 * WAIT"))
a("W", "one second too long", (">= WAIT", "> WAIT"))
a("C", "with returns", "if self.dead:\n    return True\nif self.flight or not (self.ended and self.closed):\n    return False\nif self.waits:\n    return self.heard + WAIT <= self.clock()\nreturn True")
a = _for("connection.py", "Connection.on_reset", 39)
a("W", "believes all", ("if right:", "if True:"))
a("W", "believes all before it is open", ("right = segment.flags & ACK and segment.ack == self.next", "right = True"))
a("W", "without ACK", ("segment.flags & ACK and ", ""))
a("W", "by ack when open", ("right = segment.seq == self.wanted", "right = segment.ack == self.next"))
a("W", "another word", ('"reset"', "True"))
a("W", "near is enough", ("segment.seq == self.wanted", "abs(segment.seq - self.wanted) < 2"))
a("W", "either one", ("right = segment.seq == self.wanted", "right = segment.seq == self.wanted or segment.ack == self.next"))
a("C", "with two ifs", "if self.wanted is None and segment.flags & ACK and segment.ack == self.next:\n    self.dead = 'reset'\nif self.wanted is not None and segment.seq == self.wanted:\n    self.dead = 'reset'")
a = _for("connection.py", "Connection.resend", 40)
a("W", "with emit", "first = self.flight[0]\nfirst.again = True\nself.emit(first.segment.flags, first.segment.data)")
a("W", "as it was", ("first.segment._replace(ack=self.wanted or 0, flags=flags, window=self.free())", "first.segment"))
a("W", "the last one", ("self.flight[0]", "self.flight[-1]"))
a("W", "all", "for f in self.flight:\n    f.again = True\n    self.transmit(f.segment._replace(ack=self.wanted or 0, window=self.free(), flags=f.segment.flags | (ACK if self.wanted is not None else 0)))")
a("W", "again is forgotten", ("first.again = True", "pass"))
a("W", "old window", (", window=self.free()", ""))
a("W", "without the ACK", ("first.segment.flags | (ACK if self.wanted is not None else 0)", "first.segment.flags"))
a("W", "always an ACK", ("(ACK if self.wanted is not None else 0)", "ACK"))
a("C", "a new segment", "f = self.flight[0]\ns = f.segment\nflags = s.flags\nif self.wanted is not None:\n    flags |= ACK\nself.transmit(Segment(s.from_port, s.to_port, s.seq, self.wanted or 0, flags, self.free(), s.data))\nf.again = True")
a = _for("connection.py", "Connection.wait_longer", 41)
a("W", "without a limit", "self.timeout = self.timeout * 2")
a("W", "at least a minute", ("min(", "max("))
a("W", "limit before", "self.timeout = min(60.0, self.timeout) * 2")
a("W", "one second more", ("self.timeout * 2", "self.timeout + 1"))
a("W", "only returns it", ("self.timeout = min", "return min"))
a("W", "by the tries", ("self.timeout * 2", "self.timeout * 2 ** self.tries"))
a("C", "with if", "self.timeout *= 2\nif self.timeout > 60:\n    self.timeout = 60")
a = _for("connection.py", "Connection.on_time", 42)
a("W", "never looks at the alarm", (" or self.clock() < self.alarm", ""))
a("W", "dead ones go on", ("self.dead or ", ""))
a("W", "never gives up", ("if self.tries > TRIES:", "if False:"))
a("W", "gives up too early", ("self.tries > TRIES", "self.tries >= TRIES"))
a("W", "tries are not counted", ("            self.tries += 1\n", ""))
a("W", "alarm stays", ("        self.alarm = self.clock() + self.timeout\n", ""))
a("W", "from the old alarm", ("self.alarm = self.clock() + self", "self.alarm = self.alarm + self"))
a("W", "stops if nothing flies", ("if self.flight:", "if True:"))
a("W", "the last word is sent too", ("                return\n            later", "            later"))
a("W", "counts without flight", ("            later(self.probe)", "            self.tries += 1\n            later(self.probe)"))
a("W", "always the same time", ("            self.wait_longer()\n", ""))
a("W", "waits longer without flight too", ("            later(self.probe)", "            later(self.probe)\n            self.wait_longer()"))
a("C", "other order", "now = self.clock()\nif self.dead or now < self.alarm:\n    return\nif not self.flight:\n    later(self.probe)\nelif self.tries == TRIES:\n    self.dead = 'no answer'\n    return\nelse:\n    self.tries += 1\n    self.wait_longer()\n    later(self.slower, True)\n    self.resend()\nself.alarm = now + self.timeout")
a = _for("connection.py", "Connection.measure", 43)
a("W", "usual first", "if self.usual is None:\n    self.usual, self.spread = seconds, seconds / 2\nelse:\n    self.usual += (seconds - self.usual) / 8\n    self.spread += (abs(seconds - self.usual) - self.spread) / 4\nself.timeout = max(0.2, self.usual + 4 * self.spread)")
a("W", "without a sign", ("abs(seconds - self.usual)", "(seconds - self.usual)"))
a("W", "never the first time", "self.usual = self.usual or 0.0\nself.spread += (abs(seconds - self.usual) - self.spread) / 4\nself.usual += (seconds - self.usual) / 8\nself.timeout = max(0.2, self.usual + 4 * self.spread)")
a("W", "no lowest value", ("max(0.2, self.usual + 4 * self.spread)", "self.usual + 4 * self.spread"))
a("W", "spread 0 at first", ("seconds, seconds / 2", "seconds, 0.0"))
a("W", "only the last one", "self.usual, self.spread = seconds, seconds / 2\nself.timeout = max(0.2, 3 * seconds)")
a("W", "steps exchanged", "if self.usual is None:\n    self.usual, self.spread = seconds, seconds / 2\nelse:\n    self.spread += (abs(seconds - self.usual) - self.spread) / 8\n    self.usual += (seconds - self.usual) / 4\nself.timeout = max(0.2, self.usual + 4 * self.spread)")
a("W", "timeout the first time only", "if self.usual is None:\n    self.usual, self.spread = seconds, seconds / 2\n    self.timeout = max(0.2, self.usual + 4 * self.spread)\nelse:\n    self.spread += (abs(seconds - self.usual) - self.spread) / 4\n    self.usual += (seconds - self.usual) / 8")
a("C", "with weights", "if self.usual is None:\n    self.usual = seconds\n    self.spread = seconds / 2\nelse:\n    self.spread = 0.75 * self.spread + 0.25 * abs(self.usual - seconds)\n    self.usual = 0.875 * self.usual + 0.125 * seconds\nself.timeout = max(self.usual + 4 * self.spread, 0.2)")
a = _for("connection.py", "Connection.probe", 44)
a("W", "also with room", ("self.window == 0 and ", ""))
a("W", "all", ("self.todo[:1], self.todo[1:]", "self.todo, b''"))
a("W", "the byte stays in todo", ("data, self.todo = self.todo[:1], self.todo[1:]", "data = self.todo[:1]"))
a("W", "without a byte", ("if self.todo and self.window == 0", "if self.window == 0"))
a("W", "an ACK alone", ("self.emit(PSH, data)", "self.emit()"))
a("W", "before it is open", (" and self.wanted is not None", ""))
a("W", "a number", ("self.todo[:1], self.todo[1:]", "bytes([self.todo[-1]]), self.todo[:-1]"))
a("C", "with returns", "if not self.todo or self.window or self.wanted is None:\n    return\nfirst = self.todo[:1]\nself.todo = self.todo[1:]\nself.emit(PSH, first)")
a = _for("connection.py", "Connection.faster", 45)
a("W", "always fast", ("if self.speed < self.enough:", "if True:"))
a("W", "always careful", ("if self.speed < self.enough:", "if False:"))
a("W", "all that was confirmed", ("min(confirmed, MSS)", "confirmed"))
a("W", "always MSS", ("min(confirmed, MSS)", "MSS"))
a("W", "still fast at enough", ("self.speed < self.enough", "self.speed <= self.enough"))
a("W", "MSS each time", ("MSS * MSS / self.speed", "MSS"))
a("W", "by what was confirmed", ("MSS * MSS / self.speed", "MSS * confirmed / self.speed"))
a("W", "stops at enough", ("self.speed += min(confirmed, MSS)", "self.speed = min(self.enough, self.speed + min(confirmed, MSS))"))
a("C", "one line", "self.speed += min(confirmed, MSS) if self.speed < self.enough else MSS ** 2 / self.speed")
a = _for("connection.py", "Connection.slower", 46)
a("W", "half of speed", ("ahead(self.next, self.oldest) / 2", "self.speed / 2"))
a("W", "no lowest value", ("max(ahead(self.next, self.oldest) / 2, 2 * MSS)", "ahead(self.next, self.oldest) / 2"))
a("W", "always from the beginning", ("MSS if silence else self.enough", "MSS"))
a("W", "never from the beginning", ("MSS if silence else self.enough", "self.enough"))
a("W", "turned around", ("MSS if silence else self.enough", "self.enough if silence else MSS"))
a("W", "all that flies", (" / 2, 2", ", 2"))
a("W", "only minus", ("ahead(self.next, self.oldest)", "(self.next - self.oldest)"))
a("W", "at least one MSS", ("2 * MSS", "MSS"))
a("W", "hole is forgotten", ("self.hole = self.next", "pass"))
a("W", "hole at the oldest", ("self.hole = self.next", "self.hole = self.oldest"))
a("C", "with if", "self.hole = self.next\nself.enough = max(2 * MSS, ahead(self.next, self.oldest) // 2)\nself.speed = self.enough\nif silence:\n    self.speed = MSS")
a = _for("connection.py", "Connection.on_repeat", 47)
a("W", "after 2", ("== 3", "== 2"))
a("W", "after 4", ("== 3", "== 4"))
a("W", "from 3 on", ("self.repeats == 3 and self.hole is None", "self.repeats >= 3"))
a("W", "data counts", (" or size(segment)", ""))
a("W", "each ack counts", ("segment.ack != self.oldest or ", ""))
a("W", "without flight", (" or not self.flight", ""))
a("W", "not slower", ("            self.slower(False)\n", ""))
a("W", "slower as after silence", ("self.slower(False)", "self.slower(True)"))
a("W", "during a repair", (" and self.hole is None", ""))
a("W", "nothing is sent", ("            self.resend()\n", ""))
a("C", "with returns", "if not self.flight or size(segment) > 0:\n    return\nif segment.ack != self.oldest:\n    return\nself.repeats += 1\nif self.repeats != 3 or self.hole is not None:\n    return\nself.slower(False)\nself.resend()")
a = _for("connection.py", "Connection.fill_hole", 48)
a("W", "repeats stay", ("self.repeats = 0", "pass"))
a("W", "repeats only at the end", ("        self.repeats = 0\n        if self.hole is None or ahead(self.oldest, self.hole) >= 0:\n", "        if self.hole is None or ahead(self.oldest, self.hole) >= 0:\n            self.repeats = 0\n"))
a("W", "never done", (" or ahead(self.oldest, self.hole) >= 0", ""))
a("W", "one too far", (">= 0", "> 0"))
a("W", "exactly there", ("ahead(self.oldest, self.hole) >= 0", "self.oldest == self.hole"))
a("W", "hole stays", ("            self.hole = None\n", ""))
a("W", "only minus", ("ahead(self.oldest, self.hole) >= 0", "self.oldest >= self.hole"))
a("W", "nothing is sent", ("        self.resend()\n", ""))
a("W", "returns nothing", ("return True", "return"))
a("W", "hole ends with the first", ("        self.resend()\n", "        self.resend()\n        self.hole = None\n"))
a("C", "with if", "self.repeats = 0\nif self.hole is not None and ahead(self.hole, self.oldest) > 0:\n    self.resend()\n    return True\nself.hole = None\nreturn False")

a = _for("stack.py", "Stack.refuse", 49)
a("W", "answers a RST", ("if segment.flags & RST:", "if False:"))
a("W", "always with seq 0", ("segment.ack, 0, RST, 0)", "0, 0, RST, 0)"))
a("W", "always the same", ("if segment.flags & ACK:", "if True:"))
a("W", "one more than seq", ("(segment.seq + size(segment)) % 2 ** 32", "(segment.seq + 1) % 2 ** 32"))
a("W", "too large", (" % 2 ** 32", ""))
a("W", "without ACK", ("RST | ACK", "RST"))
a("W", "ports as they were", "if segment.flags & RST:\n    return\nif segment.flags & ACK:\n    answer = Segment(segment.from_port, segment.to_port, segment.ack, 0, RST, 0)\nelse:\n    answer = Segment(segment.from_port, segment.to_port, 0, (segment.seq + size(segment)) % 2 ** 32, RST | ACK, 0)\nself.send(packet.sender, TCP, write_segment(packet.to, packet.sender, answer))")
a("W", "checksum the wrong way", ("write_segment(packet.to, packet.sender, answer)", "write_segment(packet.to, packet.to, answer)"))
a("C", "with names", "if not segment.flags & RST:\n    seq, ack, flags = 0, (segment.seq + size(segment)) % 2 ** 32, RST | ACK\n    if segment.flags & ACK:\n        seq, ack, flags = segment.ack, 0, RST\n    answer = Segment(segment.to_port, segment.from_port, seq, ack, flags, 0)\n    self.send(packet.sender, TCP, write_segment(packet.to, packet.sender, answer))")
a = _for("stack.py", "Stack.on_tcp", 50)
a("W", "by our port only", ("self.connections.get((segment.to_port, packet.sender, segment.from_port))", "next((c for k, c in self.connections.items() if k[0] == segment.to_port), None)"))
a("W", "without their ip", ("self.connections.get((segment.to_port, packet.sender, segment.from_port))", "next((c for k, c in self.connections.items() if k[0] == segment.to_port and k[2] == segment.from_port), None)"))
a("W", "always a new one", ("connection is None and segment.flags", "segment.flags"))
a("W", "each SYN makes one", ("segment.flags & (SYN | ACK | RST) == SYN", "segment.flags & SYN"))
a("W", "anything makes one", ("segment.flags & (SYN | ACK | RST) == SYN and ", ""))
a("W", "stops for a port without server", (" and segment.to_port in self.servers", ""))
a("W", "nobody is refused", ("            self.refuse(packet, segment)\n", ""))
a("W", "broken ones", ("if segment is None:", "if False:"))
a("W", "the new one does not get the SYN", ("            connection = self.make(segment.to_port, packet.sender, segment.from_port, self.servers[segment.to_port])\n", "            self.make(segment.to_port, packet.sender, segment.from_port, self.servers[segment.to_port])\n            return\n"))
a("W", "the app is not called", ("            connection.app(connection)", "            pass"))
a("W", "stops without an app", ("if connection.app:", "if True:"))
a("W", "the app first", ("        connection.on_segment(segment)\n        if connection.app:\n            connection.app(connection)", "        if connection.app:\n            connection.app(connection)\n        connection.on_segment(segment)"))
a("W", "the server of port 80", ("self.servers[segment.to_port])", "self.servers[80])"))
a("C", "with a key", "s = read_segment(packet)\nif not s:\n    return\nkey = (s.to_port, packet.sender, s.from_port)\nif key not in self.connections:\n    new = s.flags & SYN and not s.flags & (ACK | RST)\n    if not new or s.to_port not in self.servers:\n        return self.refuse(packet, s)\n    self.make(*key, self.servers[s.to_port])\nc = self.connections[key]\nc.on_segment(s)\nif c.app is not None:\n    c.app(c)")
a = _for("stack.py", "Stack.connect", 51)
a("W", "always 50000", ("next(p for p in range(50000, 65536) if (p, ip, port) not in self.connections)", "50000"))
a("W", "by counting", ("next(p for p in range(50000, 65536) if (p, ip, port) not in self.connections)", "50000 + len(self.connections)"))
a("W", "no SYN", ("connection.emit(SYN)", "pass"))
a("W", "the app is forgotten", ("port, app)", "port, None)"))
a("W", "returns nothing", ("return connection", "return"))
a("W", "stops too early", ("65536", "60000"))
a("W", "ports exchanged", ("self.make(mine, ip, port, app)", "self.make(port, ip, mine, app)"))
a("C", "with a loop", "mine = 50000\nwhile (mine, ip, port) in self.connections:\n    mine += 1\nc = self.make(mine, ip, port, app)\nc.emit(SYN)\nreturn c")
a = _for("stack.py", "Stack.tick", 52)
a("W", "nobody is forgotten", ("        self.connections = {key: c for key, c in self.connections.items() if not c.over()}\n", "") if False else ("if not c.over()", "if True"))
a("W", "no alarms", ("connection.on_time()", "pass"))
a("W", "forgets first", "self.connections = {k: c for k, c in self.connections.items() if not c.over()}\nfor c in self.connections.values():\n    c.on_time()")
a("W", "only the first alarm", ("in self.connections.values():", "in list(self.connections.values())[:1]:"))
a("W", "changes the table while walking", "for key, c in self.connections.items():\n    c.on_time()\n    if c.over():\n        del self.connections[key]")
a("W", "keeps those that are over", ("if not c.over()", "if c.over()"))
a("C", "with a list", "for key, c in list(self.connections.items()):\n    c.on_time()\n    if c.over():\n        del self.connections[key]")

a = _for("web.py", "read_request", 53)
a("W", "does not wait for the end", ('if b"\\r\\n\\r\\n" not in data:', "if not data:"))
a("W", "waits for one line", ('if b"\\r\\n\\r\\n" not in data:', 'if b"\\r\\n" not in data:'))
a("W", "each method", (' and words[0] == "GET"', ""))
a("W", "two words are enough", ("len(words) == 3", "len(words) >= 2"))
a("W", "None for others", ('else ""', "else None"))
a("W", "bytes", ("return words[1]", "return words[1].encode()"))
a("W", "utf-8", ('decode("latin-1")', "decode()"))
a("W", "split at any space", ('.split(" ")', ".split(' ', 1)"))
a("C", "with partition", "head, end, _ = data.partition(b'\\r\\n\\r\\n')\nif not end:\n    return None\nwords = head.split(b'\\r\\n')[0].split(b' ')\nif len(words) != 3 or words[0] != b'GET':\n    return ''\nreturn words[1].decode('latin-1')")
a = _for("web.py", "answer", 54)
a("W", "always 200", ("'200 OK' if found else '404 Not Found'", "'200 OK'"))
a("W", "length with the head", ("{len(body)}", "{len(body) + 60}"))
a("W", "without the empty line", ("close\\r\\n\\r\\n", "close\\r\\n"))
a("W", "without close", ("Connection: close\\r\\n", ""))
a("W", "an empty page is missing", ("path in pages", "pages.get(path)"))
a("W", "stops for a missing page", ("pages[path] if found else b\"There is no such page.\\n\"", "pages[path]"))
a("W", "only line ends", ("return head.encode() + body", "return head.replace('\\r\\n', '\\n').encode() + body"))
a("W", "404 without text", ('b"There is no such page.\\n"', 'b""'))
a("C", "with join", "status, body = ('200 OK', pages[path]) if path in pages else ('404 Not Found', b'There is no such page.\\n')\nlines = ['HTTP/1.1 ' + status, 'Connection: close', 'Content-Length: ' + str(len(body)), '', '']\nreturn '\\r\\n'.join(lines).encode() + body")
V = [row for row in V if row]

# Found by a second reader.
V += [('W', 'number signed', 'messages.py', 'read_ping', 11, ('">BBHHH"', '">BBHHh"')),
 ('W',
  'or 0xFFFF',
  'messages.py',
  'port_checksum',
  12,
  ('return checksum(ip_bytes(sender) + ip_bytes(to) + struct.pack(">HH", protocol, len(data)) + data)',
   'return checksum(ip_bytes(sender) + ip_bytes(to) + struct.pack(">HH", protocol, len(data)) + data) or 0xFFFF')),
 ('W',
  'only the last two wait',
  'host.py',
  'Host.hand_over',
  15,
  ('self.waiting.setdefault(ip, []).append(packet)', 'self.waiting[ip] = self.waiting.get(ip, [])[-1:] + [packet]')),
 ('W',
  'the same packet waits once',
  'host.py',
  'Host.hand_over',
  15,
  ('self.waiting.setdefault(ip, []).append(packet)',
   'self.waiting.setdefault(ip, [])\n            if packet not in self.waiting[ip]:\n                self.waiting[ip].append(packet)')),
 ('W', 'handed over to packet.to', 'host.py', 'Host.on_arp', 16, ('self.hand_over(card, arp.ip, packet)', 'self.hand_over(card, packet.to, packet)')),
 ('W', "only the first card's wire", 'host.py', 'Host.on_arp', 16, ('self.hand_over(card, arp.ip', 'self.hand_over(self.cards[0], arp.ip')),
 ('W', 'False when mac unknown', 'host.py', 'Host.send', 17, ('return True', 'return (route.via or to) in self.macs')),
 ('W', 'ttl is 64 at most', 'host.py', 'Host.send', 17, ('data, ttl)', 'bytes(data), 64 if ttl > 64 else ttl)')),
 ('W',
  'without a route nobody is told that it is too old',
  'host.py',
  'Host.pass_on',
  18,
  ('if packet.ttl <= 1:', 'if route is None:\n            return\n        if packet.ttl <= 1:')),
 ('W', 'first card', 'host.py', 'Host.pass_on', 18, ('self.hand_over(route.card,', 'self.hand_over(self.cards[-1],')),
 ('W',
  'always through the first card',
  'host.py',
  'Host.on_ping',
  19,
  ('self.send(packet.sender, PING, write_ping(ping._replace(kind=REPLY)))',
   'self.hand_over(self.cards[0], packet.sender, Packet(packet.to, packet.sender, PING, write_ping(ping._replace(kind=REPLY))))')),
 ('W',
  'program only once',
  'host.py',
  'Host.on_datagram',
  20,
  ('self.ports[datagram.to_port](packet.sender, datagram)', 'self.ports.pop(datagram.to_port)(packet.sender, datagram)')),
 ('W', 'empty data is nothing', 'host.py', 'Host.on_datagram', 20, ('if datagram and', 'if datagram and datagram.data and')),
 ('W', 'arp for the first card', 'host.py', 'Host.on_frame', 22, ('self.on_arp(card, arp)', 'self.on_arp(self.cards[0], arp)')),
 ('W', 'compared with the mac of the first card', 'host.py', 'Host.on_frame', 22, ('(card.mac, EVERYBODY)', '(self.cards[0].mac, EVERYBODY)')),
 ('W', 'low bits of byte 12 count', 'segments.py', 'read_segment', 24, ('data[12] // 16 * 4', 'data[12] >> 2')),
 ('W', 'early uses room too', 'connection.py', 'Connection.free', 27, 'return max(0, ROOM - len(self.received) - sum(map(len, self.early.values())))'),
 ('W', 'todo uses room', 'connection.py', 'Connection.free', 27, 'return max(0, ROOM - len(self.received) - len(self.todo))'),
 ('W',
  'an ACK alone sets the alarm',
  'connection.py',
  'Connection.emit',
  28,
  'if self.wanted is not None:\n'
  '    flags |= ACK\n'
  'segment = Segment(self.from_port, self.to_port, self.next, self.wanted or 0, flags, self.free(), data)\n'
  'if not self.flight:\n'
  '    self.alarm = self.clock() + self.timeout\n'
  'if size(segment):\n'
  '    self.flight.append(Flight(segment, self.clock()))\n'
  '    self.next = (self.next + size(segment)) % 2 ** 32\n'
  'self.transmit(segment)'),
 ('W', 'counts data', 'connection.py', 'Connection.on_syn', 29, ('segment.seq + 1', 'segment.seq + 1 + len(segment.data)')),
 ('W', 'emits a second SYN for a SYN without ACK', 'connection.py', 'Connection.on_syn', 29, ('if self.next == self.oldest:', 'if not segment.flags & ACK:')),
 ('W',
  'the window of each SYN',
  'connection.py',
  'Connection.on_syn',
  29,
  ('        if self.wanted is not None:', '        self.window = segment.window\n        if self.wanted is not None:')),
 ('W',
  'alarm only if something still flies',
  'connection.py',
  'Connection.on_ack',
  30,
  ('            self.alarm = self.clock() + self.timeout', '            if self.flight:\n                self.alarm = self.clock() + self.timeout')),
 ('W',
  'removes while walking',
  'connection.py',
  'Connection.on_ack',
  30,
  ('            self.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]',
   '            for f in self.flight:\n                if ahead(f.segment.seq + size(f.segment), segment.ack) <= 0:\n                    self.flight.remove(f)')),
 ('W',
  'one segment leaves for each ACK',
  'connection.py',
  'Connection.on_ack',
  30,
  ('            self.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]',
   '            if ahead(self.flight[0].segment.seq + size(self.flight[0].segment), segment.ack) <= 0:\n                self.flight.pop(0)')),
 ('W', '0 is not known', 'connection.py', 'Connection.push', 32, ('self.wanted is not None', 'self.wanted')),
 ('W', 'nothing after close() was called', 'connection.py', 'Connection.push', 32, ('while self.wanted', 'while not self.closing and self.wanted')),
 ('W', 'not after their end', 'connection.py', 'Connection.push', 32, ('while self.wanted', 'while not self.ended and self.wanted')),
 ('W', 'not while received has something', 'connection.py', 'Connection.push', 32, ('while self.wanted', 'while not self.received and self.wanted')),
 ('W', 'False without room', 'connection.py', 'Connection.take', 33, ('        new = data', '        if not self.free():\n            return False\n        new = data')),
 ('W', 'False if not all fits', 'connection.py', 'Connection.take', 33, ('return True', 'return len(data) - known <= len(new)')),
 ('W', 'room counted from the beginning of data', 'connection.py', 'Connection.take', 33, ('data[known:][:self.free()]', 'data[known:self.free()]')),
 ('W', 'old ones not kept, exact only', 'connection.py', 'Connection.on_data', 34, ('< ROOM', 'in range(0, ROOM)')),
 ('W', 'not after our end', 'connection.py', 'Connection.on_data', 34, ('if segment.data and', 'if not self.closed and segment.data and')),
 ('W',
  'keeps the first of the same seq',
  'connection.py',
  'Connection.on_data',
  34,
  ('self.early[segment.seq] = segment.data', 'self.early.setdefault(segment.seq, segment.data)')),
 ('W', 'nothing for the closed', 'connection.py', 'Connection.read', 35, ('if full and', 'if full and not self.closed and')),
 ('W', '0 is not known', 'connection.py', 'Connection.finish', 36, ('self.wanted is not None', 'self.wanted')),
 ('W', 'closing begins again', 'connection.py', 'Connection.finish', 36, ('            self.emit(FIN)', '            self.closing = False\n            self.emit(FIN)')),
 ('W', 'waits as closing', 'connection.py', 'Connection.finish', 36, ('not self.ended', 'not self.ended and not self.flight')),
 ('W', 'waits for room', 'connection.py', 'Connection.finish', 36, ('not self.todo and', 'not self.todo and self.allowed() and')),
 ('W', 'FIN only when the program has read all', 'connection.py', 'Connection.finish', 36, ('if self.closing and', 'if self.closing and not self.received and')),
 ('W',
  'dead at once when both have closed',
  'connection.py',
  'Connection.finish',
  36,
  ('            self.emit(FIN)', "            self.emit(FIN)\n            if self.ended:\n                self.dead = 'closed'")),
 ('W', 'closes us too', 'connection.py', 'Connection.on_fin', 37, ('self.ended = True', 'self.ended = self.closing = True')),
 ('W', 'their FIN sets waits to False', 'connection.py', 'Connection.on_fin', 37, ('self.ended = True', 'self.ended, self.waits = True, False')),
 ('W', 'only if program has read', 'connection.py', 'Connection.on_fin', 37, ('not self.ended and', 'not self.ended and not self.received and')),
 ('W', 'flags must be exactly FIN | ACK', 'connection.py', 'Connection.on_fin', 37, ('segment.flags & FIN', 'segment.flags == FIN | ACK')),
 ('W',
  'answers itself',
  'connection.py',
  'Connection.on_fin',
  37,
  ('            self.wanted = (self.wanted + 1) % 2 ** 32', '            self.wanted = (self.wanted + 1) % 2 ** 32\n            self.emit()')),
 ('C', 'their FIN clears early', 'connection.py', 'Connection.on_fin', 37, ('self.ended = True', 'self.ended, self.early = True, {}')),
 ('W', 'not after our FIN', 'connection.py', 'Connection.on_fin', 37, ('not self.ended and', 'not self.ended and not self.closed and')),
 ('W', 'not while ours flies', 'connection.py', 'Connection.on_fin', 37, ('not self.ended and', 'not self.ended and not self.flight and')),
 ('W',
  'waits without looking at flight',
  'connection.py',
  'Connection.over',
  38,
  'if self.dead:\n'
  '    return True\n'
  'if not (self.ended and self.closed):\n'
  '    return False\n'
  'if self.waits:\n'
  '    return self.clock() - self.heard >= WAIT\n'
  'return not self.flight'),
 ('W', 'waits for the program to read', 'connection.py', 'Connection.over', 38, ('not self.flight', 'not self.flight and not self.received')),
 ('W', '0 is not known', 'connection.py', 'Connection.on_reset', 39, ('if self.wanted is None:', 'if not self.wanted:')),
 ('W', 'ack anything new', 'connection.py', 'Connection.on_reset', 39, ('segment.ack == self.next', 'segment.ack > self.oldest')),
 ('W', 'a RST also sets ended', 'connection.py', 'Connection.on_reset', 39, ('self.dead = "reset"', 'self.dead = "reset"\n            self.ended = True')),
 ('W', 'ack rule whenever something is in flight', 'connection.py', 'Connection.on_reset', 39, ('if self.wanted is None:', 'if self.flight:')),
 ('W', 'not after closed', 'connection.py', 'Connection.on_reset', 39, ('        if right:', '        if right and not self.closed:')),
 ('W', 'one in flight means SYN-SENT', 'connection.py', 'Connection.on_reset', 39, ('if self.wanted is None:', 'if len(self.flight) == 1:')),
 ('W', '0 is not known', 'connection.py', 'Connection.resend', 40, ('ACK if self.wanted is not None else 0', 'ACK if self.wanted else 0')),
 ('W', 'seq is oldest', 'connection.py', 'Connection.resend', 40, ('first.segment._replace(', 'first.segment._replace(seq=self.oldest, ')),
 ('W', 'counts tries', 'connection.py', 'Connection.resend', 40, ('first.again = True', 'first.again = True\n        self.tries += 1')),
 ('W', 'without the FIN', 'connection.py', 'Connection.resend', 40, ('first.segment.flags |', 'first.segment.flags & ~FIN |')),
 ('W', '999 bytes at most', 'connection.py', 'Connection.resend', 40, ('window=self.free())', 'window=self.free(), data=first.segment.data[:MSS - 1])')),
 ('W', 'never slower', 'connection.py', 'Connection.on_time', 42, ('            later(self.slower, True)\n', '')),
 ('W', 'slower without silence', 'connection.py', 'Connection.on_time', 42, ('later(self.slower, True)', 'later(self.slower, False)')),
 ('W', 'never probes', 'connection.py', 'Connection.on_time', 42, ('later(self.probe)', 'pass')),
 ('W',
  'dead when nothing flies',
  'connection.py',
  'Connection.on_time',
  42,
  ('            later(self.probe)', "            later(self.probe)\n            self.dead = self.dead or ('no answer' if self.clock() - self.heard > 600 else None)")),
 ('W', 'only if data', 'connection.py', 'Connection.on_time', 42, ('if self.flight:', 'if self.flight and self.flight[0].segment.data:')),
 ('W',
  'forgets the others in flight',
  'connection.py',
  'Connection.on_time',
  42,
  ('            self.resend()', '            self.resend()\n            self.flight = self.flight[:1]')),
 ('W', '0 is not known', 'connection.py', 'Connection.probe', 44, ('self.wanted is not None', 'self.wanted')),
 ('W', 'not when closing', 'connection.py', 'Connection.probe', 44, ('if self.todo and', 'if not self.closing and self.todo and')),
 ('W', 'not after their end', 'connection.py', 'Connection.probe', 44, ('if self.todo and', 'if not self.ended and self.todo and')),
 ('W',
  'never larger',
  'connection.py',
  'Connection.slower',
  46,
  ('self.enough = max(ahead(self.next, self.oldest) / 2, 2 * MSS)', 'self.enough = min(self.enough, max(ahead(self.next, self.oldest) / 2, 2 * MSS))')),
 ('W', 'tries grow', 'connection.py', 'Connection.on_repeat', 47, ('            self.resend()', '            self.tries += 1\n            self.resend()')),
 ('W', 'oldest and hole', 'connection.py', 'Connection.on_repeat', 47, ('self.repeats == 3 and self.hole is None', 'self.repeats == 3 and not self.hole')),
 ('W', 'not after our FIN', 'connection.py', 'Connection.on_repeat', 47, ('not self.flight', 'not self.flight or self.closed')),
 ('W', 'done only if oldest == hole', 'connection.py', 'Connection.fill_hole', 48, ('ahead(self.oldest, self.hole) >= 0', 'self.oldest == self.hole')),
 ('W', 'done when nothing flies', 'connection.py', 'Connection.fill_hole', 48, ('ahead(self.oldest, self.hole) >= 0', 'not self.flight')),
 ('W', 'slower each time', 'connection.py', 'Connection.fill_hole', 48, ('        self.resend()', '        self.slower(False)\n        self.resend()')),
 ('W', 'hole moves', 'connection.py', 'Connection.fill_hole', 48, ('        self.resend()', '        self.hole = self.next\n        self.resend()')),
 ('W', 'at least a MSS away', 'connection.py', 'Connection.fill_hole', 48, ('>= 0', '>= -MSS')),
 ('W',
  'speed after it',
  'connection.py',
  'Connection.fill_hole',
  48,
  ('            self.hole = None', '            if self.hole is not None:\n                self.speed = MSS\n            self.hole = None')),
 ('W', 'without hole True', 'connection.py', 'Connection.fill_hole', 48, ('return False', 'return self.hole is None and bool(self.flight)')),
 ('W',
  'does not resend what was sent again before',
  'connection.py',
  'Connection.fill_hole',
  48,
  ('        self.resend()', '        if not self.flight[0].again:\n            self.resend()')),
 ('W', 'ACK 0', 'stack.py', 'Stack.refuse', 49, ('if segment.flags & ACK:', 'if segment.ack:')),
 ('W', 'a server with app None is no server', 'stack.py', 'Stack.on_tcp', 50, ('segment.to_port in self.servers', 'self.servers.get(segment.to_port)')),
 ('W', 'app not for dead ones', 'stack.py', 'Stack.on_tcp', 50, ('if connection.app:', "if connection.app and not getattr(connection, 'dead', None):")),
 ('W', 'SYN exactly', 'stack.py', 'Stack.on_tcp', 50, ('segment.flags & (SYN | ACK | RST) == SYN', 'segment.flags == SYN')),
 ('W',
  'on_segment twice for the new one',
  'stack.py',
  'Stack.on_tcp',
  50,
  ('self.servers[segment.to_port])\n', 'self.servers[segment.to_port])\n            connection.on_segment(segment)\n')),
 ('W', 'app called', 'stack.py', 'Stack.connect', 51, ('return connection', 'connection.app and connection.app(connection)\n        return connection')),
 ('W', 'one port less', 'stack.py', 'Stack.connect', 51, ('65536', '65535')),
 ('W', 'split at any white space', 'web.py', 'read_request', 53, ('.split(" ")', '.split()')),
 ('W', 'get in small letters', 'web.py', 'read_request', 53, ('words[0] == "GET"', 'words[0].upper() == "GET"')),
 ('W', 'third word must be HTTP', 'web.py', 'read_request', 53, ('words[0] == "GET"', 'words[0] == "GET" and words[2].startswith("HTTP/")')),
 ('W', 'path begins with /', 'web.py', 'read_request', 53, ('words[0] == "GET"', 'words[0] == "GET" and words[1].startswith("/")')),
 ('W', 'GET anywhere in the first word', 'web.py', 'read_request', 53, ('words[0] == "GET"', '"GET" in words[0]'))]
