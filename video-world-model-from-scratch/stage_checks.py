"""One focused acceptance check per Video World Model From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage. Floats are compared with a stated tolerance.
"""

import math
import random
from fractions import Fraction

TOL = 1e-9


def close(a, b, tol=TOL):
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


# --- vae.py -------------------------------------------------------------------

def s01():
    from vae import reparameterize
    assert close(reparameterize([0.0, 1.0], [0.0, 0.0], [0.5, -1.0]), [0.5, 0.0]), (
        "With logvar 0 the std is 1: z = mu + eps.")
    got = reparameterize([1.0], [math.log(4.0)], [1.0])
    assert close(got, [3.0]), (
        "logvar = log 4 means variance 4 and std 2, so z = 1 + 2*1 = 3, got %r. "
        "Use exp(logvar / 2), not exp(logvar) or logvar itself." % (got,))
    assert close(reparameterize([2.0], [0.0], [0.0]), [2.0]), "eps = 0 returns the mean."


def s02():
    from vae import kl_standard_normal
    assert close(kl_standard_normal([0.0, 0.0], [0.0, 0.0]), 0.0), (
        "A posterior that already is N(0, 1) costs nothing.")
    assert close(kl_standard_normal([2.0], [0.0]), 2.0), "KL = 0.5 * mu^2 when the variance is 1."
    got = kl_standard_normal([0.0], [math.log(2.0)])
    assert close(got, 0.5 * (2.0 - 1.0 - math.log(2.0))), (
        "Variance 2: 0.5 * (exp(logvar) - 1 - logvar), got %r." % got)
    assert close(kl_standard_normal([1.0, 1.0], [0.0, 0.0]), 1.0), "Sum over dimensions."


def s03():
    from vae import elbo_loss
    assert close(elbo_loss([1.0, 2.0], [1.0, 2.0], [0.0], [0.0]), 0.0)
    assert close(elbo_loss([1.0, 2.0], [0.0, 0.0], [0.0], [0.0]), 5.0), (
        "Reconstruction is the summed (not averaged) squared error: 1 + 4 = 5.")
    assert close(elbo_loss([0.0], [0.0], [2.0], [0.0], beta=0.5), 1.0), (
        "beta scales the KL term only: 0.5 * 2.")
    assert close(elbo_loss([1.0], [0.0], [2.0], [0.0]), 3.0), "Default beta is 1."


def s04():
    from vae import scale_factor
    got = scale_factor([[1.0, -1.0], [1.0, -1.0]])
    assert close(got, 1.0), "Values ±1 already have std 1, got %r." % got
    got = scale_factor([[5.0, 7.0], [5.0, 7.0]])
    assert close(got, 1.0), (
        "Measure the std around the mean (6), not around zero: 5 and 7 have std 1, got %r." % got)
    assert close(scale_factor([[0.0, 4.0]]), 0.5), "Population std 2 gives a factor of 1/2."
    assert raises(ValueError, scale_factor, [[3.0, 3.0]]), "Constant latents have no scale."


# --- flow.py ------------------------------------------------------------------

def s05():
    from flow import interpolate
    noise, data = [1.0, -2.0], [3.0, 2.0]
    assert close(interpolate(noise, data, 0.0), noise), "t = 0 is pure noise in this course."
    assert close(interpolate(noise, data, 1.0), data), "t = 1 is data."
    assert close(interpolate(noise, data, 0.25), [1.5, -1.0]), "(1 - t) * noise + t * data."


def s06():
    from flow import interpolate, velocity_target
    noise, data = [1.0, -2.0], [3.0, 2.0]
    v = velocity_target(noise, data)
    assert close(v, [2.0, 4.0]), "The velocity points from noise to data: data - noise."
    for t in (0.1, 0.6):
        dt = 1e-3
        a, b = interpolate(noise, data, t), interpolate(noise, data, t + dt)
        assert close([(y - x) / dt for x, y in zip(a, b)], v, 1e-6), (
            "The target is the derivative of interpolate() in t, the same at every t.")


