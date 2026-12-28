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
        if self.done:
            return
        self.done, self.value, self.error = True, value, error
        for work in self.friends:
            self.loop.soon(work)
        self.friends = []

    def then(self, work):
        """Call work() soon after this is settled, also if it is settled already."""
        if self.done:
            self.loop.soon(work)
        else:
            self.friends.append(work)

    def __await__(self):
        """If the value is not here, yield this Future. Then return the value, or raise the error."""
        if not self.done:
            yield self
        if self.error:
            raise self.error
        return self.value


class Task(Future):
    """Given: a Future that runs a coroutine, and is settled when that ends. wants: the Future it waits for."""

    def __init__(self, loop, coro):
        super().__init__(loop)
        self.coro, self.wants = coro, None
        loop.soon(self.step)

    def step(self, error=None):
        """Let the code go on until its next await, or raise error there. Then wait for what it wants."""
        try:
            self.wants = self.coro.throw(error) if error else self.coro.send(None)
        except StopIteration as end:
            self.settle(end.value)
        except Exception as wrong:
            self.settle(error=wrong)
        else:
            wants = self.wants
            wants.then(lambda: self.wants is wants and self.step())

    def cancel(self):
        """Raise Cancelled where the code waits now. What it was waiting for does not matter any more."""
        if not self.done:
            self.wants = None
            self.loop.soon(lambda: self.done or self.step(Cancelled()))


async def sleep(loop, seconds):
    """Wait so long. If we are cancelled, cancel the timer too."""
    future = Future(loop)
    timer = loop.later(seconds, future.settle)
    try:
        await future
    finally:
        loop.cancel(timer)


async def ready(loop, table, sock):
    """Wait until sock is ready. table is loop.readers or loop.writers. Afterwards it is not in there any more."""
    future = Future(loop)
    table[sock] = future.settle
    try:
        await future
    finally:
        table.pop(sock, None)


async def within(loop, seconds, coro):
    """What coro returns, but after so many seconds: cancel it, and raise TimeoutError."""
    task = Task(loop, coro)
    late = []
    timer = loop.later(seconds, lambda: (late.append(1), task.cancel()))
    try:
        return await task
    except Cancelled as error:
        if late and error is task.error:        # if not, somebody cancelled us too
            raise TimeoutError from None
        raise
    finally:
        loop.cancel(timer)
        task.cancel()
