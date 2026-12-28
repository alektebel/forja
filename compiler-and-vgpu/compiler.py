"""
The whole compiler in one place: text in, 32-bit numbers out.
"""

from assembler import assemble
from codegen import Generator, drop_moves, generate
from parse import parse
from registers import allocate, find_loops, live_ranges, rewrite, stretch, to_text
from tree import prepare


def translate(text, generator):
    """Given: the first half, from the text to code with as many registers as it likes."""
    return drop_moves(generate(prepare(parse(text)), generator))


def compile_text(text, make=Generator):
    """The program as 32-bit numbers. `make` makes the generator: one for each machine."""
    # TODO: stage 48: The whole compiler
    raise NotImplementedError("compile_text")