def s07():
    from flow import fm_loss
    assert close(fm_loss([2.0, 4.0], [1.0, -2.0], [3.0, 2.0]), 0.0)
    assert close(fm_loss([0.0, 0.0], [1.0, -2.0], [3.0, 2.0]), 10.0), (
        "Mean, not sum, of squared errors against data - noise: (4 + 16) / 2 = 10.")
    assert close(fm_loss([3.0, 2.0], [1.0, -2.0], [3.0, 2.0]), 2.5), (
        "The network predicts the velocity, not the data: compare with data - noise.")


def s08():
    from flow import timesteps
    assert close(timesteps(4), [0.0, 0.25, 0.5, 0.75, 1.0]), "shift = 1 is evenly spaced."
    ts = timesteps(4, shift=3.0)
    assert close(ts[0], 0.0) and close(ts[-1], 1.0), "Every schedule runs from 0 to 1."
    assert close(ts[1], 1.0 - 2.25 / 2.5), (
        "sigma = 0.75 shifts to 3*0.75 / (1 + 2*0.75) = 0.9, so t = 0.1, got %r." % ts[1])
    assert ts[1] < 0.25, "A shift above 1 takes smaller steps near the noise end."
    assert all(a < b for a, b in zip(ts, ts[1:])), "Times must increase."
    assert close(timesteps(1), [0.0, 1.0]), "One step is a valid schedule: one jump from noise to data."
    assert raises(ValueError, timesteps, 0), "Zero steps is not a schedule."


def s09():
    from flow import euler_sample
    got = euler_sample(lambda x, t: [1.0, 2.0], [0.0, 0.0], [0.0, 0.5, 1.0])
    assert close(got, [1.0, 2.0]), "Constant velocity for one time unit moves by the velocity."
    got = euler_sample(lambda x, t: [t], [0.0], [0.0, 0.5, 1.0])
    assert close(got, [0.25]), (
        "Euler uses the velocity at the start of each step (t = 0, then 0.5): got %r." % got)
    data = [3.0, -1.0]
    exact = lambda x, t: [(d - xi) / (1.0 - t) for d, xi in zip(data, x)]
    assert close(euler_sample(exact, [0.5, 0.5], [0.0, 0.3, 0.8, 1.0]), data), (
        "The ideal velocity for one data point lands on it from any schedule.")
    noise = [1.0]
    euler_sample(lambda x, t: [1.0], noise, [0.0, 1.0])
    assert noise == [1.0], "Do not modify the noise you were given."


def s10():
    from flow import one_step_error
    straight = lambda x, t: [2.0, -1.0]
    assert close(one_step_error(straight, [0.3, 0.3], 16), 0.0), "A straight flow needs one step."
    curved = lambda x, t: [-x[1], x[0]]
    err = one_step_error(curved, [1.0, 0.0], 64)
    assert err > 0.3, (
        "A rotating flow curves: one step and 64 steps disagree, got %r." % err)
    assert err < math.sqrt(2.0), "Compare the end points, not the paths."


# --- patch.py -----------------------------------------------------------------

def _frame(h, w, c):
    return [[[float(100 * r + 10 * col + ch) for ch in range(c)] for col in range(w)]
            for r in range(h)]


def s11():
    from patch import patchify
    f = _frame(4, 4, 1)
    toks = patchify(f, 2)
    assert len(toks) == 4, "A 4x4 frame in 2x2 patches is 4 tokens."
    assert toks[0] == [0.0, 10.0, 100.0, 110.0], (
        "A token lists its patch row by row: %r." % (toks[0],))
    assert toks[1] == [20.0, 30.0, 120.0, 130.0], "Patches go left to right first."
    assert toks[2][0] == 200.0, "Then the next row of patches."
    toks = patchify(_frame(2, 2, 2), 2)
    assert toks == [[0.0, 1.0, 10.0, 11.0, 100.0, 101.0, 110.0, 111.0]], (
        "Keep each pixel's channels together: %r." % (toks,))
    assert raises(ValueError, patchify, _frame(4, 6, 1), 4), "4 does not divide 6."


