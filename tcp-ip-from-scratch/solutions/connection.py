"""
One end of a TCP connection. The wire loses, doubles and mixes up, and the program sees none of it.

DESIGN DECISION: how do we know what a connection is doing?
  The standard draws 11 states and the ways between them.
  CHOSEN: remember a few facts, such as "their end has come". Each function looks at the facts
  that it needs. The names of the states follow from them: see `state`.

DESIGN DECISION: who repeats what was lost?
  SYN, data and FIN can all get lost. CHOSEN: all three use up numbers, so all three wait in the
  same list, `flight`, until they are confirmed. One function repeats them all.
"""

from segments import ahead, size
from world import ACK, FIN, MSS, PSH, RST, SYN, Segment

ROOM = 8000                 # so many bytes we keep for a program that does not read them
WAIT = 60.0                 # so many seconds the one who closed first stays, in case the other asks again
TRIES = 12                  # so often in a row we repeat something without any answer


def later(work, *args):
    """Given: do it if this function is written already. If not, go on without it."""
    try:
        return work(*args)
    except NotImplementedError:
        return None


class Flight:
    """Given: a segment that is on its way. sent: when. again: whether it was sent more than once."""

    def __init__(self, segment, sent):
        self.segment, self.sent, self.again = segment, sent, False


class Connection:
    """Given: the facts. `transmit(segment)` sends one, and `clock()` says what time it is.

    going out                                   coming in
      oldest    first number not confirmed        wanted    next number we want. None before their SYN
      next      number for the next byte          early     what came too early: number -> bytes
      flight    sent, not confirmed               received  bytes for the program
      todo      bytes not sent yet                ended     their FIN has come
      window    so much they have room for
      closing   the program wants to close        alarm     when to repeat
      closed    our FIN is out                    tries     so often repeated without an answer
      waits     we closed first                   dead      why it is over, or None
    """

    def __init__(self, from_port, to_port, start, transmit, clock):
        self.from_port, self.to_port, self.transmit, self.clock = from_port, to_port, transmit, clock
        self.oldest = self.next = start
        self.flight, self.todo, self.window = [], b"", 0
        self.closing = self.closed = self.waits = False
        self.wanted, self.early, self.received, self.ended = None, {}, b"", False
        self.alarm, self.tries, self.heard, self.dead = 0.0, 0, clock(), None
        self.timeout, self.usual, self.spread = 1.0, None, 0.0           # for measure
        self.speed, self.enough = 2.0 * MSS, 1e9                         # for faster and slower
        self.repeats, self.hole = 0, None                                # for on_repeat and fill_hole
        self.app = None

    # Given: what a program uses. Also read(), below.
    def write(self, data):
        if not self.closing and not self.dead:
            self.todo += data
            self.push()

    def close(self):
        self.closing = True
        later(self.finish)

    def on_segment(self, segment):
        """Given: a segment has arrived. This calls everything that you write."""
        if segment.flags & RST:
            return later(self.on_reset, segment)
        if self.wanted is None and segment.flags & ACK and segment.ack != self.next:
            # It answers something that we never said. It belongs to an old connection, so tell them.
            return self.transmit(Segment(self.from_port, self.to_port, segment.ack, 0, RST, 0))
        # Data, SYN and FIN need an answer. An old number too: that is how others ask if we are still here.
        answer = size(segment) or self.wanted is not None and ahead(segment.seq, self.wanted) < 0
        if segment.flags & SYN:
            self.on_syn(segment)
            segment = segment._replace(seq=(segment.seq + 1) % 2 ** 32)     # the data comes after the SYN
        elif self.wanted is None or not segment.flags & ACK:
            return
        self.tries, self.heard, before = 0, self.clock(), self.next
        if segment.flags & ACK and ahead(segment.ack, self.next) > 0:
            return self.emit()                          # they confirm what we never sent
        first = self.flight[0] if self.flight else None
        confirmed = self.on_ack(segment) if segment.flags & ACK else 0
        if confirmed:
            if not first.again:
                later(self.measure, self.clock() - first.sent)
            if not later(self.fill_hole):
                later(self.faster, confirmed)
        else:
            later(self.on_repeat, segment)
        later(self.on_data, segment)
        later(self.on_fin, segment)
        later(self.push)
        later(self.finish)
        if answer and self.next == before:       # nothing went out that has the ACK with it
            self.emit()

    @property
    def state(self):
        """Given: the name that the standard has for these facts."""
        if self.dead or self.next == self.oldest and self.wanted is None:
            return "CLOSED"
        if self.wanted is None:
            return "SYN-SENT"
        if self.flight and self.flight[0].segment.flags & SYN:
            return "SYN-RECEIVED"
        if not self.closed:
            return "CLOSE-WAIT" if self.ended else "ESTABLISHED"
        if self.flight:
            return ("CLOSING" if self.waits else "LAST-ACK") if self.ended else "FIN-WAIT-1"
        return ("TIME-WAIT" if self.waits else "CLOSED") if self.ended else "FIN-WAIT-2"

    # --- the beginning ---

    def free(self):
        """How many bytes there is still room for. The other end must not send more."""
        return max(0, ROOM - len(self.received))

    def emit(self, flags=0, data=b""):
        """Send one segment. If it uses numbers, it stays in flight until it is confirmed."""
        if self.wanted is not None:
            flags |= ACK
        segment = Segment(self.from_port, self.to_port, self.next, self.wanted or 0, flags, self.free(), data)
        if size(segment):
            if not self.flight:
                self.alarm = self.clock() + self.timeout
            self.flight.append(Flight(segment, self.clock()))
            self.next = (self.next + size(segment)) % 2 ** 32
        self.transmit(segment)

    def on_syn(self, segment):
        """The other end tells its first number. If we have not told ours yet, do it now."""
        if self.wanted is not None:
            return
        self.wanted = (segment.seq + 1) % 2 ** 32
        self.window = segment.window
        if self.next == self.oldest:
            self.emit(SYN)

    def on_ack(self, segment):
        """They have everything before segment.ack. Returns how many numbers are newly confirmed."""
        new = ahead(segment.ack, self.oldest)
        if new < 0 or ahead(segment.ack, self.next) > 0:
            return 0
        self.window = segment.window
        if new:
            self.oldest = segment.ack
            self.flight = [f for f in self.flight if ahead(f.segment.seq + size(f.segment), segment.ack) > 0]
            self.alarm = self.clock() + self.timeout
        return new

    # --- data ---

    def allowed(self):
        """How many more bytes may go out now: what they have room for, less what is on its way."""
        return max(0, min(self.window, int(self.speed)) - ahead(self.next, self.oldest))

    def push(self):
        """Send what is in todo, in pieces of MSS at most, as far as it is allowed."""
        while self.wanted is not None and self.todo and (count := min(MSS, len(self.todo), self.allowed())):
            data, self.todo = self.todo[:count], self.todo[count:]
            self.emit(PSH, data)

    def take(self, seq, data):
        """Add what is new in data to received. Returns False if something before it is missing."""
        known = ahead(self.wanted, seq)
        if known < 0:
            return False
        new = data[known:][:self.free()]
        self.received += new
        self.wanted = (self.wanted + len(new)) % 2 ** 32
        return True

    def on_data(self, segment):
        """Take the data. If it came too early, keep it, and look at what was kept each time something fits."""
        if segment.data and not self.ended and ahead(segment.seq, self.wanted) < ROOM:
            self.early[segment.seq] = segment.data
        for seq in sorted(self.early, key=lambda seq: ahead(seq, self.wanted)):
            if self.take(seq, self.early[seq]):
                del self.early[seq]

    def read(self, most=ROOM):
        """The program takes up to so many bytes. If there was hardly any room and now there is, tell the other end."""
        full = self.free() < MSS
        data, self.received = self.received[:most], self.received[most:]
        if full and self.free() >= MSS:
            self.emit()
        return data

    # --- the end ---

    def finish(self):
        """If the program wants to close and everything was sent, send FIN, once."""
        if self.closing and not self.closed and not self.todo and self.wanted is not None:
            self.closed, self.waits = True, not self.ended
            self.emit(FIN)

    def on_fin(self, segment):
        """Their last segment. It counts only if all their data has come."""
        if segment.flags & FIN and not self.ended and ahead(segment.seq + len(segment.data), self.wanted) == 0:
            self.ended = True
            self.wanted = (self.wanted + 1) % 2 ** 32

    def over(self):
        """Whether this connection can be forgotten."""
        if self.dead:
            return True
        done = self.ended and self.closed and not self.flight
        return done and (not self.waits or self.clock() - self.heard >= WAIT)

    def on_reset(self, segment):
        """The other end does not know this connection. Believe it only with the right number."""
        if self.wanted is None:
            right = segment.flags & ACK and segment.ack == self.next
        else:
            right = segment.seq == self.wanted
        if right:
            self.dead = "reset"

    # --- what gets lost ---

    def resend(self):
        """Send the oldest segment in flight again, with what we want and have room for now."""
        first = self.flight[0]
        first.again = True
        flags = first.segment.flags | (ACK if self.wanted is not None else 0)
        self.transmit(first.segment._replace(ack=self.wanted or 0, flags=flags, window=self.free()))

    def wait_longer(self):
        """No answer came, so the next one may take longer too: twice as long, but not more than a minute."""
        self.timeout = min(60.0, self.timeout * 2)

    def on_time(self):
        """Called often. If the alarm is over, repeat the oldest segment, or ask for room. After too many tries, give up."""
        if self.dead or self.clock() < self.alarm:
            return
        if self.flight:
            self.tries += 1
            if self.tries > TRIES:
                self.dead = "no answer"
                return
            later(self.slower, True)
            self.resend()
            self.wait_longer()
        else:
            later(self.probe)
        self.alarm = self.clock() + self.timeout

    def measure(self, seconds):
        """One answer took so long. Set the timeout to the usual time, and four times how much it varies."""
        if self.usual is None:
            self.usual, self.spread = seconds, seconds / 2
        else:
            self.spread += (abs(seconds - self.usual) - self.spread) / 4
            self.usual += (seconds - self.usual) / 8
        self.timeout = max(0.2, self.usual + 4 * self.spread)

    def probe(self):
        """They have no room, and their message that there is some may be lost. Send one byte to get an answer."""
        if self.todo and self.window == 0 and self.wanted is not None:
            data, self.todo = self.todo[:1], self.todo[1:]
            self.emit(PSH, data)

    # --- how fast ---

    def faster(self, confirmed):
        """All is well, so more may be on its way: twice as much each time, or carefully one MSS more."""
        if self.speed < self.enough:
            self.speed += min(confirmed, MSS)
        else:
            self.speed += MSS * MSS / self.speed

    def slower(self, silence):
        """Something was lost. Half of what was on its way is enough. After silence, begin again with one MSS."""
        self.hole = self.next
        self.enough = max(ahead(self.next, self.oldest) / 2, 2 * MSS)
        self.speed = MSS if silence else self.enough

    def on_repeat(self, segment):
        """They confirm the same number again: a later segment came, and one is missing. After 3, do not wait."""
        if segment.ack != self.oldest or size(segment) or not self.flight:
            return
        self.repeats += 1
        if self.repeats == 3 and self.hole is None:
            self.slower(False)
            self.resend()

    def fill_hole(self):
        """After a repair: is everything confirmed that was on its way then? If not, repeat the next one, return True."""
        self.repeats = 0
        if self.hole is None or ahead(self.oldest, self.hole) >= 0:
            self.hole = None
            return False
        self.resend()
        return True
