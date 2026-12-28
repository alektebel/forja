"""
async and await, made by hand: code that looks as if it waits, but the loop goes on.

DESIGN DECISION: what does `await` do?
  Python knows only this: `await x` asks x.__await__() for a generator, and what that yields comes
  out of coro.send(None). All the rest is up to us. CHOSEN: a Future yields itself. So the Task
  gets the Future that its code waits for, and goes on when it is settled.
"""


class Cancelled(Exception):
    """Given: raised inside of a task that has to stop."""


class Future:
    """Given: a value that will come. done: has it come? error: or this went wrong."""

    def __init__(self, loop):
        self.loop, self.done, self.value, self.error, self.friends = loop, False, None, None, []

    def settle(self, value=None, error=None):
        """The value, or the error, is here. Only the first one counts. Everybody who waits will be called soon."""
        # TODO: stage 45: A value that will come
        raise NotImplementedError("Future.settle")

    def then(self, work):
        """Call work() soon after this is settled, also if it is settled already."""
        # TODO: stage 46: Tell me when it is here
        raise NotImplementedError("Future.then")

    def __await__(self):
        """If the value is not here, yield this Future. Then return the value, or raise the error."""
        # TODO: stage 47: What await does
        raise NotImplementedError("Future.__await__")


class Task(Future):
    """Given: a Future that runs a coroutine, and is settled when that ends. wants: the Future it waits for."""

    def __init__(self, loop, coro):
        super().__init__(loop)
        self.coro, self.wants = coro, None
        loop.soon(self.step)

    def step(self, error=None):
        """Let the code go on until its next await, or raise error there. Then wait for what it wants."""
        # TODO: stage 48: Run the code
        raise NotImplementedError("Task.step")

    def cancel(self):
        """Raise Cancelled where the code waits now. What it was waiting for does not matter any more."""
        # TODO: stage 49: Stop, please
        raise NotImplementedError("Task.cancel")


async def sleep(loop, seconds):
    """Wait so long. If we are cancelled, cancel the timer too."""
    # TODO: stage 50: Sleep without stopping others
    raise NotImplementedError("sleep")


async def ready(loop, table, sock):
    """Wait until sock is ready. table is loop.readers or loop.writers. Afterwards it is not in there any more."""
    # TODO: stage 51: Wait for a socket
    raise NotImplementedError("ready")


async def within(loop, seconds, coro):
    """What coro returns, but after so many seconds: cancel it, and raise TimeoutError."""
    # TODO: stage 52: Not longer than that
    raise NotImplementedError("within")