def s12():
    from patch import patchify, unpatchify
    f = _frame(4, 6, 3)
    assert unpatchify(patchify(f, 2), 4, 6, 2) == f, "unpatchify must invert patchify."
    assert unpatchify(patchify(f, 1), 4, 6, 1) == f
    assert raises(ValueError, unpatchify, patchify(f, 2)[:-1], 4, 6, 2), "A missing token is an error."


def s13():
    from patch import video_tokens
    frames = [_frame(4, 4, 1), [[[v[0] + 1000.0] for v in row] for row in _frame(4, 4, 1)]]
    toks, pos = video_tokens(frames, 2)
    assert len(toks) == len(pos) == 8, "Two frames of four tokens each."
    assert pos[:5] == [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0)], (
        "Position is (frame, patch row, patch col), in patch units: %r." % (pos[:5],))
    assert toks[4][0] == 1000.0, "Frame 1's tokens follow frame 0's."


# --- rope.py ------------------------------------------------------------------

def s14():
    from rope import rope_angles
    assert close(rope_angles(3.0, 4), [3.0, 3.0 / 100.0]), (
        "pos * base ** (-2i / dim): for dim 4 the frequencies are 1 and 1/100.")
    assert close(rope_angles(0.0, 6), [0.0, 0.0, 0.0]), "Position 0 does not rotate."
    assert len(rope_angles(1.0, 8)) == 4, "One angle per pair of dimensions."
    assert raises(ValueError, rope_angles, 1.0, 5), "An odd dimension cannot be paired."


def s15():
    from rope import rotate
    assert close(rotate([1.0, 0.0], [math.pi / 2]), [0.0, 1.0]), "Rotate (x, y) counter-clockwise."
    got = rotate([1.0, 2.0, 3.0, 4.0], [0.0, math.pi])
    assert close(got, [1.0, 2.0, -3.0, -4.0]), "Each pair has its own angle: %r." % (got,)
    v = [0.6, -0.8, 2.0, 1.0]
    assert close(sum(x * x for x in rotate(v, [0.7, 1.9])), sum(x * x for x in v)), (
        "A rotation keeps the length.")
    assert raises(ValueError, rotate, [1.0, 2.0, 3.0], [0.1]), "Mismatched lengths are an error."


def s16():
    from rope import rope_3d, rotate, rope_angles
    v = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0]
    split = (2, 2, 4)
    got = rope_3d(v, (2, 0, 1), split)
    want = rotate(v[:2], rope_angles(2, 2)) + v[2:4] + rotate(v[4:], rope_angles(1, 4))
    assert close(got, want), (
        "Slice 0 turns by t, slice 1 by row, slice 2 by col, each with its own "
        "slice length as dim: %r." % (got,))
    assert close(rope_3d(v, (0, 0, 0), split), v), "The origin does not rotate."
    assert raises(ValueError, rope_3d, v, (0, 0, 0), (2, 2, 2)), "The split must cover the vector."


def s17():
    from rope import score
    rng = random.Random(7)
    q = [rng.uniform(-1, 1) for _ in range(8)]
    k = [rng.uniform(-1, 1) for _ in range(8)]
    split = (2, 2, 4)
    a = score(q, k, (3, 1, 2), (1, 0, 0), split)
    b = score(q, k, (5, 3, 7), (3, 2, 5), split)
    assert close(a, b, 1e-9), (
        "Shift both positions by the same (2, 2, 5) and the score must not change: "
        "%r vs %r. RoPE scores depend on relative position only." % (a, b))
    c = score(q, k, (3, 1, 2), (2, 0, 0), split)
    assert not close(a, c, 1e-6), "A different offset gives a different score."


# --- dit.py -------------------------------------------------------------------

