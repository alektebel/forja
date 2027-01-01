"""Make gemm.c for the learner from solutions/gemm.c: every function body becomes a stub.

    python3 _build/make_template.py        writes ../gemm.c
"""

import pathlib
import re

HERE = pathlib.Path(__file__).parent
HEAD = re.compile(r"^(\w[\w ]*?)\s+(\w+)\(([^)]*)\)\s*\{", re.M)


def stubbed(source):
    out, pos, stage = [], 0, 0
    for m in HEAD.finditer(source):
        start = m.end()
        depth, end = 1, start
        while depth:
            depth += {"{": 1, "}": -1}.get(source[end], 0)
            end += 1
        stage += 1
        body = f"\n    not_written({stage});\n" + ("    return 0;\n" if m.group(1) != "void" else "")
        out.append(source[pos:start] + body + "}")
        pos = end
    return "".join(out) + source[pos:], stage


if __name__ == "__main__":
    text, count = stubbed((HERE.parent / "solutions" / "gemm.c").read_text())
    (HERE.parent / "gemm.c").write_text(text)
    print(count, "functions")
