"""
One conversation with a client. It knows no sockets, only bytes that come and bytes that must go.

DESIGN DECISION: who knows the language, and who knows the network?
  CHOSEN: this file knows only the language. So blocking servers, threads, events and async/await
  all use it, and the difference between them is only who waits for whom.
"""

from messages import take_command, write_reply


class Visit:
    """Given: came: bytes that are no complete command yet. out: bytes to send. over: no more commands."""

    def __init__(self, store):
        self.store, self.came, self.out, self.over = store, b"", b"", False

    def reply(self, words):
        """Answer one command. QUIT is answered here, because it is about this visit."""
        # TODO: stage 16: One answer
        raise NotImplementedError("Visit.reply")

    def hear(self, data):
        """Bytes have come. Answer every command that is complete now. After a mistake in the language: stop."""
        # TODO: stage 17: Whatever comes in
        raise NotImplementedError("Visit.hear")