def s18():
    from dit import timestep_embedding
    e = timestep_embedding(0.0, 4)
    assert close(e, [1.0, 1.0, 0.0, 0.0]), "Cosines first, then sines: t = 0 gives %r." % (e,)
    e = timestep_embedding(2.0, 4)
    assert close(e, [math.cos(2.0), math.cos(0.02), math.sin(2.0), math.sin(0.02)]), (
        "f_i = exp(-ln(10000) * i / half): frequencies 1 and 1/100 for dim 4, got %r." % (e,))
    assert len(timestep_embedding(0.3, 16)) == 16


def s19():
    from dit import layer_norm
    y = layer_norm([1.0, 2.0, 3.0, 4.0])
    assert close(sum(y), 0.0, 1e-9), "Subtract the mean."
    assert close(sum(v * v for v in y) / 4, 1.0, 1e-5), "Divide by the population std."
    assert close(layer_norm([5.0, 5.0]), [0.0, 0.0]), "eps keeps a constant vector finite."
    assert close(layer_norm([0.0, 2.0]), layer_norm([10.0, 12.0])), "Shift does not matter."


def s20():
    from dit import layer_norm, modulate
    x = [1.0, 2.0, 3.0, 4.0]
    assert close(modulate(x, [0.0] * 4, [0.0] * 4), layer_norm(x)), (
        "Zero shift and zero scale must return layer_norm(x): use (1 + scale), not scale.")
    got = modulate(x, [1.0] * 4, [1.0] * 4)
    assert close(got, [2 * v + 1 for v in layer_norm(x)]), (
        "Scale the normalized x by 1 + scale, then add shift.")


def s21():
    from dit import adaln_params
    weight = [[float(r), 0.0] for r in range(12)]
    parts = adaln_params([1.0, 5.0], weight)
    assert len(parts) == 6, "Six vectors: shift, scale, gate for attention and for the MLP."
    assert parts[0] == [0.0, 1.0] and parts[2] == [4.0, 5.0] and parts[5] == [10.0, 11.0], (
        "Split weight @ cond into six equal consecutive slices: %r." % (parts,))
    assert raises(ValueError, adaln_params, [1.0], [[1.0]] * 7), "7 does not split into six."


def s22():
    from dit import attention
    q = [[1.0, 0.0]]
    k = [[1.0, 0.0], [-1.0, 0.0]]
    v = [[10.0, 0.0], [0.0, 10.0]]
    got = attention(q, k, v)
    w = math.exp(1 / math.sqrt(2)) / (math.exp(1 / math.sqrt(2)) + math.exp(-1 / math.sqrt(2)))
    assert close(got, [[10 * w, 10 * (1 - w)]]), (
        "Softmax of q.k / sqrt(d) over the keys, then the weighted sum of values: %r." % (got,))
    got = attention(q, k, v, [[False, True]])
    assert close(got, [[0.0, 10.0]]), "A masked key gets zero weight."
    big = attention([[1000.0]], [[1000.0], [999.0]], [[1.0], [0.0]])
    assert all(math.isfinite(x) for x in big[0]), "Subtract the max logit before exp."
    assert raises(ValueError, attention, q, k, v, [[False, False]]), (
        "A query with nothing to attend to is an error, not a silent NaN.")


def s23():
    from dit import dit_block
    tokens = [[1.0, 2.0], [3.0, -1.0], [0.5, 0.5]]
    zero = [[0.0, 0.0] for _ in range(12)]
    mlp = [[1.0, 0.0], [0.0, 1.0]]
    assert close(dit_block(tokens, [1.0, 1.0], zero, mlp), tokens), (
        "adaLN-Zero: with zero gates the block is the identity.")
    ada = [[0.0, 0.0] for _ in range(12)]
    ada[10] = [1.0, 0.0]
    ada[11] = [1.0, 0.0]
    got = dit_block(tokens, [1.0, 0.0], ada, mlp)
    from dit import layer_norm
    want = [[a + b for a, b in zip(t, layer_norm(t))] for t in tokens]
    assert close(got, want, 1e-6), (
        "Gate 2 = 1 and an identity MLP add layer_norm(x) to x; gate 1 = 0 skips "
        "attention: %r." % (got,))
    ada = [[0.0, 0.0] for _ in range(12)]
    ada[4] = [1.0, 0.0]
    ada[5] = [1.0, 0.0]
    alone = dit_block(tokens, [1.0, 0.0], ada, mlp, [[i == j for j in range(3)] for i in range(3)])
    want = [[a + b for a, b in zip(t, layer_norm(t))] for t in tokens]
    assert close(alone, want, 1e-6), (
        "Pass the mask to attention: a token that sees only itself gets its own "
        "normalized value back.")


