"""Provided, not an exercise: your network, as far as it goes.

    python3 run.py
"""

import json
import pathlib
from random import Random

from world import (ACK, ANSWER, ECHO, FIN, MSS, PING, PSH, QUESTION, SYN, TCP, TOO_OLD, UDP, Arp, Card, Datagram, Frame, Packet,
                   Ping, Route, Segment, Wire, World, ip_text)

HERE = pathlib.Path(__file__).resolve().parent


def line(label, text):
    print(f"  {label:<13} {text}", flush=True)


def lab(host, seed=1, **wires):
    """ann --- left --- middle --- right --- web. Two routers are between them."""
    world = World(seed)
    one, two, three = Wire(world, 0.002, **wires), Wire(world, 0.02, **wires), Wire(world, 0.002, **wires)

    def card(wire, number, ip):
        return Card(wire, f"02:00:00:00:00:{number:02x}", ip, ip.rsplit(".", 1)[0] + ".0/24")
    ends = card(one, 1, "10.0.1.2"), card(three, 6, "10.0.3.2")
    left, right = [card(one, 2, "10.0.1.1"), card(two, 3, "10.0.2.1")], [card(two, 4, "10.0.2.2"), card(three, 5, "10.0.3.1")]
    ann = host(world, [ends[0]], [Route("0.0.0.0/0", "10.0.1.1", ends[0])])
    host(world, left, [Route("10.0.3.0/24", "10.0.2.2", left[1])], router=True)
    host(world, right, [Route("10.0.1.0/24", "10.0.2.1", right[0])], router=True)
    web = host(world, [ends[1]], [Route("0.0.0.0/0", "10.0.3.1", ends[1])])
    return world, ann, web, (one, two, three)


def every(world, seconds, work):
    """Call work() again and again."""
    def again():
        work()
        world.at(seconds, again)
    again()


class Pair:
    """Two connections and a line between them, without all the rest. So you see TCP before the Stack exists."""

    def __init__(self, seed=1, delay=0.05, loss=0.0, shake=0.0, rate=None, queue=20000, show=False):
        from connection import Connection
        self.world, self.lost, self.count, self.again, self.log = World(seed), 0, 0, 0, []
        self.rate, self.queue, self.free_at, sizes = rate, queue, {}, {}
        random = self.world.random

        def sender(name, other):
            def transmit(segment):
                self.count += 1
                self.again += (name, segment.seq) in sizes and bool(segment.data)
                sizes[name, segment.seq] = 1
                gone, wait = random.random() < loss, 0.0
                if rate:
                    wait = max(0.0, self.free_at.get(name, 0.0) - self.world.now)
                    gone = gone or wait * rate > queue
                    if not gone:
                        wait += (len(segment.data) + 40) / rate
                        self.free_at[name] = self.world.now + wait
                if show:
                    print(f"    {self.world.now:5.2f}  {name:>4}  {segment}{'   LOST' if gone else ''}")
                self.lost += gone
                if not gone:
                    self.world.at(wait + delay + random.random() * shake, lambda: getattr(self, other).on_segment(segment))
            return transmit
        self.ann = Connection(50000, 80, random.randrange(2 ** 32), sender("ann", "web"), lambda: self.world.now)
        self.web = Connection(80, 50000, random.randrange(2 ** 32), sender("web", "ann"), lambda: self.world.now)


def names(web):
    """A program at port 53 that knows one name. It answers with 4 bytes."""
    from messages import write_datagram

    def answer(sender, question):
        ip = {b"web.home": bytes([10, 0, 3, 2])}.get(question.data, b"")
        web.send(sender, UDP, write_datagram("10.0.3.2", sender, Datagram(53, question.from_port, ip)))
    web.ports[53] = answer


def picture(pair, data):
    """Send data over a slow line, and draw how much was on its way."""
    from segments import ahead
    got, marks = [], []
    every(pair.world, 0.01, lambda: (pair.ann.on_time(), pair.web.on_time(), got.append(pair.web.read())))
    every(pair.world, 0.25, lambda: marks.append((ahead(pair.ann.next, pair.ann.oldest), pair.lost)))
    if not pair.ann.flight:
        pair.ann.emit(SYN)
    pair.ann.todo = data
    pair.world.run(120, until=lambda: sum(map(len, got)) >= len(data))
    return b"".join(got) == data, marks


