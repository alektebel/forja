"""A four-by-four game with one sprite. Provided, not an exercise.

The sprite moves one cell per action and stops at the walls. A frame is the
grid flattened row by row: 1.0 where the sprite is, 0.0 elsewhere. This is
the "game" the world-model stages generate, condition and audit.

toy_model() is a deliberately imperfect next-frame predictor: it moves the
mass the right way but leaks a little of it everywhere. Applied to its own
output its error compounds, the way a real autoregressive world model drifts.
"""

SIZE = 4
ACTIONS = ("N", "L", "R", "U", "D")
MOVES = {"N": (0, 0), "L": (0, -1), "R": (0, 1), "U": (-1, 0), "D": (1, 0)}


def step(pos, action):
    dr, dc = MOVES[action]
    r, c = pos
    return (min(max(r + dr, 0), SIZE - 1), min(max(c + dc, 0), SIZE - 1))


def render(pos):
    frame = [0.0] * (SIZE * SIZE)
    frame[pos[0] * SIZE + pos[1]] = 1.0
    return frame


def play(start, actions):
    positions = [start]
    for action in actions:
        positions.append(step(positions[-1], action))
    return positions


def frames(start, actions):
    return [render(p) for p in play(start, actions)]


def shift(frame, action):
    out = [0.0] * (SIZE * SIZE)
    for r in range(SIZE):
        for c in range(SIZE):
            nr, nc = step((r, c), action)
            out[nr * SIZE + nc] += frame[r * SIZE + c]
    return out


def toy_model(frame, action):
    moved = shift(frame, action)
    leak = sum(moved) / len(moved)
    return [0.9 * x + 0.1 * leak for x in moved]


def deaf_model(frame, action):
    """A model that learned to ignore its controls."""
    return toy_model(frame, "N")
