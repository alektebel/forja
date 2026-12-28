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
        # TODO: stage 27: How much room is there?
        raise NotImplementedError("Connection.free")

    def emit(self, flags=0, data=b""):
        """Send one segment. If it uses numbers, it stays in flight until it is confirmed."""
        # TODO: stage 28: Say something
        raise NotImplementedError("Connection.emit")

    def on_syn(self, segment):
        """The other end tells its first number. If we have not told ours yet, do it now."""
        # TODO: stage 29: Hello
        raise NotImplementedError("Connection.on_syn")

    def on_ack(self, segment):
        """They have everything before segment.ack. Returns how many numbers are newly confirmed."""
        # TODO: stage 30: They have it
        raise NotImplementedError("Connection.on_ack")

    # --- data ---

    def allowed(self):
        """How many more bytes may go out now: what they have room for, less what is on its way."""
        # TODO: stage 31: Not too much at once
        raise NotImplementedError("Connection.allowed")

    def push(self):
        """Send what is in todo, in pieces of MSS at most, as far as it is allowed."""
        # TODO: stage 32: Send the text
        raise NotImplementedError("Connection.push")

    def take(self, seq, data):
        """Add what is new in data to received. Returns False if something before it is missing."""
        # TODO: stage 33: What is new in it?
        raise NotImplementedError("Connection.take")

    def on_data(self, segment):
        """Take the data. If it came too early, keep it, and look at what was kept each time something fits."""
        # TODO: stage 34: In the right order
        raise NotImplementedError("Connection.on_data")

    def read(self, most=ROOM):
        """The program takes up to so many bytes. If there was hardly any room and now there is, tell the other end."""
        # TODO: stage 35: There is room again
        raise NotImplementedError("Connection.read")

    # --- the end ---

    def finish(self):
        """If the program wants to close and everything was sent, send FIN, once."""
        # TODO: stage 36: Goodbye
        raise NotImplementedError("Connection.finish")

    def on_fin(self, segment):
        """Their last segment. It counts only if all their data has come."""
        # TODO: stage 37: They have finished
        raise NotImplementedError("Connection.on_fin")

    def over(self):
        """Whether this connection can be forgotten."""
        # TODO: stage 38: When may I forget?
        raise NotImplementedError("Connection.over")

    def on_reset(self, segment):
        """The other end does not know this connection. Believe it only with the right number."""
        # TODO: stage 39: I do not know you
        raise NotImplementedError("Connection.on_reset")

    # --- what gets lost ---

    def resend(self):
        """Send the oldest segment in flight again, with what we want and have room for now."""
        # TODO: stage 40: Again
        raise NotImplementedError("Connection.resend")

    def wait_longer(self):
        """No answer came, so the next one may take longer too: twice as long, but not more than a minute."""
        # TODO: stage 41: How long do you wait?
        raise NotImplementedError("Connection.wait_longer")

    def on_time(self):
        """Called often. If the alarm is over, repeat the oldest segment, or ask for room. After too many tries, give up."""
        # TODO: stage 42: The alarm rings
        raise NotImplementedError("Connection.on_time")

    def measure(self, seconds):
        """One answer took so long. Set the timeout to the usual time, and four times how much it varies."""
        # TODO: stage 43: How long is usual?
        raise NotImplementedError("Connection.measure")

    def probe(self):
        """They have no room, and their message that there is some may be lost. Send one byte to get an answer."""
        # TODO: stage 44: Hello? Is there room now?
        raise NotImplementedError("Connection.probe")

    # --- how fast ---

    def faster(self, confirmed):
        """All is well, so more may be on its way: twice as much each time, or carefully one MSS more."""
        # TODO: stage 45: How fast is the network?
        raise NotImplementedError("Connection.faster")

    def slower(self, silence):
        """Something was lost. Half of what was on its way is enough. After silence, begin again with one MSS."""
        # TODO: stage 46: Too fast
        raise NotImplementedError("Connection.slower")

    def on_repeat(self, segment):
        """They confirm the same number again: a later segment came, and one is missing. After 3, do not wait."""
        # TODO: stage 47: Three times the same
        raise NotImplementedError("Connection.on_repeat")

    def fill_hole(self):
        """After a repair: is everything confirmed that was on its way then? If not, repeat the next one, return True."""
        # TODO: stage 48: And the next one?
        raise NotImplementedError("Connection.fill_hole")
