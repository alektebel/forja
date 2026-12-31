"""See what you have built: python3 run.py

It runs the parts that are written, on simulated machines, and shows the time as a picture.
"""

import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

from cluster import Cluster, Each
from model import LETTERS, Adam, examples, shapes, small

LAYERS, PARAMS = small()
X, Y = examples()
x, y = X[:24], Y[:24]


def line(name, text):
    print(f"  {name:<14}{text}")


def show(name, cluster, note=""):
    done = np.array(cluster.worked) / max(cluster.now, 1e-9)
    line(name, f"time {cluster.now:7.0f}   busy {' '.join(f'{100 * part:3.0f}%' for part in done)}   "
               f"sent by each {max(cluster.sent):>6}   {note}")


def talking():
    from talk import all_reduce, broadcast, reduce
    async def tree(me, x):
        return await broadcast(me, await reduce(me, x))
    line("sum of all", "8 machines. Time for a tree and for a ring:")
    for numbers in (1, 100, 1000, 10000):
        times = []
        for way in (tree, all_reduce):
            cluster = Cluster(8)
            cluster.run(way, np.ones(numbers))
            times.append(cluster.now)
        line("", f"{numbers:>6} numbers   tree {times[0]:6.0f}   ring {times[1]:6.0f}")


def alone():
    from one import gradients
    cluster = Cluster(1)
    loss, _ = cluster.run(gradients, LAYERS, PARAMS, x, y)[0]
    show("one machine", cluster, f"loss {loss:.3f}")


def copies():
    from copies import train_step
    from one import flatten
    cluster = Cluster(4)
    split = lambda a: Each([a[rank::4] for rank in range(4)])
    cluster.run(train_step, LAYERS, PARAMS, Adam(flatten(PARAMS).size), split(x), split(y), 0.01)
    show("copies", cluster, "4 machines, each with a quarter of the rows")


def shards():
    from shards import cut, train_step
    split = lambda a: Each([a[rank::4] for rank in range(4)])

    async def step(me, x, y):
        pieces = cut(PARAMS, me.rank, me.size)
        return await train_step(me, LAYERS, pieces, shapes(PARAMS), Adam(sum(map(len, pieces))), x, y, 0.01, 1.0)
    cluster = Cluster(4)
    cluster.run(step, split(x), split(y))
    show("shards", cluster, "nobody has the whole model")


def wide():
    from wide import backward_all, cut, forward_all, loss

    async def step(me):
        params = [cut(w, me.rank, me.size) for w in PARAMS]
        scores, saved = await forward_all(me, LAYERS, params, x)
        value, g = await loss(me, scores, y)
        return await backward_all(me, LAYERS, params, saved, g)
    cluster = Cluster(4)
    cluster.run(step)
    show("wide layers", cluster, "one head for each machine")


def in_line():
    from line import gradients
    from talk import slices
    for parts in (1, 8):
        cluster = Cluster(3)
        mine = lambda things: Each([things[s] for s in slices(len(LAYERS), 3)])
        cluster.run(gradients, mine(LAYERS), mine(PARAMS), x, y, parts)
        show("a line of 3", cluster, f"{parts} batch{'es' if parts > 1 else ''}")


def survival():
    from survive import keep_going, newest, train
    folder, log = tempfile.mkdtemp(), []

    def make(size):
        log.append((size, newest(folder) or 0))
        return Cluster(size, dies={4: {2: 7000}, 3: {0: 9000}}.get(size, {}))
    flat = keep_going(make, 4, train, LAYERS, PARAMS, X, Y, folder, 150)[0]
    calm = Cluster(1).run(train, LAYERS, PARAMS, X, Y, tempfile.mkdtemp(), 150)[0]
    line("survive", "; ".join(f"{size} machines go on from step {step}" for size, step in log))
    line("", f"150 steps later, the largest difference to a run without any death is {abs(flat - calm).max():.0e}")
    write(flat)


def write(flat):
    from one import unflatten
    params, ids = unflatten(flat, shapes(PARAMS)), [LETTERS.index(c) for c in "the "]
    for _ in range(50):
        h = np.array([ids[-12:]])
        for layer, w in zip(LAYERS, params):
            h, _ = layer.forward(w, h)
        ids.append(int(h[0, -1].argmax()))
    line("it writes", "".join(LETTERS[i] for i in ids))


def where(error):
    """The stage whose function raised this."""
    trace = error.__traceback__
    while trace.tb_next:
        trace = trace.tb_next
    file = Path(trace.tb_frame.f_code.co_filename).name
    lessons = json.loads((Path(__file__).parent / "lessons.json").read_text(encoding="utf-8"))
    return next(x for x in lessons if x["file"] == file and x["target"] == str(error))


def main():
    print()
    for part in (talking, alone, copies, shards, wide, in_line, survival):
        try:
            part()
        except NotImplementedError as error:
            stage = where(error)
            line("next", f"stage {stage['id']}, {stage['target']} in {stage['file']}. Read stages/, then python3 check.py {stage['id']}")
            break
        except Exception as error:
            line("stopped", f"{type(error).__name__}: {error}. python3 check.py tells you which stage is wrong")
            break
    print()


if __name__ == "__main__":
    main()
