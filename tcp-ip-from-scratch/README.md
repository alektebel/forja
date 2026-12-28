# TCP/IP from Scratch

You build the network stack of a computer, from the bytes on the cable to a web page. At the
end, the `curl` on your own computer asks your code for a page, and it answers:

```
$ sudo python3 linux.py 0.1          one frame in ten gets lost
$ curl http://10.9.0.2/
```

Before that you see it in a small world with two routers. Here a line carries 30000 bytes per
second, and nobody tells your code. It has to find out:

```
  a slow line   Bytes on their way, four times a second. x: something was thrown away
           8000    #   #
           7000   ##  ##     #     ##     #      #     ##     #     ##     #
           6000   ## ###    ##     ##     #     ##     ##    ##     ##    ##
           5000   ## ###  # ### #  ### # ###  # ### # ###  # ### # ###  # ##
           4000  ### ###### ##### ###### ############ ############ #########
                -x---x--x---x--x--xx-x---x--x--xx-x---x--x--xx--x--x--x--xx-
```

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your network can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same. You need Python 3 and nothing else. The page
for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-4 | `frames.py` | Bytes for one cable, and the question: who has this address? |
| 5-9 | `packets.py` | Packets that travel through many cables, and a table that says where to |
| 10-14 | `messages.py` | Pings, and datagrams for a program |
| 15-22 | `host.py` | **Computers ping each other** through two routers, and you see the way |
| 23-26 | `segments.py` | Numbers for each byte, which begin again at 0 |
| 27-47 | `connection.py` | **TCP**: hello, data in order, goodbye, then losses, and how fast to go |
| 48-51 | `stack.py` | Many connections at once |
| 52-53 | `web.py` | **A page for curl** |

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
- Addresses of cards are never forgotten. A new message corrects them.
- A computer cannot send to itself.
- No options in TCP. So at most 8000 bytes are on their way, which is slow over long
  distances. And several losses in one round are repaired one after the other.
- Segments have 1000 bytes, without asking if the other end agrees.
- If the other end disappears while nothing is on its way, you never notice.
- Anybody can fill the table of connections with SYNs. Do not put this on the internet.
- `linux.py` needs Linux and `sudo`, because it makes a network card.

`python3 validate_course.py` sends pages and uploads through 40 random bad networks.
`sudo unshare -n python3 validate_course.py linux 0.1` does the same against the real Linux.
Next: `concurrent-servers-from-scratch`, where one program serves many visitors at once.
