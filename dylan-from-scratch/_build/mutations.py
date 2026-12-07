# Planted bugs: classic mistakes for each mechanism. mutate.py must CAUGHT each.

MUTATIONS = [
    (
        "containment implemented as overlap",
        "predicates.py",
        "return f_q <= f_o",
        "return not f_q.isdisjoint(f_o)  # BUG: overlap",
        "1",
    ),
    (
        "exact scores everyone then filters",
        "exact.py",
        "admissible = filter_ids(phi)\n    scored = []\n    work = 0\n    for oid in admissible:\n        scored.append((distance(oid, query), oid))\n        work += 1",
        "scored = []\n    work = 0\n    for oid in OBJECTS:\n        scored.append((distance(oid, query), oid))\n        work += 1\n    scored = [(d, oid) for d, oid in scored if matches(labels_of(oid), phi)]",
        "3",
    ),
    (
        "in-filter admits every neighbor",
        "foils.py",
        "def admit(oid: str) -> bool:\n        return matches(labels_of(oid), phi)",
        "def admit(oid: str) -> bool:\n        return True  # BUG: ignore label filter",
        "4",
    ),
    (
        "trie inserts labels in raw sorted id order",
        "label_trie.py",
        "labs = sorted(f_o, key=lambda lab: (-freq.get(lab, 0), lab))\n    return labs + [TERMINAL]",
        "labs = sorted(f_o)\n    return labs + [TERMINAL]",
        "5",
    ),
    (
        "materialize every trie node",
        "materialize.py",
        "if parent is None or node_log_size(u) < node_log_size(parent):\n            g = build_complete_graph(ou, name=u.node_id)\n            u.graph = g\n            u.index_node = u\n            graphs[u.node_id] = g\n        else:\n            u.index_node = parent.index_node\n            u.graph = None\n            parent.heavy_child = u",
        "g = build_complete_graph(ou, name=u.node_id)\n        u.graph = g\n        u.index_node = u\n        graphs[u.node_id] = g",
        "6",
    ),
    (
        "strip_nested keeps nested children",
        "cover.py",
        "if any(a in s for a in ancestors(u)):\n            continue\n        out.append(u)",
        "out.append(u)  # BUG: never strip",
        "7",
    ),
    (
        "key ancestor always false",
        "search.py",
        "return len(kids) >= 2",
        "return False  # BUG: never a key ancestor",
        "8",
    ),
    (
        "bridge fixture omits ancestor bridge edge",
        "search.py",
        "g_anc.add_edge(\"a2\", \"b1\")  # bridge",
        "# BUG: forgot bridge\n    pass",
        "8",
    ),
    (
        "needs_rebuild uses >= instead of >",
        "maintenance.py",
        "return graph_size / region_size > tau",
        "return graph_size / region_size >= tau",
        "10",
    ),
    (
        "capstone skips materialize",
        "capstone.py",
        "trie = build_trie()\n    materialize(trie)\n    return trie",
        "trie = build_trie()\n    return trie  # BUG: no graphs",
        "11",
    ),
]
