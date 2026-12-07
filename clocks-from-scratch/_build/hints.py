HINTS = {
    "wall_order.py": {
        "sort_by_wall": "Sort by (wall, eid); return the eid list",
        "causality_violations": "For each message_edges pair, flag recv ranked before send in sort_by_wall",
    },
    "lamport.py": {
        "tick": "local + 1",
        "on_receive": "max(local, msg_time) + 1 — never msg_time + 1 alone",
        "stamp_lamport": "Replay by (tick,eid); keep channel→lamport wire table; fill Event.lamport",
        "lamport_order": "Sort by (lamport, node, eid)",
        "respects_message_edges": "Pairs where lamport(recv) <= lamport(send)",
    },
    "vector_clock.py": {
        "counter": "clock.get(node, 0)",
        "increment": "Copy dict, bump node by 1, return the copy",
        "merge": "Pointwise max over union of keys",
        "descends_from": "All keys: counter(a,k) >= counter(b,k)",
        "compare": "EQUAL / AFTER / BEFORE / CONCURRENT from descends_from both ways",
        "stamp_vector": "On recv: merge(local, msg) then increment self; wire carries send vector",
    },
    "happen_before.py": {
        "causal_edges": "same_node_edges + message_edges",
        "happens_before_closure": "Transitive closure of causal_edges into pred[eid]",
        "hb": "a in happens_before_closure(events)[b]",
        "concurrent_pairs": "Unordered pairs with no HB either way",
        "vc_agrees_with_graph": "Compare VC relation to graph HB; return disagreement triples",
    },
    "total_order.py": {
        "total_order": "Delegate to lamport_order",
        "extends_happens_before": "Pairs where a hb b but total_order ranks b first",
        "concurrent_but_ordered": "Concurrent pairs that total_order still ranks",
    },
    "capstone.py": {
        "stamp_all": "stamp_lamport + stamp_vector on a clean copy; merge fields per eid",
        "vc_concurrent_pairs": "Pairs whose vector compare is CONCURRENT",
        "wall_winner": "Earlier eid in sort_by_wall",
        "refuse_wall_resolution": "Map each VC-concurrent pair to (a,b,wall_winner)",
        "prove": "Assemble the end-to-end report dict",
    },
}