# --- masks.py -----------------------------------------------------------------

POS = [(0, 0, 0), (0, 0, 1), (1, 0, 0), (1, 0, 1)]


def s24():
    from masks import spatial_mask
    m = spatial_mask(POS)
    assert m[0] == [True, True, False, False], "Same frame only: %r." % (m[0],)
    assert m[3] == [False, False, True, True]


def s25():
    from masks import temporal_mask
    m = temporal_mask(POS)
    assert m[0] == [True, False, True, False], "Same (row, col) across frames: %r." % (m[0],)
    assert m[1] == [False, True, False, True]


def s26():
    from masks import block_causal_mask
    m = block_causal_mask(POS)
    assert m[0] == [True, True, False, False], (
        "Frame 0 sees all of frame 0 (bidirectional inside the frame), nothing later: %r." % (m[0],))
    assert m[2] == [True, True, True, True], "Frame 1 sees frame 0 and all of frame 1."
    shuffled = [POS[2], POS[0], POS[3], POS[1]]
    assert block_causal_mask(shuffled)[1] == [False, True, False, True], (
        "Use the positions, not the list order.")


def s27():
    from masks import block_causal_mask, leaks
    assert leaks(block_causal_mask(POS), POS) == [], "Block-causal never leaks."
    full = [[True] * 4 for _ in range(4)]
    assert leaks(full, POS) == [(0, 2), (0, 3), (1, 2), (1, 3)], (
        "Report every (query, key) where the key is from a later frame.")
    assert leaks(full, [(0, 0, 0), (0, 0, 1)]) == [], "Same frame is not a leak."


# --- forcing.py ---------------------------------------------------------------

def s28():
    from forcing import independent_levels
    got = independent_levels(4, random.Random(3))
    rng = random.Random(3)
    assert got == [rng.random() for _ in range(4)], (
        "One rng.random() per frame, in order, so a seed reproduces a run.")
    assert len(set(got)) == 4, "Each frame gets its own level."


def s29():
    from forcing import noisy_sequence
    frames = [[1.0], [2.0], [3.0]]
    noises = [[0.0], [0.0], [9.0]]
    got = noisy_sequence(frames, noises, [1.0, 0.5, 0.0])
    assert close(got, [[1.0], [1.0], [9.0]]), (
        "Frame i uses its own level: clean, half-noised, pure noise: %r." % (got,))
    assert raises(ValueError, noisy_sequence, frames, noises, [1.0]), "Lengths must match."


def s30():
    from forcing import scheduled_inputs
    real, pred = [["r0"], ["r1"], ["r2"], ["r3"]], [["p0"], ["p1"], ["p2"], ["p3"]]
    assert scheduled_inputs(real, pred, 0.0, random.Random(1)) == real, "p = 0 is teacher forcing."
    assert scheduled_inputs(real, pred, 1.0, random.Random(1)) == pred, "p = 1 is free running."
    rng = random.Random(5)
    draws = [rng.random() for _ in range(4)]
    want = [pred[i] if draws[i] < 0.5 else real[i] for i in range(4)]
    assert scheduled_inputs(real, pred, 0.5, random.Random(5)) == want, (
        "Draw once per frame and use the prediction when the draw is below p.")