def run():
    from frames import read_frame, write_arp, write_frame
    raw = write_frame(Frame("02:00:00:00:00:02", "02:00:00:00:00:01", 0x0800, b"hi"))
    line("a frame", f"{raw[:20].hex(' ')} ... {len(raw)} bytes")
    read_frame(raw)
    from frames import read_arp
    question = Arp(QUESTION, "02:00:00:00:00:01", "10.0.1.2", "00:00:00:00:00:00", "10.0.1.1")
    line("a question", f"{read_arp(write_arp(question)).ip} asks everybody: who has {question.to_ip}?")

    from packets import best_route, inside, read_packet, write_packet
    raw = write_packet(Packet("10.0.1.2", "10.0.3.2", UDP, b"hi"))
    read_packet(raw), inside("10.0.1.2", "10.0.1.0/24")
    routes = [Route("0.0.0.0/0", "10.0.1.1", None), Route("10.0.1.0/24", None, None)]
    line("a packet", f"from 10.0.1.2 to 10.0.3.2. The next step is {best_route(routes, '10.0.3.2').via}")

    from messages import read_datagram, read_ping, write_datagram, write_ping
    read_ping(write_ping(Ping(ECHO, 1, 1, b"")))
    read_datagram(Packet("10.0.1.2", "10.0.3.2", UDP, write_datagram("10.0.1.2", "10.0.3.2", Datagram(5000, 53, b"hi"))))

    from host import Host
    print()
    world, ann, web, wires = lab(Host)
    for number in (1, 2):
        start, sent = world.now, sum(len(w.log) for w in wires)
        ann.send("10.0.3.2", PING, write_ping(Ping(ECHO, 7, number, b"hello")))
        world.run(2, until=lambda: len(ann.pings) == number)
        line("ping" if number == 1 else "", f"{ann.pings[-1][0]} answers after {(world.now - start) * 1000:.0f} ms. {sum(len(w.log) for w in wires) - sent} frames for it"
             + (", because everybody had to ask for the next one first" if number == 1 else ""))
    way = []
    for ttl in range(1, 9):
        ann.send("10.0.3.2", PING, write_ping(Ping(ECHO, 8, ttl, b"")), ttl=ttl)
        world.run(1)
        way.append(ann.pings[-1][0])
        if ann.pings[-1][1].kind != TOO_OLD:
            break
    line("the way", " -> ".join(way))
    names(web)
    ann.ports[5000] = lambda sender, datagram: line("a name", f"web.home is {ip_text(datagram.data)}, says {sender}")
    ann.send("10.0.3.2", UDP, write_datagram("10.0.1.2", "10.0.3.2", Datagram(5000, 53, b"web.home")))
    world.run(1)

    from segments import ahead, read_segment, size, write_segment
    greeting = Segment(50000, 80, 1, 0, SYN, 8000)
    read_segment(Packet("10.0.1.2", "10.0.3.2", TCP, write_segment("10.0.1.2", "10.0.3.2", greeting)))
    ahead(size(greeting), 0)

    print("\n  a connection, and nothing gets lost:")
    pair = Pair(show=True)
    pair.ann.free()
    pair.ann.emit(SYN)
    pair.world.run(1)
    pair.ann.allowed()
    pair.ann.write(b"Do you hear me?")
    pair.world.run(1)
    pair.web.take(0, b""), pair.web.on_data(Segment(50000, 80, 0, 0, ACK, 0))
    heard = pair.web.read()
    pair.web.write(heard.upper())
    pair.world.run(1)
    line("", f"web heard {heard}, ann heard {pair.ann.read()}")
    pair.ann.finish(), pair.ann.close()
    pair.world.run(1)
    pair.web.on_fin(Segment(50000, 80, 0, 0, ACK, 0))
    pair.web.close()
    pair.world.run(1)
    pair.ann.over(), pair.ann.on_reset(Segment(80, 50000, 0, 0, 4, 0))
    line("", f"ann is in {pair.ann.state}, web is {pair.web.state}")

    book = Random(3).randbytes(100_000)
    pair = Pair(seed=5, loss=0.1, shake=0.02)
    pair.ann.emit(SYN)
    pair.ann.resend()
    whole, _ = picture(pair, book)
    pair.ann.measure(0.1), pair.ann.probe(), pair.ann.faster(0), pair.ann.slower(False)
    print()
    line("a bad line", f"100000 bytes, and every tenth segment gets lost. {pair.lost} of {pair.count} were lost.")
    line("", f"{pair.again} pieces of data were sent again. A lost ACK needs no repeat, because the next one says the same")
    line("", f"{'All bytes arrived, in the right order' if whole else 'NOT all bytes arrived'}. It took {pair.world.now:.0f} seconds")

    pair = Pair(seed=1, delay=0.04, rate=30_000, queue=3_500)
    pair.ann.on_repeat(Segment(80, 50000, 0, 0, FIN, 0)), pair.ann.fill_hole()
    whole, marks = picture(pair, book * 6)
    line("a slow line", f"it carries 30000 bytes per second, and nobody tells ann. {len(book) * 6 / pair.world.now:.0f} arrive.")
    line("", "The rest is lost time: while a hole is repaired, nothing new goes out")
    line("", "Bytes on their way, four times a second. x: something was thrown away")
    for level in range(8000, 0, -1000):
        print(f"  {level:>13} " + "".join("#" if flying >= level - 500 else " " for flying, _ in marks[:60]))
    print("  " + " " * 14 + "".join("x" if b[1] > a[1] else "-" for a, b in zip(marks, marks[1:61])))

    from stack import Stack
    from web import answer, read_request, site
    print()
    world, ann, web, wires = lab(Stack, seed=2, loss=0.03, shake=0.003)
    web.refuse(Packet("10.0.1.2", "10.0.3.2", TCP, b""), Segment(1, 2, 3, 4, 4, 5))
    web.on_tcp(Packet("10.0.1.2", "10.0.3.2", TCP, b""))
    every(world, 0.01, lambda: (ann.tick(), web.tick()))
    answer({}, "/"), read_request(b"")
    web.servers[80] = site({"/": b"<h1>Hello</h1>" + b"<p>All of this came through your own code.</p>" * 500})
    asked = b"GET / HTTP/1.1\r\nHost: web.home\r\n\r\n"
    page = []

    def reader(connection):
        page.append(connection.read())
        if connection.ended:
            connection.close()
    call = ann.connect("10.0.3.2", 80, reader)
    call.todo = asked
    start = world.now
    world.run(300, until=lambda: call.ended and not call.received)
    data = b"".join(page)
    head, _, body = data.partition(b"\r\n\r\n")
    line("a page", f"{head.splitlines()[0].decode()}, {len(body)} bytes in {world.now - start:.1f} seconds: {body[:14].decode()}...")
    line("", f"{sum(len(w.log) for w in wires)} frames on three wires, {sum(w.lost for w in wires)} of them lost")
    world.run(100)
    line("", f"after 100 seconds more, ann knows {len(ann.connections)} connections and web {len(web.connections)}")
    wires[0].save(HERE / "traffic.pcap")
    line("", "Everything that ann sent and got is in traffic.pcap. Wireshark can open it")
    line("the real one", "on Linux: sudo python3 linux.py, and then curl http://10.9.0.2/")


def next_stage():
    """The number and the name of the first function that is not written yet."""
    for lesson in json.loads((HERE / "lessons.json").read_text(encoding="utf-8")):
        if f'NotImplementedError("{lesson["target"]}")' in (HERE / lesson["file"]).read_text(encoding="utf-8"):
            return f"stage {lesson['id']}, {lesson['target'].split('.')[-1]} in {lesson['file']}"
    return "the function that is missing"


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError:
        print(f"\n  Next: {next_stage()}. Then run this again.")
