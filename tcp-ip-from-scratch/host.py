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
        # TODO: stage 15: Ask first, then send
        raise NotImplementedError("Host.hand_over")

    def on_arp(self, card, arp):
        """Learn who sent it, send what was waiting for them, and answer a question for this card."""
        # TODO: stage 16: Answer, and learn
        raise NotImplementedError("Host.on_arp")

    def send(self, to, protocol, data, ttl=64):
        """Send data to this address. Returns False if no route leads there."""
        # TODO: stage 17: Out it goes
        raise NotImplementedError("Host.send")

    def pass_on(self, packet):
        """What a router does: one step less in ttl, then on to the next. If none is left, tell the sender."""
        # TODO: stage 18: The next step
        raise NotImplementedError("Host.pass_on")

    def on_packet(self, packet):
        """For one of my cards: to the handler for its protocol. For somebody else: pass it on, if I am a router."""
        # TODO: stage 21: For me?
        raise NotImplementedError("Host.on_packet")

    def on_frame(self, card, data):
        """Bytes arrive. Ignore what is for another card, and what cannot be read."""
        # TODO: stage 22: It is alive
        raise NotImplementedError("Host.on_frame")

    def on_ping(self, packet):
        """Send an ECHO back as a REPLY, with the same id, number and data. Keep all others in pings."""
        # TODO: stage 19: Yes, I am here
        raise NotImplementedError("Host.on_ping")

    def on_datagram(self, packet):
        """Give the datagram to the program that waits at its port. If there is none, forget it."""
        # TODO: stage 20: To the right program
        raise NotImplementedError("Host.on_datagram")
