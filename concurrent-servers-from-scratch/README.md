# Concurrent Servers from Scratch

You build a server that speaks the language of Redis, and then you build it three times more.
At the end, the real `redis-cli` and `redis-benchmark` talk to your code:

```
$ python3 real.py events
$ redis-cli -p 7000 SET a 41
OK
$ redis-cli -p 7000 INCR a
(integer) 42
```

The question of the course is: one client is slow. What happens to the others? Five clients
come, and `ann` does nothing for 30 seconds between two questions:

```
  blocking. One sign for each second. -: connected, #: something came
                ann #-----------------------------#                  first answer after 0 s
                bob   ----------------------------#                  first answer after 28 s

  events. One sign for each second. -: connected, #: something came
                ann #-----------------------------#                  first answer after 0 s
                bob   #                                              first answer after 0 s
```

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your servers can do now
```

The pages say `forja …`. That command is `./forja`, in the root of the repository. In place
of `forja test …`, `python3 check.py N` here does the same. You need Python 3 and nothing else.
The page for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-6 | `messages.py` | Commands and answers as bytes, however the network cuts them |
| 7-15 | `store.py` | Keys and values, and keys that die |
| 16-17 | `visit.py` | One conversation, without a network |
| 18-20 | `blocking.py` | **A real server**, for one client after the other |
| 21-27 | `threads.py` | A thread for each client, and a lock for what they share |
| 28-34 | `loop.py` | One loop that sleeps until something can be done |
| 35-44 | `events.py` | **One thread for everybody**, with limits for clients that are slow or silent |
| 45-52 | `future.py` | async and await, made by hand |
| 53-56 | `waiting.py` | **The same server again**, and it looks like the first one |

Given, not exercises: `world.py` (sockets and clients that exist only here, and a clock that
jumps), `run.py`, and `real.py`, which starts your server with real sockets.

## Decisions

- **The language does not know the network.** `visit.py` turns bytes into bytes. So the four
  servers differ only in who waits for whom.
- **A simulated world for the checks.** A minute of silence costs nothing, and the same start
  gives the same story. The sockets have the same functions as real ones, so your code runs
  with `real.py` too. Only its `threads` are real: they run your `blocking.talk`, with a lock.
- **Threads are generators.** Real threads change places wherever they want, and a mistake
  shows itself once in a million times. Here the check chooses the order.
- **`async def` is Python's, and all the rest is yours.** The loop, the Future and the Task are
  a little more than 100 lines. `asyncio` is not used.

## Where it stops

- 11 commands. No lists, no publish and subscribe, nothing on disk: after a restart the store
  is empty.
- No password. `real.py` can only be reached from this computer. Leave it like that.
- `real.py` uses `select`, which knows at most 1024 sockets, and looks at all of them each time.
  Nobody counts the guests, so with too many the server stops. Real servers use epoll and a limit.
- A cancelled timer stays in the heap until its time comes. Each command of a client leaves
  one or two there for 60 seconds, so a very busy server needs a lot of memory for them.
- A client who sends more after `QUIT`, or after a mistake in the language, can lose the end of
  the answer: we close while its bytes are still unread, and then the system resets the connection.
- A command that is not complete is read again from the start with each new piece. That is fine
  for small ones. A `DEL` with 1000 words of 2000 bytes takes many seconds, and Redis needs
  milliseconds. A long answer is copied again for each piece that goes out, too.
- Only the events server removes dead keys that nobody asks for, and only it can stop politely.
- A typed line must end with `\r\n`. telnet does that, `nc` alone does not.
- `FULL` is tested after each piece that was read. One piece can hold hundreds of `GET` for a
  large value, and all of these answers are made at once.
- A Task that ends with an error which nobody awaits says nothing. asyncio prints a warning.
- Redis refuses `INCR` for a value such as `007`, and counts up to 19 digits. Here 007 is 7,
  and the limit is 18 digits: `INCR` can go one step above it, and then says "not a number".
- In the usual Python, only one thread calculates at a time. To use more processors you need
  more processes, or a Python without the GIL.

`python3 validate_course.py` tests the official code in `solutions/`: random clients in the
simulated world and with real sockets. `python3 validate_course.py redis` sends the same
commands to the real Redis and compares the answers. For your own code there are `check.py`,
`run.py` and `real.py`.

The order of the servers is that of Eli Bendersky's
[Programming concurrent servers](https://eli.thegreenplace.net/2017/concurrent-servers-part-1-introduction/).
Next: `mqtt-broker-from-scratch`, where clients talk to each other through your server.
