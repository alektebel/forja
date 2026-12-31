"""Provided, not an exercise: the GPUs, a pretend GPU, and a link between two processes.

    FakeGPU    a GPU made of numbers: work waits in a queue until you sync. For the examples
               and the checks, so that every stage runs anywhere, also in the browser.
    Peer       the other process, through torch.distributed: NCCL on two GPUs, gloo on the CPU.
    start      runs work(rank, peer, device) in two processes and returns what each returned.

Only bench.py needs torch. Nothing else here imports it.
"""

import os
import sys
import time

sys.dont_write_bytecode = True


class FakeGPU:
    """A GPU that does nothing, but keeps time as a real one does.

    A real GPU returns at once when you give it work: the work waits in a queue, and the
    clock moves only when the queue runs. sync() waits until the queue is empty.
    """

    def __init__(self):
        self.now, self.waiting = 0.0, 0.0

    def job(self, seconds):
        """Work that takes `seconds` on the GPU, and no time at all on the CPU."""
        def work():
            self.waiting += seconds
        return work

    def sync(self):
        self.now, self.waiting = self.now + self.waiting, 0.0

    def clock(self):
        return self.now


class Peer:
    """The other one of two processes. send and recv block, as torch.distributed does."""

    def __init__(self, rank):
        import torch.distributed as dist
        self.dist, self.other = dist, 1 - rank

    def send(self, x):
        self.dist.send(x, self.other)

    def recv(self, x):
        """Fills x with what the other one sent, and returns it. x must have the right shape."""
        self.dist.recv(x, self.other)
        return x


def backend():
    """("nccl", "cuda") with two GPUs, else ("gloo", "cpu")."""
    import torch
    return ("nccl", "cuda") if torch.cuda.device_count() >= 2 else ("gloo", "cpu")


def sync_for(device):
    import torch
    if device.type == "cuda":
        return lambda: torch.cuda.synchronize(device)
    return lambda: None


def _process(rank, work, args, port, out):
    import torch
    import torch.distributed as dist
    name, kind = backend()
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port))
    device = torch.device(f"cuda:{rank}") if kind == "cuda" else torch.device("cpu")
    if kind == "cuda":
        torch.cuda.set_device(device)
    dist.init_process_group(name, rank=rank, world_size=2)
    try:
        out.put((rank, work(rank, Peer(rank), device, *args)))
    finally:
        dist.destroy_process_group()


def start(work, *args, port=29617):
    """work(rank, peer, device, *args) in two processes. Returns [what rank 0 gave, rank 1]."""
    import torch.multiprocessing as many
    context = many.get_context("spawn")
    out = context.SimpleQueue()
    many.start_processes(_process, (work, args, port, out), nprocs=2, start_method="spawn")
    got = dict(out.get() for _ in range(2))
    return [got[0], got[1]]


clock = time.perf_counter
