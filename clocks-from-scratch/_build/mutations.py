# Planted bugs: classic mistakes for each mechanism. mutate.py must CAUGHT each.

MUTATIONS = [
    (
        "wall sort by tick instead of wall",
        "wall_order.py",
        "return [e.eid for e in sorted(events, key=lambda e: (e.wall, e.eid))]",
        "return [e.eid for e in sorted(events, key=lambda e: (e.tick, e.eid))]",
        "2",
    ),
    (
        "on_receive uses msg+1 without max(local)",
        "lamport.py",
        "return max(local, msg_time) + 1",
        "return msg_time + 1",
        "3",
    ),
    (
        "stamp_lamport ticks recv like a local event",
        "lamport.py",
        "msg_time = wire.get(e.channel or \"\", 0)\n            t = on_receive(local, msg_time)",
        "msg_time = wire.get(e.channel or \"\", 0)\n            t = tick(local)  # BUG: ignore message time",
        "4",
    ),
    (
        "compare flips BEFORE/AFTER",
        "vector_clock.py",
        "if a_from_b:\n        return AFTER  # a dominates b → a happened after b\n    if b_from_a:\n        return BEFORE",
        "if a_from_b:\n        return BEFORE\n    if b_from_a:\n        return AFTER",
        "5",
    ),
    (
        "merge takes pointwise min instead of max",
        "vector_clock.py",
        "return {k: max(counter(a, k), counter(b, k)) for k in keys}",
        "return {k: min(counter(a, k), counter(b, k)) for k in keys}",
        "5",
    ),
    (
        "concurrent_pairs requires HB both ways",
        "happen_before.py",
        "if a not in closure[b] and b not in closure[a]:\n                pairs.append((a, b))",
        "if a in closure[b] and b in closure[a]:\n                pairs.append((a, b))",
        "7",
    ),
    (
        "total order sorts by eid only",
        "total_order.py",
        "return lamport_order(events)",
        "return sorted(e.eid for e in events)",
        "9",
    ),
    (
        "capstone pretends there is no concurrency",
        "capstone.py",
        "return [(a, b, wall_winner(events, a, b)) for a, b in vc_concurrent_pairs(events)]",
        "return []  # BUG: pretend wall already ordered them",
        "10",
    ),
]
