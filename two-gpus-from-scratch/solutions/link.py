"""
The link between the two GPUs: how long does a message of n bytes take?

    time(n) = alpha + beta * n

alpha is the time of an empty message (latency), beta the time of one more byte
(1 / bandwidth). This is the Hockney model, and the one `interconnects-from-scratch` prices
collectives with. Here you measure it.

DESIGN DECISION — how do you time one message?
  One send on its own: rank 0 cannot know when rank 1 has it, because the two clocks differ.
  CHOSEN: ping-pong. Rank 0 sends, rank 1 sends it back, and rank 0 times the round trip on
  its own clock. Half of it is one way.
"""


def echo(peer, x, first):
    """One round trip. If first: send x, then receive into x. Else receive into x, send it back."""
    if first:
        peer.send(x)
        return peer.recv(x)
    peer.recv(x)
    peer.send(x)
    return x


def fit_link(sizes, seconds):
    """alpha and beta of the line that is closest to the points (least squares)."""
    n = len(sizes)
    mean_size, mean_time = sum(sizes) / n, sum(seconds) / n
    spread = sum((s - mean_size) ** 2 for s in sizes)
    if spread == 0:
        raise ValueError("all messages have the same size: the line has no slope")
    beta = sum((s - mean_size) * (t - mean_time) for s, t in zip(sizes, seconds)) / spread
    return mean_time - beta * mean_size, beta


def half_size(alpha, beta):
    """The message size that reaches half of the best bandwidth: as long to start as to send."""
    return alpha / beta


if __name__ == "__main__":
    alpha, beta = fit_link([1e3, 1e6, 1e8], [20e-6, 0.1e-3, 8e-3])
    print(f"alpha {alpha * 1e6:.1f} us, {1 / beta / 1e9:.1f} GB/s, half at {half_size(alpha, beta) / 1e3:.0f} kB")
