"""
From one message to an all-reduce, and the two numbers nccl-tests prints.

DESIGN DECISION — which bandwidth do you report?
  algbw = bytes / time. It depends on how many GPUs there are, so it cannot be compared with
  the speed of the link.
  CHOSEN: also busbw = algbw * 2 (p - 1) / p, as nccl-tests does: what each link carried.
  It can be put next to the link's own speed, whatever p is.

Without P2P (GeForce cards), a message goes GPU -> host memory -> GPU. Cut it in chunks, and
the second copy of one chunk runs while the first copy of the next one runs.
"""


def ring_time(nbytes, ranks, alpha, beta):
    """The model of a ring all-reduce: 2 (p - 1) steps, each with a message of nbytes / p."""
    # TODO: stage 6: The model of an all-reduce
    raise NotImplementedError("ring_time")


def bus_bandwidth(nbytes, seconds, ranks):
    """nccl-tests' busbw of an all-reduce: bytes / seconds, times 2 (p - 1) / p."""
    # TODO: stage 7: The number nccl-tests prints
    raise NotImplementedError("bus_bandwidth")


def through_host(nbytes, down, up, chunks):
    """Seconds to copy nbytes GPU -> host (down bytes/s) -> GPU (up bytes/s), in chunks that overlap."""
    # TODO: stage 8: No bridge between the cards
    raise NotImplementedError("through_host")


if __name__ == "__main__":
    print(f"ring of 2, 1 GB at 20 GB/s: {ring_time(1e9, 2, 20e-6, 1 / 20e9) * 1e3:.1f} ms")
    for chunks in (1, 4, 64):
        print(f"through the host, {chunks:>2} chunks: {through_host(1e9, 25e9, 25e9, chunks) * 1e3:.1f} ms")