def s31():
    import world
    from forcing import rollout
    start = (1, 1)
    actions = ["R", "R", "D", "L"]
    real = world.frames(start, actions)
    got = rollout(lambda f, a: world.render(world.step(_argmax(f), a)), real[0], actions)
    assert got == real, "A perfect model reproduces the game."
    first = list(real[0])
    rollout(world.toy_model, first, ["N"])
    assert first == real[0], "Do not modify the first frame."
    calls = []
    def model(f, a):
        calls.append(f)
        return [x + 1 for x in f]
    out = rollout(model, [0.0], ["N", "N", "N"])
    assert out == [[0.0], [1.0], [2.0], [3.0]] and calls[2] == [2.0], (
        "Feed the model its own last output, not the first frame.")


def _argmax(frame):
    i = max(range(len(frame)), key=lambda j: frame[j])
    return (i // 4, i % 4)


def s32():
    import world
    from forcing import drift, rollout
    start, actions = (1, 1), ["R", "D", "L", "U", "R", "D"]
    real = world.frames(start, actions)
    gen = rollout(world.toy_model, real[0], actions)
    d = drift(gen, real)
    assert d[0] == 0.0, "Step 0 is the real first frame."
    assert all(a < b for a, b in zip(d, d[1:])), (
        "An imperfect model fed its own output drifts more every step: %r." % (d,))
    assert close(drift([[0.0, 2.0]], [[0.0, 0.0]]), [2.0]), "Mean, not sum."


# --- conditioning.py ----------------------------------------------------------

TABLE = {"N": [0.0, 0.0], "L": [1.0, 0.0], "R": [-1.0, 0.0]}


def s33():
    from conditioning import condition
    assert condition([0.5, 0.5], "L", TABLE) == [1.5, 0.5], "Add the action embedding."
    assert len(condition([0.5, 0.5], "R", TABLE)) == 2, "Adding keeps the width; concatenating does not."
    assert raises(KeyError, condition, [0.0, 0.0], "JUMP", TABLE), "An unknown action is an error."


def s34():
    from conditioning import apply_anchors
    seq = [[0.0], [0.0], [0.0]]
    lv = [0.1, 0.2, 0.3]
    new_seq, new_lv = apply_anchors(seq, lv, {2: [7.0]})
    assert new_seq == [[0.0], [0.0], [7.0]] and new_lv == [0.1, 0.2, 1.0], (
        "An anchor is a real frame at level 1.0 (clean): %r %r." % (new_seq, new_lv))
    first, _ = apply_anchors(seq, lv, {0: [5.0]})
    assert first[0] == [5.0], "The first frame can be an anchor (the usual case: a real start frame)."
    assert seq == [[0.0], [0.0], [0.0]] and lv == [0.1, 0.2, 0.3], "Do not change the inputs."
    assert raises(IndexError, apply_anchors, seq, lv, {3: [1.0]}), "An anchor past the end."
    assert raises(IndexError, apply_anchors, seq, lv, {-1: [1.0]}), "Negative is not the last frame."


def s35():
    import world
    from conditioning import action_sensitivity
    frame = world.render((1, 1))
    s = action_sensitivity(world.toy_model, frame, world.ACTIONS)
    assert set(s) == {"L", "R", "U", "D"}, "Compare every action except the no-op."
    assert all(v > 0 for v in s.values()), "Each move changes the next frame."
    deaf = action_sensitivity(world.deaf_model, frame, world.ACTIONS)
    assert all(v == 0 for v in deaf.values()), "A model that ignores its controls scores zero."
    corner = action_sensitivity(world.toy_model, world.render((0, 0)), world.ACTIONS)
    assert corner["L"] == 0 and corner["R"] > 0, "Into a wall is the same as standing still."


# --- vq.py --------------------------------------------------------------------

BOOK = [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]


def s36():
    from vq import nearest
    assert nearest([0.9, 0.2], BOOK) == 1
    assert nearest([0.1, 0.8], BOOK) == 2
    assert nearest([0.5, 0.0], BOOK) == 0, "A tie goes to the lowest index."
    assert nearest([0.0, 0.0], [[5.0, 5.0], [0.0, 0.0]]) == 1


def s37():
    from vq import quantize
    ids, q = quantize([[0.9, 0.2], [0.1, 0.1]], BOOK)
    assert ids == [1, 0] and q == [[1.0, 0.0], [0.0, 0.0]]
    q[0][0] = 99.0
    assert BOOK[1] == [1.0, 0.0], "Return copies: editing an output must not edit the codebook."


def s38():
    from vq import vq_gradients
    enc, code = vq_gradients([1.0, 0.0], [1.0, 0.0], [0.3, -0.2])
    assert close(enc, [0.3, -0.2]), "When z is its code, the decoder gradient passes straight through."
    assert close(code, [0.0, 0.0])
    enc, code = vq_gradients([1.0, 0.0], [0.0, 0.0], [0.0, 0.0], beta=0.25)
    assert close(enc, [0.5, 0.0]), (
        "Commitment pulls z toward its code: 2 * beta * (z - q) = 0.5, got %r." % (enc,))
    assert close(code, [-2.0, 0.0]), "The code moves toward z: 2 * (q - z)."


def s39():
    from vq import bigram_counts
    got = bigram_counts([[1, 2, 1, 2], [2, 3]])
    assert got == {1: {2: 2}, 2: {1: 1, 3: 1}}, "Count adjacent pairs inside each sequence: %r." % (got,)
    assert bigram_counts([[1], [2]]) == {}, "Pairs never cross sequences."


def s40():
    from vq import predict_next
    counts = {1: {2: 3, 3: 1}, 2: {5: 2, 4: 2}}
    assert predict_next(counts, 1) == 2
    assert predict_next(counts, 2) == 4, "A tie goes to the smallest token."
    assert predict_next(counts, 9) is None, "A token never seen predicts nothing."


# --- latent_action.py ---------------------------------------------------------

def s41():
    import world
    from latent_action import centroid
    assert close(centroid(world.render((2, 3))), [2.0, 3.0])
    half = [0.0] * 16
    half[0] = half[3] = 0.5
    assert close(centroid(half), [0.0, 1.5]), "Weight each cell by its mass."
    assert raises(ValueError, centroid, [0.0] * 16)


def s42():
    import world
    from latent_action import motion
    assert close(motion(world.render((1, 1)), world.render((1, 2))), [0.0, 1.0])
    assert close(motion(world.render((2, 1)), world.render((1, 1))), [-1.0, 0.0]), "next minus previous."


def s43():
    import world
    from latent_action import infer_actions
    book = [[0.0, 1.0], [1.0, 0.0], [0.0, 0.0], [-1.0, 0.0], [0.0, -1.0]]
    frames = world.frames((1, 1), ["R", "D", "N", "U", "L"])
    assert infer_actions(frames, book) == [0, 1, 2, 3, 4], "One code per transition."
    assert infer_actions(frames[:1], book) == [], "One frame has no transitions."


def s44():
    import world
    from latent_action import infer_actions, purity
    assert purity([0, 0, 1], ["R", "R", "L"]) == 1, "Every code maps to one action."
    assert purity([0, 0, 0, 1], ["R", "R", "L", "U"]) == Fraction(3, 4), (
        "Count, per code, the transitions of its most common action.")
    assert purity([], []) == 1
    book = [[0.0, 1.0], [1.0, 0.0], [0.0, 0.0], [-1.0, 0.0], [0.0, -1.0]]
    actions = ["L", "L", "L", "N", "R"]
    ids = infer_actions(world.frames((0, 1), actions), book)
    assert purity(ids, actions) == Fraction(4, 5), (
        "Walking into the wall looks like standing still: the blocked L shares "
        "N's code. Got %r." % purity(ids, actions))


CHECKS = [globals()["s%02d" % i] for i in range(1, 45)]
