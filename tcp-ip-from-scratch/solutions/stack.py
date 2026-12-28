"""
Many connections at once: which one is this segment for?
"""

from connection import Connection
from host import Host
from segments import read_segment, size, write_segment
from world import ACK, RST, SYN, TCP, Segment


class Stack(Host):
    """Given: a Host that knows TCP.

    connections   (my port, their ip, their port) -> Connection
    servers       my port -> function(connection), called whenever something has changed
    """

    def __init__(self, world, cards, routes=(), router=False):
        super().__init__(world, cards, routes, router)
        self.connections, self.servers = {}, {}
        self.handlers[TCP] = self.on_tcp

    def make(self, port, ip, to_port, app):
        """Given: a new Connection, in the table. Its first number is chance, so that nobody can guess it."""
        def transmit(segment):
            self.send(ip, TCP, write_segment(self.source(ip), ip, segment))
        connection = Connection(port, to_port, self.world.random.randrange(2 ** 32), transmit, lambda: self.world.now)
        connection.app = app
        self.connections[port, ip, to_port] = connection
        return connection

    def source(self, ip):
        """Given: my address on the way to this ip."""
        from packets import best_route
        route = best_route(self.routes, ip)
        return route.card.ip if route else self.cards[0].ip

    def refuse(self, packet, segment):
        """Nobody waits for this segment. Tell the sender, in a way that they will believe."""
        if segment.flags & RST:
            return
        if segment.flags & ACK:
            answer = Segment(segment.to_port, segment.from_port, segment.ack, 0, RST, 0)
        else:
            answer = Segment(segment.to_port, segment.from_port, 0, (segment.seq + size(segment)) % 2 ** 32, RST | ACK, 0)
        self.send(packet.sender, TCP, write_segment(packet.to, packet.sender, answer))

    def on_tcp(self, packet):
        """Find the connection for this segment. A SYN for a server makes a new one. For all others: refuse."""
        segment = read_segment(packet)
        if segment is None:
            return
        connection = self.connections.get((segment.to_port, packet.sender, segment.from_port))
        if connection is None and segment.flags & (SYN | ACK | RST) == SYN and segment.to_port in self.servers:
            connection = self.make(segment.to_port, packet.sender, segment.from_port, self.servers[segment.to_port])
        if connection is None:
            self.refuse(packet, segment)
            return
        connection.on_segment(segment)
        if connection.app:
            connection.app(connection)

    def connect(self, ip, port, app=None):
        """Open a connection from a port that is free for this, and return it."""
        mine = next(p for p in range(50000, 65536) if (p, ip, port) not in self.connections)
        connection = self.make(mine, ip, port, app)
        connection.emit(SYN)
        return connection

    def tick(self):
        """Called often: look at the alarm of each connection, and forget those that are over."""
        for connection in self.connections.values():
            connection.on_time()
        self.connections = {key: c for key, c in self.connections.items() if not c.over()}
