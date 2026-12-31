"""Functions written another way: (kind, description, file, target, stage, change).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
A change is a new body, or a pair (text in the function, new text).
"""

V = []


def _for(file, target, stage):
    def add(kind, about, *change):
        V.append((kind, about, file, target, stage, change if len(change) == 2 else change[0]))
    return add


a = _for("timing.py", "elapsed", 1)
a("W", "no sync after", "sync()\nstart = clock()\nwork()\nreturn clock() - start")
a("W", "no sync before", "start = clock()\nwork()\nsync()\nreturn clock() - start")
a("W", "works twice", "sync()\nstart = clock()\nwork()\nwork()\nsync()\nreturn (clock() - start) / 2")
a("C", "with a name for the end", "sync()\nstart = clock()\nwork()\nsync()\nend = clock()\nreturn end - start")
a = _for("timing.py", "timed", 2)
a("W", "the mean", "for _ in range(warmup):\n    work()\ntimes = [elapsed(work, sync, clock) for _ in range(repeats)]\nreturn sum(times) / len(times)")
a("W", "no warm-up", "return median(elapsed(work, sync, clock) for _ in range(repeats))")
a("W", "the warm-up counts", "return median(elapsed(work, sync, clock) for _ in range(repeats + warmup))")
a("W", "the middle of the sorted, by index", "for _ in range(warmup):\n    work()\ntimes = sorted(elapsed(work, sync, clock) for _ in range(repeats))\nreturn times[len(times) // 2]")
a("W", "the fastest", ("return median(", "return min("))
a("C", "warm-up with elapsed", "for _ in range(warmup):\n    elapsed(work, sync, clock)\nreturn median([elapsed(work, sync, clock) for _ in range(repeats)])")
a = _for("link.py", "echo", 3)
a("W", "both send first", "peer.send(x)\nreturn peer.recv(x)")
a("W", "both receive first", "peer.recv(x)\npeer.send(x)\nreturn x")
a("W", "returns what it sent", "if first:\n    peer.send(x)\n    peer.recv(list(x))\n    return x\npeer.recv(x)\npeer.send(x)\nreturn x")
a("W", "the second sends what it had", "if first:\n    peer.send(x)\n    return peer.recv(x)\nold = list(x)\npeer.recv(x)\npeer.send(old)\nreturn x")
a = _for("link.py", "fit_link", 4)
a("W", "through the first and the last", "beta = (seconds[-1] - seconds[0]) / (sizes[-1] - sizes[0])\nreturn seconds[0] - beta * sizes[0], beta")
a("W", "alpha is the smallest time", ("return mean_time - beta * mean_size, beta", "return min(seconds), beta"))
a("W", "swapped", ("return mean_time - beta * mean_size, beta", "return beta, mean_time - beta * mean_size"))
a("W", "no guard", ("    if spread == 0:\n        raise ValueError(\"all messages have the same size: the line has no slope\")\n", ""))
a = _for("link.py", "half_size", 5)
a("W", "upside down", "return beta / alpha")
a("W", "the time, not the size", "return 2 * alpha")
a = _for("collective.py", "ring_time", 6)
a("W", "p - 1 steps", "return (ranks - 1) * (alpha + beta * nbytes / ranks)")
a("W", "the whole message each step", "return 2 * (ranks - 1) * (alpha + beta * nbytes)")
a("W", "one latency", "return alpha + 2 * (ranks - 1) * beta * nbytes / ranks")
a = _for("collective.py", "bus_bandwidth", 7)
a("W", "algbw", "return nbytes / seconds")
a("W", "p - 1 over p", "return nbytes / seconds * (ranks - 1) / ranks")
a = _for("collective.py", "through_host", 8)
a("W", "no overlap", "return nbytes / down + nbytes / up")
a("W", "the faster one", ("max(first, second)", "min(first, second)"))
a("W", "always the way down", ("max(first, second)", "first"))
a("W", "perfect overlap", "return max(nbytes / down, nbytes / up)")
a = _for("speed.py", "matmul_rate", 9)
a("W", "only the multiplies", "return n ** 3 / seconds")
a("W", "n squared", "return 2 * n ** 2 / seconds")
a = _for("speed.py", "shares", 10)
a("W", "rounded", "return [round(total * w / sum(weights)) for w in weights]")
a("W", "rounded down", "return [int(total * w / sum(weights)) for w in weights]")
a("W", "the rest to the first", "given = [int(total * w / sum(weights)) for w in weights]\ngiven[0] += total - sum(given)\nreturn given")
a("W", "the rest to the largest weight", "given = [int(total * w / sum(weights)) for w in weights]\ngiven[weights.index(max(weights))] += total - sum(given)\nreturn given")
a("W", "the later one of equals", ("key=lambda i: -(exact[i] - given[i])", "key=lambda i: (-(exact[i] - given[i]), -i)"))
a("C", "with divmod by hand", "exact = [total * w / sum(weights) for w in weights]\ngiven = [int(e // 1) for e in exact]\nleft = total - sum(given)\nfor i in sorted(range(len(exact)), key=lambda i: given[i] - exact[i])[:left]:\n    given[i] += 1\nreturn given")
