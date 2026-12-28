"""
A computer: it asks for addresses, sends, receives, and passes on what is not for it.
"""

from frames import read_arp, read_frame, write_arp, write_frame
from messages import read_datagram, read_ping, write_ping
from packets import best_route, read_packet, write_packet
from world import (ANSWER, ARP, ECHO, EVERYBODY, IP, NOBODY, PING, QUESTION, TOO_OLD, REPLY, UDP, Arp, Frame, Packet,
                   Ping, Route)


class Host:
    """Given: cards, its network cards. routes, for best_route. A router is a Host with router=True.

    macs      what it learned: ip -> mac
    waiting   packets for somebody whose mac it does not know yet: ip -> list of packets
    pings     what came back: (from whom, Ping)
    ports     programs that wait for datagrams: port -> function(sender, datagram)
    handlers  protocol -> function(packet)
    """

    def __init__(self, world, cards, routes=(), router=False):
        self.world, self.cards, self.router = world, cards, router
        self.routes = [Route(card.net, None, card) for card in cards] + list(routes)
        self.macs, self.waiting, self.pings, self.ports = {}, {}, [], {}
        self.handlers = {PING: self.on_ping, UDP: self.on_datagram}
        for card in cards:
            card.plug(lambda data, card=card: self.on_frame(card, data))

    def transmit(self, card, mac, kind, data):
        """Given: one frame goes out."""
        card.send(write_frame(Frame(mac, card.mac, kind, data)))

    def hand_over(self, card, ip, packet):
        """Send the packet to the computer with this ip, on the wire of this card. If its mac is unknown, ask."""
        if ip in self.macs:
            self.transmit(card, self.macs[ip], IP, write_packet(packet))
        else:
            self.waiting.setdefault(ip, []).append(packet)
            self.transmit(card, EVERYBODY, ARP, write_arp(Arp(QUESTION, card.mac, card.ip, NOBODY, ip)))

    def on_arp(self, card, arp):
        """Learn who sent it, send what was waiting for them, and answer a question for this card."""
        if arp.to_ip != card.ip:
            return
        self.macs[arp.ip] = arp.mac
        for packet in self.waiting.pop(arp.ip, []):
            self.hand_over(card, arp.ip, packet)
        if arp.kind == QUESTION:
            self.transmit(card, arp.mac, ARP, write_arp(Arp(ANSWER, card.mac, card.ip, arp.mac, arp.ip)))

    def send(self, to, protocol, data, ttl=64):
        """Send data to this address. Returns False if no route leads there."""
        route = best_route(self.routes, to)
        if route is None:
            return False
        self.hand_over(route.card, route.via or to, Packet(route.card.ip, to, protocol, data, ttl))
        return True

    def pass_on(self, packet):
        """What a router does: one step less in ttl, then on to the next. If none is left, tell the sender."""
        route = best_route(self.routes, packet.to)
        if packet.ttl <= 1:
            self.send(packet.sender, PING, write_ping(Ping(TOO_OLD, 0, 0, write_packet(packet)[:28])))
        elif route:
            self.hand_over(route.card, route.via or packet.to, packet._replace(ttl=packet.ttl - 1))

    def on_packet(self, packet):
        """For one of my cards: to the handler for its protocol. For somebody else: pass it on, if I am a router."""
        if packet.to in [card.ip for card in self.cards]:
            if packet.protocol in self.handlers:
                self.handlers[packet.protocol](packet)
        elif self.router:
            self.pass_on(packet)

    def on_frame(self, card, data):
        """Bytes arrive. Ignore what is for another card, and what cannot be read."""
        frame = read_frame(data)
        if frame is None or frame.to not in (card.mac, EVERYBODY):
            return
        if frame.kind == ARP and (arp := read_arp(frame.data)):
            self.on_arp(card, arp)
        elif frame.kind == IP and (packet := read_packet(frame.data)):
            self.on_packet(packet)

    def on_ping(self, packet):
        """Send an ECHO back as a REPLY, with the same id, number and data. Keep all others in pings."""
        ping = read_ping(packet.data)
        if ping and ping.kind == ECHO:
            self.send(packet.sender, PING, write_ping(ping._replace(kind=REPLY)))
        elif ping:
            self.pings.append((packet.sender, ping))

    def on_datagram(self, packet):
        """Give the datagram to the program that waits at its port. If there is none, forget it."""
        datagram = read_datagram(packet)
        if datagram and datagram.to_port in self.ports:
            self.ports[datagram.to_port](packet.sender, datagram)
