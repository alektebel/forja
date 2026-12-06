"""The provided corpus: small, pinned, and planted. Provided, not an exercise.

Every kind of duplicate a real crawl holds is planted here once, so a check can
name it: an exact copy that differs only in case and spacing, a near copy that
changes a few words, a document that is merely about the same thing, and an
evaluation question that leaked into the training set.
"""

BASE = ("the river rises in the northern hills and runs south through the old "
        "mill town where the bridge was rebuilt after the flood of the last "
        "century and the market still opens every saturday morning beside the "
        "water for farmers who bring apples cheese and bread from the valley")

NEAR = ("the river rises in the northern hills and runs south through the old "
        "mill town where the bridge was rebuilt after the great flood of the last "
        "century and the market still opens every sunday morning beside the "
        "water for farmers who bring apples cheese and bread from the valley")

SIMILAR = ("a river in the northern hills feeds the valley and farmers sell "
           "apples and bread at a weekly market in a town known for its old mill "
           "and a bridge that a flood once carried away before it was rebuilt")

OTHER = ("compilers translate source code into machine instructions by parsing "
         "the program into a tree checking its types and then emitting code for "
         "each function while a register allocator decides which values live in "
         "registers and which spill to the stack")

EVAL_QUESTION = ("what is the capital city of the small mountain country whose "
                 "flag shows a red eagle on a white field and whose currency is "
                 "the lek")

LEAKED = ("quiz night notes: what is the capital city of the small mountain "
          "country whose flag shows a red eagle on a white field and whose "
          "currency is the lek answer tirana")

DOCS = (
    ("d01", BASE),
    ("d02", OTHER),
    ("d03", "  The River rises in the Northern hills and runs SOUTH through the old "
            "mill town where the bridge was rebuilt after the flood of the last "
            "century and the market still opens every saturday morning beside the "
            "water for farmers who bring apples cheese and bread from the valley  "),
    ("d04", NEAR),
    ("d05", SIMILAR),
    ("d06", LEAKED),
)

EVALS = (("q1", EVAL_QUESTION),)
