# TCP/IP from Scratch

You build the network stack of a computer, from the bytes on the cable to a web page. At the
end, the `curl` on your own computer asks your code for a page, and it answers:

```
$ sudo python3 linux.py 0.1          one frame in ten gets lost
$ curl http://10.9.0.2/
```

Before that you see it in a small simulated world. Here a line carries 30000 bytes per second,
and nobody tells your code. It has to find out:

```
  a slow line   Bytes on their way, four times a second. x: something was thrown away
           8000    #   #
           7000   ##  ##     #     ##     #      #     ##     #     ##     #
           6000   ## ###    ##     ##     #     ##     ##    ##     ##    ##
           5000   ## ###  # ### #  ### # ###  # ### # ###  # ### # ###  # ##
           4000  ### ###### ##### ###### ############ ############ #########
           ...
                -x---x--x---x--x--xx-x---x--x--xx-x---x--x--xx--x--x--x--xx-
```

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your network can do now
```

The pages say `forja …`. That command is `./forja`, in the root of the repository. In place
of `forja test …`, `python3 check.py N` here does the same. You need Python 3 and nothing else. The page
for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-4 | `frames.py` | Bytes for one cable, and the question: who has this address? |
| 5-9 | `packets.py` | Packets that travel through many cables, and a table that says where to |
| 10-14 | `messages.py` | Pings, and datagrams for a program |
| 15-22 | `host.py` | **Computers ping each other** through two routers, and you see the way |
| 23-26 | `segments.py` | Numbers for each byte, which begin again at 0 |
| 27-48 | `connection.py` | **TCP**: hello, data in order, goodbye, then losses, and how fast to go |
| 49-52 | `stack.py` | Many connections at once |
| 53-54 | `web.py` | **A page for curl** |

Given, not exercises: `world.py` (the shapes of the data, a clock, and wires that lose, double,
delay and mix up what they carry), `run.py`, and `linux.py`, which connects your stack to the
real Linux.

## Decisions

- **Real bytes.** Every frame is what a real computer would send. So Linux understands it, and
  `run.py` writes `traffic.pcap`, which Wireshark can open.
- **A simulated world for the checks.** Its clock jumps from one event to the next. A minute
  of waiting costs nothing, and the same start gives the same losses.
- **First without losses, then with them.** Up to stage 39, TCP works on a perfect line. Only
  then come the parts that repair and slow down.
- **Reno, the classic way to find the speed.** It is short, and you can see it in the picture.
  Linux uses a newer one.

## Where it stops

- IPv4 only. No packets in pieces, and nobody tells you that a computer cannot be reached.
- Addresses of cards are never forgotten. Only a message to us corrects them.
- A computer with several cards answers from the card that leads back, not always from the
  address that was asked. So its TCP works only on the nearest one.
- Packets that somebody else has cut into pieces are not recognised.
- A computer cannot send to itself.
- No options in TCP. So at most 8000 bytes are on their way, which is slow over long
  distances. Several losses in one round are repaired one after the other, and meanwhile
  nothing new goes out. In the picture above, that costs a third of the line.
- Segments have 1000 bytes, without asking if the other end agrees.
- If the other end disappears while nothing is on its way, you never notice.
- A program that reads a few bytes at a time makes the other end send tiny segments.
- An old segment that comes late can bring back an old window for a moment.
- Anybody can fill the table of connections with SYNs. Do not put this on the internet.
- `linux.py` needs Linux and `sudo`, because it makes a network card.

`python3 validate_course.py` tests the official code in `solutions/`: pages and uploads through
40 random bad networks. `sudo unshare -n python3 validate_course.py linux 0.1` lets it talk to
the real Linux in both directions, also with a slow reader and with a lost connection. For your own code there are `check.py`, `run.py` and `linux.py`.
Next: `concurrent-servers-from-scratch`, where one program serves many visitors at once.
