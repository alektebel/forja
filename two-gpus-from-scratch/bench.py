"""Provided, not an exercise: your functions, on your two GPUs.

    python3 bench.py            # everything, takes a minute or two
    python3 bench.py --quick    # small sizes, to see that it runs (also on a CPU)

With two GPUs it uses NCCL. Without them it runs on the CPU with gloo: the code is the same,
the numbers are those of your CPU and mean nothing for GPUs.
"""

import json
import pathlib
import sys
import traceback

sys.dont_write_bytecode = True
QUICK = "--quick" in sys.argv
SIZES = [2 ** k for k in range(10, 20 if QUICK else 29, 2)]       # 1 kB to 256 MB


def _next_stage(error):
    """The first stage whose function raised NotImplementedError."""
    lessons = json.loads((pathlib.Path(__file__).parent / "lessons.json").read_text("utf-8"))
    for frame in reversed(traceback.extract_tb(error.__traceback__)):
        for lesson in lessons:
            name = lesson["target"].split(".")[-1]
            if frame.name == name and frame.filename.endswith(lesson["file"]):
                return f"stage {lesson['id']}, {lesson['target']} in {lesson['file']}"
    return "the first stage that python3 check.py does not pass"


def _alone(torch, device, sync):
    """What one GPU can do: matmuls, and copies to and from the host."""
    from speed import matmul_rate
    from timing import timed
    n = 1024 if QUICK else 4096
    kind = torch.bfloat16 if device.type == "cuda" else torch.float32
    a, b = torch.randn(n, n, device=device, dtype=kind), torch.randn(n, n, device=device, dtype=kind)
    rate = matmul_rate(n, timed(lambda: a @ b, sync, time_clock()))
    size = SIZES[-1]
    host = torch.empty(size, dtype=torch.uint8, pin_memory=device.type == "cuda")
    there = torch.empty(size, dtype=torch.uint8, device=device)
    up = size / timed(lambda: there.copy_(host, non_blocking=True), sync, time_clock())
    down = size / timed(lambda: host.copy_(there, non_blocking=True), sync, time_clock())
    memory = torch.cuda.get_device_properties(device).total_memory if device.type == "cuda" else 0
    name = torch.cuda.get_device_name(device) if device.type == "cuda" else "cpu"
    return dict(name=name, rate=rate, up=up, down=down, memory=memory)


def time_clock():
    from devices import clock
    return clock


def _together(rank, peer, device):
    import torch
    import torch.distributed as dist
    from devices import sync_for
    from link import echo
    from timing import timed
    sync = sync_for(device)
    for turn in range(2):               # one at a time: both copy through the same host
        if rank == turn:
            me = _alone(torch, device, sync)
        dist.barrier()
    trips = []
    for size in SIZES:
        x = torch.zeros(size // 4, device=device)
        trips.append(timed(lambda: echo(peer, x, rank == 0), sync, time_clock()) / 2)
    reduces = []
    for size in SIZES:
        x = torch.zeros(size // 4, device=device)
        reduces.append(timed(lambda: dist.all_reduce(x), sync, time_clock()))
    return dict(me, trips=trips, reduces=reduces)


def report(ranks):
    from collective import bus_bandwidth, ring_time, through_host
    from link import fit_link, half_size
    from speed import shares
    gb = 1e9
    for i, r in enumerate(ranks):
        print(f"  GPU {i}  {r['name']:<28} {r['memory'] / 2 ** 30:5.1f} GiB  matmul {r['rate'] / 1e12:6.1f} "
              f"TFLOP/s   host->GPU {r['up'] / gb:5.1f} GB/s   GPU->host {r['down'] / gb:5.1f} GB/s")
    trips = ranks[0]["trips"]
    alpha, beta = fit_link(SIZES, trips)
    print(f"\n  one way, GPU 0 -> GPU 1: alpha {alpha * 1e6:.1f} us, {1 / beta / gb:.2f} GB/s, "
          f"half of it at {half_size(alpha, beta) / 1e3:.0f} kB")
    print(f"  the smallest message alone: {trips[0] * 1e6:.1f} us. The fit is ruled by the large "
          f"ones, so its alpha is rough")
    staged = through_host(SIZES[-1], ranks[0]["down"], ranks[1]["up"], 64) / SIZES[-1]
    print(f"  through the host it could be {1 / staged / gb:.2f} GB/s (64 chunks): "
          f"{'close, so it goes through the host' if abs(beta / staged - 1) < 0.5 else 'far from it'}")
    print("\n  all-reduce      measured   the model   busbw")
    for size, seconds in zip(SIZES, ranks[0]["reduces"]):
        print(f"  {size / 2 ** 20:9.3f} MB {seconds * 1e3:9.3f} ms {ring_time(size, 2, alpha, beta) * 1e3:8.3f} ms "
              f"{bus_bandwidth(size, seconds, 2) / gb:6.2f} GB/s")
    rates, memories = [r["rate"] for r in ranks], [r["memory"] or 1 for r in ranks]
    print(f"\n  24 layers by speed: {shares(rates, 24)}   by memory: {shares(memories, 24)}")


def _ready():
    """Call every function once, in the order of the stages, before any process starts."""
    from collective import bus_bandwidth, ring_time, through_host
    from devices import FakeGPU
    from link import echo, fit_link, half_size
    from speed import matmul_rate, shares
    from timing import elapsed, timed

    class Mirror:
        def send(self, x):
            self.x = list(x)

        def recv(self, x):
            x[:] = self.x
            return x
    gpu = FakeGPU()
    elapsed(gpu.job(1.0), gpu.sync, gpu.clock)
    timed(gpu.job(1.0), gpu.sync, gpu.clock)
    echo(Mirror(), [1.0], True)
    half_size(*fit_link([1, 2], [1.0, 2.0]))
    ring_time(8, 2, 1.0, 1.0), bus_bandwidth(8, 1.0, 2), through_host(8, 1.0, 1.0, 2)
    matmul_rate(8, 1.0), shares([1, 1], 2)


if __name__ == "__main__":
    from devices import backend, start
    try:
        _ready()
        name, kind = backend()
        print(f"\n  {name} on {kind}" + ("" if kind == "cuda" else ": no two GPUs here, these are CPU numbers"))
        if kind == "cuda":
            import torch
            print(f"  peer to peer: {torch.cuda.can_device_access_peer(0, 1)}")
        report(start(_together))
    except NotImplementedError as error:
        print(f"\n  Not yet: {_next_stage(error)}. Run python3 check.py.")
        sys.exit(1)
