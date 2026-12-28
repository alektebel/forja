"""Planted bugs: (description, file, old text, new text, stage that must catch it)."""

B, C, A, L, P, T, G, R, D, U, K = ("bits.py", "cpu.py", "assembler.py", "lexer.py", "parse.py", "tree.py", "codegen.py",
                                   "registers.py", "compiler.py", "gpu.py", "kernel.py")
MUTATIONS = []
ACCEPTED = []


def _whole(kind):
    """Rows for the variants of one kind: the old text is the whole function."""
    import ast
    import pathlib
    import sys
    import textwrap
    here = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    from variants import V
    rows = []
    for k, about, file, target, stage, body in V:
        if k != kind:
            continue
        source = (here.parent / "solutions" / file).read_text(encoding="utf-8")
        nodes = ast.parse(source).body
        for name in target.split("."):
            node = next(n for n in nodes if getattr(n, "name", None) == name)
            nodes = node.body
        code = nodes[1:] if ast.get_docstring(node) else nodes
        lines = source.splitlines(keepends=True)
        old = "".join(lines[code[0].lineno - 1:node.end_lineno])
        old_all = "".join(lines[node.lineno - 1:node.end_lineno])
        if isinstance(body, tuple):         # (text in the function, new text)
            assert old.count(body[0]) == 1, f"{about}: {body[0]!r} is there {old.count(body[0])} times"
            changed = old.replace(*body)
        else:
            changed = textwrap.indent(body.strip("\n"), " " * code[0].col_offset) + "\n"
        rows.append((about, file, old_all, old_all.replace(old, changed), stage))
    return rows


MUTATIONS += _whole("W")
ACCEPTED += _whole("C")
