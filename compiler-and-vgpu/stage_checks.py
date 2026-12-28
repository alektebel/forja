"""One check per stage. Reading this file gives the answers away: try the stage first.

The code that your compiler makes is not compared with the official code. It runs on a small
machine at the top of this file, and only its result counts.
"""

from isa import CODES, FIELDS, LARGEST, SMALLEST, CompileError, Fault, Ins

BIG = 2 ** 31


# --- helpers ---------------------------------------------------------------------

def _word(op, d=0, a=0, b=0, imm=0):
    """An instruction as a number, made without your code."""
    return CODES[op] << 26 | d << 22 | a << 18 | b << 14 | imm & 0x3FFF


def _error(kind, work, *args):
    """The error of this kind that work(*args) ends with, or None."""
    try:
        work(*args)
    except kind as error:
        return error
    return None


def _ask(name, work, *args):
    """work(*args), and a message with `name` in it if it stops with an error."""
    try:
        return work(*args)
    except (Fault, CompileError, ArithmeticError, LookupError, RecursionError) as error:
        raise AssertionError(f"{name} should give a result; it stopped with {type(error).__name__}: {error}") from None


def _same(name, got, want, why=""):
    assert got == want and type(got) is type(want), (
        f"{name} should be {want!r}; got {got!r}" + (f". {why}" if why else ""))


def _cut(n):
    n &= 0xFFFFFFFF
    return n - (1 << 32) if n >> 31 else n


def _calc(op, a, b):
    if op in ("DIV", "MOD"):
        assert b != 0, "Your code divides by zero."
        whole = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        return _cut(whole if op == "DIV" else a - b * whole)
    return _cut({"ADD": a + b, "SUB": a - b, "MUL": a * b, "LT": int(a < b), "EQ": int(a == b)}[op])


def _play(code, lanes, memory=None, tids=None):
    """Runs code with names for registers, in all lanes. `lanes` are dicts, and they change."""
    memory = [0] * 64 if memory is None else memory
    tids = range(len(lanes)) if tids is None else tids
    labels = {}
    for at, ins in enumerate(code):
        assert isinstance(ins, tuple) and ins and (ins[0] == "label" or ins[0] in FIELDS), (
            f"{ins!r} is not an instruction")
        if ins[0] == "label":
            assert ins[1] not in labels, f"The label {ins[1]} is set twice."
            labels[ins[1]] = at
        else:
            assert len(ins) == 1 + len(FIELDS[ins[0]]), f"{ins!r} has the wrong number of parts"
    active, stack, pc, count = set(range(len(lanes))), [], 0, 0
    while pc < len(code):
        op, *rest = code[pc]
        count += 1
        assert count < 5000, "The code that you emit never comes to its end."
        pc += 1
        if op == "label":
            continue
        part = dict(zip(FIELDS[op], rest))
        for field in "dab":
            if field in part:
                assert isinstance(part[field], str), f"{code[pc - 1]!r}: {part[field]!r} is not a name"
        for field in "ab":
            if field in part and active:
                for lane in active:
                    assert part[field] in lanes[lane], f"{code[pc - 1]!r} reads {part[field]}, which has no value yet"
        if op in ("JMP", "JZ", "SPLIT", "ELSE", "WHILE"):
            assert part["imm"] in labels, f"{code[pc - 1]!r}: nobody set the label {part['imm']!r}"
            target = labels[part["imm"]]
        yes = {lane for lane in active if lanes[lane][part["a"]] != 0} if "a" in part else set()
        if op == "HALT":
            break
        if op == "JMP":
            pc = target
        elif op == "JZ":
            assert not yes or yes == active, "A JZ, and the lanes disagree. On the GPU, use SPLIT or WHILE."
            pc = pc if yes else target
        elif op == "SPLIT":
            stack.append((active, active - yes))
            active = yes
            pc = pc if yes else target
        elif op == "ELSE":
            assert stack, "There is an ELSE without a SPLIT before it."
            active = stack[-1][1]
            pc = pc if active else target
        elif op == "ENTER":
            stack.append((active, set()))
        elif op == "WHILE":
            active = yes
            pc = pc if yes else target
        elif op == "JOIN":
            assert stack, "There is a JOIN too many."
            active = stack.pop()[0]
        else:
            for lane in active:
                own = lanes[lane]
                a, b = own.get(part.get("a")), own.get(part.get("b"))
                if op == "LI":
                    assert SMALLEST <= part["imm"] <= LARGEST, f"{part['imm']} does not fit into LI. The code is {code}"
                    own[part["d"]] = part["imm"]
                elif op == "MOV":
                    own[part["d"]] = a
                elif op == "TID":
                    own[part["d"]] = tids[lane]
                elif op == "LD":
                    own[part["d"]] = memory[a]
                elif op == "ST":
                    memory[a] = b
                else:
                    own[part["d"]] = _calc(op, a, b)
    assert not stack, "Each SPLIT and each ENTER needs one JOIN. Here a JOIN is missing, or an ENTER runs again in every round."
    assert active == set(range(len(lanes))), "At the end some lanes are still switched off."
    return count


# --- bits.py ---------------------------------------------------------------------

def s01():
    from bits import wrap
    for number, want in ((5, 5), (-5, -5), (0, 0), (BIG - 1, BIG - 1), (-BIG, -BIG), (BIG, -BIG),
                         (-BIG - 1, BIG - 1), (BIG + 9, -BIG + 9), (2 * BIG, 0), (7 * BIG + 3, -BIG + 3),
                         (-6 * BIG - 1, -1), ((BIG - 1) ** 2, 1), (2 ** 61 + BIG - 1, BIG - 1), (-2 ** 61 - BIG, -BIG)):
        _same(f"wrap({number})", wrap(number), want)


def s02():
    from bits import divide
    for a, b, want in ((7, 2, 3), (-7, 2, -3), (7, -2, -3), (-7, -2, 3), (6, 3, 2), (-6, 3, -2), (-1, 5, 0),
                       (1, -5, 0), (0, -4, 0), (BIG - 1, 1, BIG - 1), (-BIG, 3, -715827882), (BIG - 1, BIG - 2, 1)):
        _same(f"divide({a}, {b})", divide(a, b), want)


def s03():
    from bits import put
    for word, value, low, bits, want in ((0, 5, 4, 4, 80), (0, -1, 0, 4, 15), (0, 0, 7, 3, 0), (0, 15, 0, 4, 15),
                                         (3, 1, 9, 2, 515), (1 << 20, 6, 3, 3, (1 << 20) + 48),
                                         (0, -8, 5, 4, 256), (7, -3, 6, 5, 7 + 29 * 64)):
        _same(f"put({word}, {value}, {low}, {bits})", put(word, value, low, bits), want,
              "The rest of the word must stay." if word else "")


def s04():
    from bits import take
    for word, low, bits, signed, want in ((0b11110000, 4, 4, False, 15), (0b11110000, 4, 4, True, -1),
                                          (0b11110111, 4, 4, True, -1), (0b1000, 0, 4, True, -8), (0b10011, 0, 4, True, 3),
                                          (0b0111, 0, 4, True, 7), (0b1000, 0, 4, False, 8), (0b101101100, 3, 3, False, 5),
                                          (0b101101100, 3, 3, True, -3), (0xFFFFFFFF, 26, 6, False, 63), (0, 5, 5, True, 0)):
        _same(f"take({word:#b}, {low}, {bits}, signed={signed})", take(word, low, bits, signed), want)
    _same("take(0b1111, 0, 4)", take(0b1111, 0, 4), 15, "Without `signed`, no value is negative.")


def s05():
    from bits import encode
    for ins in (Ins("LI", d=2, imm=5), Ins("ADD", d=1, a=2, b=3), Ins("ST", a=6, b=5), Ins("JZ", a=4, imm=700),
                Ins("LI", d=7, imm=-1), Ins("LI", d=3, imm=-8192), Ins("PUT", a=5, imm=12), Ins("JOIN"), Ins("HALT")):
        got, want = encode(ins), _word(*ins)
        assert got == want, f"encode({ins}) should be {want:032b}; got {got if not isinstance(got, int) else format(got, '032b')}"
    for op, fields in FIELDS.items():
        ins = Ins(op, **{f: {"d": 5, "a": 3, "b": 6, "imm": 77}[f] for f in fields})
        _same(f"encode({ins})", encode(ins), _word(*ins))
    _same("encode(Ins('TID', d=3, a=5, imm=9))", encode(Ins("TID", d=3, a=5, imm=9)), _word("TID", d=3),
          "TID uses only d. The other fields stay 0.")


def s06():
    from bits import decode
    for op, fields in FIELDS.items():
        values = {"d": 5, "a": 3, "b": 6, "imm": -77}
        want = Ins(op, **{f: values[f] for f in fields})
        _same(f"decode({_word(*want)})", decode(_word(*want)), want)
    _same("the imm of LI r1, -8192", decode(_word("LI", 1, imm=-8192)).imm, -8192)
    _same("the imm of LI r1, 8191", decode(_word("LI", 1, imm=8191)).imm, 8191)
    _same("the d of a word with d = 12", decode(_word("LI", 12, imm=1)).d, 12, "Only imm is signed.")
    got = decode(_word("TID", d=2, a=4, b=1, imm=3))
    _same("decode of a TID with rubbish in the other fields", got, Ins("TID", d=2), "Read only the fields that TID uses.")
    for code in (len(FIELDS), 63):
        try:
            error = _error(Fault, decode, code << 26)
        except LookupError:
            error = None
        assert error, f"No operation has the number {code}: raise Fault"


# --- cpu.py ----------------------------------------------------------------------

def s07():
    from cpu import alu
    for op, a, b, want in (("ADD", 40, 2, 42), ("SUB", 5, 9, -4), ("MUL", -6, 7, -42), ("DIV", 17, 5, 3),
                           ("DIV", -17, 5, -3), ("MOD", 17, 5, 2), ("MOD", -17, 5, -2), ("MOD", 17, -5, 2),
                           ("LT", 3, 5, 1), ("LT", 5, 3, 0), ("LT", 4, 4, 0), ("LT", -2, 1, 1), ("LT", -BIG, 1, 1), ("LT", BIG - 1, -1, 0), ("EQ", 8, 8, 1),
                           ("EQ", int("123456"), int("123456"), 1), ("MOD", -6, 3, 0), ("MOD", 6, -3, 0), ("MOD", -7, -2, -1),
                           ("EQ", 8, -8, 0), ("ADD", BIG - 1, 1, -BIG), ("SUB", -BIG, 1, BIG - 1),
                           ("MUL", 1 << 16, 1 << 16, 0), ("MUL", BIG - 1, 3, BIG - 3), ("DIV", -BIG, -1, -BIG)):
        got = _ask(f"alu({op!r}, {a}, {b})", alu, op, a, b)
        assert got == want, f"alu({op!r}, {a}, {b}) should be {want}; got {got!r}"
    for op in ("DIV", "MOD"):
        try:
            error = _error(Fault, alu, op, 6, 0)
        except ZeroDivisionError:
            error = None
        assert error, f"alu({op!r}, 6, 0) should raise Fault"
    got = _ask("alu('LT', 3, 0)", alu, "LT", 3, 0)
    assert got == 0, f"alu('LT', 3, 0) should be 0; got {got!r}. Only DIV and MOD have trouble with a 0."


def _thread(tid=0, **values):
    from cpu import Thread
    thread = Thread(tid)
    for name, value in values.items():
        thread.registers[int(name[1:])] = value
    return thread


def s08():
    start = [10, 21, 32, 43, 54, 65, 76, 87]
    for ins, want in ((Ins("LI", d=3, imm=-9), -9), (Ins("MOV", d=5, a=2), 32), (Ins("TID", d=1), 19),
                      (Ins("ADD", d=0, a=4, b=6), 130), (Ins("SUB", d=7, a=1, b=3), -22),
                      (Ins("MUL", d=2, a=2, b=2), 1024), (Ins("LT", d=6, a=0, b=7), 1), (Ins("MOD", d=4, a=7, b=0), 7),
                      (Ins("DIV", d=1, a=7, b=0), 8), (Ins("EQ", d=3, a=5, b=5), 1), (Ins("EQ", d=3, a=5, b=4), 0), (Ins("LI", d=6, imm=0), 0)):
        thread = _thread(19, **{f"r{i}": v for i, v in enumerate(start)})
        thread.compute(ins)
        expect = list(start)
        expect[ins.d] = want
        assert thread.registers == expect, f"{ins}\n  before   {start}\n  expected {expect}\n  got      {thread.registers}"


def s09():
    t, memory = _thread(r1=3, r2=1, r5=77), [10, 20, 30, 40]
    t.access(Ins("LD", d=4, a=1), memory)
    _same("Register 4 after LD r4, r1 (r1 is 3)", t.registers[4], 40)
    _ask("ST r2, r5 (r2 is 1, r5 is 77) with a memory of 4 numbers", t.access, Ins("ST", a=2, b=5), memory)
    _same("The memory after ST r2, r5 (r2 is 1, r5 is 77)", memory, [10, 77, 30, 40])
    _ask("PUT r5, 9 (r5 is 77): a slot is no address, so it", t.access, Ins("PUT", a=5, imm=9), memory)
    t.access(Ins("PUT", a=1, imm=2), memory)
    _same("The slots after PUT r5, 9 and PUT r1, 2", t.slots, {9: 77, 2: 3})
    t.access(Ins("GET", d=0, imm=9), memory)
    _same("Register 0 after GET r0, 9", t.registers[0], 77)
    _same("The memory after PUT and GET", memory, [10, 77, 30, 40], "Slots are not in the memory.")
    _same("The registers at the end", t.registers, [77, 3, 1, 0, 40, 77, 0, 0])
    for address in (4, -1, 900):
        for ins in (Ins("LD", d=4, a=1), Ins("ST", a=1, b=5)):
            t, memory = _thread(r1=address), [10, 20, 30, 40]
            try:
                error = _error(Fault, t.access, ins, memory)
            except IndexError:
                error = None
            assert error, f"{ins.op} with address {address} and a memory of 4 numbers should raise Fault"
    t, memory = _thread(r2=0, r5=8), [7, 6]
    _ask("ST r2, r5 with address 0", t.access, Ins("ST", a=2, b=5), memory)
    _ask("LD r4, r2 with address 0", t.access, Ins("LD", d=4, a=2), memory)
    assert t.registers[4] == 8 and memory == [8, 6], f"Address 0 is the first number of the memory; register 4 is {t.registers[4]}, the memory {memory}"
    t.access(Ins("PUT", a=5, imm=1), memory)
    t.access(Ins("PUT", a=2, imm=1), memory)
    for d in (6, 7):
        t.registers[d] = 99
        _ask("GET, twice from the same slot,", t.access, Ins("GET", d=d, imm=1), memory)
        assert t.registers[d] == 0, f"A slot keeps the last number that was put there (0), also after a GET; got {t.registers[d]}"
    t = _thread(r0=-5, r3=8)
    t.access(Ins("PUT", a=0, imm=6), [1])
    t.access(Ins("GET", d=3, imm=6), [1])
    _same("Register 3 after PUT r0, 6 and GET r3, 6 (r0 is -5)", t.registers[3], -5, "GET and PUT use no address.")


def s10():
    from cpu import CPU
    cpu = CPU([_word("LI", 3, imm=4), _word("TID", 2), _word("HALT")], [])
    for pc, want in ((0, Ins("LI", d=3, imm=4)), (1, Ins("TID", d=2)), (2, Ins("HALT"))):
        cpu.pc = pc
        _same(f"fetch() with pc = {pc}", cpu.fetch(), want)
        assert (cpu.pc, cpu.steps, cpu.halted) == (pc, 0, False), "fetch only looks. It must not change pc, steps or halted."
    for pc in (3, -1, 50):
        cpu.pc = pc
        try:
            error = _error(Fault, cpu.fetch)
        except IndexError:
            error = None
        assert error, f"The program has 3 words and pc is {pc}: raise Fault"


def s11():
    from cpu import CPU
    cpu = CPU([], [])
    cpu.thread.registers = [0, 5, 0, -1, 0, 0, 0, 0]
    for pc, ins, want in ((4, Ins("JMP", imm=1), 1), (4, Ins("JMP", imm=30), 30), (4, Ins("JMP", imm=0), 0), (4, Ins("JZ", a=0, imm=0), 0), (6, Ins("JZ", a=2, imm=20), 20),
                          (6, Ins("JZ", a=1, imm=20), 7), (6, Ins("JZ", a=3, imm=20), 7), (9, Ins("LI", d=1, imm=2), 10),
                          (2, Ins("ST", a=0, b=1), 3), (8, Ins("GET", d=1, imm=0), 9), (3, Ins("HALT"), 4)):
        cpu.pc = pc
        _same(f"next_pc({ins}) with pc = {pc} and registers {cpu.thread.registers}", cpu.next_pc(ins), want)
        assert cpu.pc == pc, "next_pc only answers. It must not change self.pc."


def s12():
    from cpu import CPU
    memory = [0, 0, 0]
    cpu = CPU([_word("LI", 1, imm=2), _word("ST", a=1, b=1), _word("JZ", a=1, imm=0), _word("JZ", a=0, imm=5),
               _word("HALT"), _word("JMP", imm=4)], memory, tid=3)
    for pc in (1, 2, 3, 5, 4):
        before = cpu.pc
        cpu.step()
        assert cpu.pc == pc, f"After the instruction at {before}, pc should be {pc}; it is {cpu.pc}"
        assert not cpu.halted, f"The instruction at {before} is no HALT, but self.halted is {cpu.halted}"
    assert memory == [0, 0, 2], f"LI r1, 2 and ST r1, r1 should store 2 at address 2; the memory is {memory}"
    assert cpu.thread.registers == [0, 2, 0, 0, 0, 0, 0, 0], f"Only LI r1, 2 writes a register here. JMP and JZ write none; the registers are {cpu.thread.registers}"
    assert cpu.steps == 5, f"5 steps are done; self.steps is {cpu.steps}"
    cpu.step()
    assert cpu.halted is True and cpu.steps == 6, (
        f"HALT is a step too, and sets self.halted to True; halted is {cpu.halted}, steps is {cpu.steps}")
    assert cpu.pc == 5, f"At the end, also after a HALT, set self.pc to the next instruction, 5; it is {cpu.pc}"


def s13():
    from cpu import CPU
    count = [_word("LI", 1, imm=5), _word("LI", 2, imm=1), _word("JZ", a=1, imm=6), _word("ADD", 3, 3, 1),
             _word("SUB", 1, 1, 2), _word("JMP", imm=2), _word("HALT")]
    cpu = CPU(count, [])
    cpu.run()
    assert cpu.halted and cpu.thread.registers[3] == 15, (
        f"5 + 4 + 3 + 2 + 1 is 15; register 3 holds {cpu.thread.registers[3]}, halted is {cpu.halted}")
    assert cpu.steps == 24, f"This program takes 24 steps; you did {cpu.steps}"
    assert _error(Fault, CPU(count, []).run, 24) is None, "The program needs exactly 24 steps, and most is 24: that is allowed."
    cpu = CPU(count, [])
    assert _error(Fault, cpu.run, 23), "The program needs 24 steps, and most is 23: raise Fault"
    assert cpu.steps == 23, f"With most=23 the machine should do 23 steps and stop; it did {cpu.steps}"
    assert _error(Fault, CPU([_word("JMP")], []).run, 70), "A loop without end should raise Fault after 70 steps"
    assert _error(Fault, CPU([_word("LI", 1)], []).run), "This program has no HALT. The Fault of fetch must come out."
    cpu = CPU([_word("HALT")], [])
    cpu.halted = True
    cpu.run()
    assert cpu.steps == 0, "This machine has already stopped. run should do nothing."


def s14():
    from cpu import run_threads
    words = [_word("TID", 1), _word("JZ", a=1, imm=3), _word("ADD", 2, 2, 1), _word("LI", 3, imm=10),
             _word("ADD", 2, 2, 3), _word("LD", 4, a=1), _word("ADD", 2, 2, 4), _word("ST", a=1, b=2), _word("HALT")]
    memory = [100, 200, 300, 400, 500]
    got = run_threads(words, memory, 4)
    assert memory == [110, 211, 312, 413, 500], (
        "Each of 4 threads adds 10 + tid to memory[tid]. Expected [110, 211, 312, 413, 500]; "
        f"got {memory}")
    assert got == 35, f"Thread 0 takes 8 steps and the three others 9 each, together 35; got {got!r}"
    turn = [_word("LD", 1, a=0), _word("TID", 2), _word("ADD", 1, 1, 1), _word("ADD", 1, 1, 2), _word("ST", a=0, b=1), _word("HALT")]
    memory = [5]
    run_threads(turn, memory, 4)
    assert memory == [91], f"Each thread doubles memory[0] and adds its tid. One after the other, from 0 to 3, 5 becomes 10, 21, 44, 91; got {memory[0]}"
    assert run_threads(words, memory, 0) == 0, "No threads, no steps."


# --- assembler.py ----------------------------------------------------------------

def s15():
    from assembler import split_line
    for text, want in (("  ADD r1, r2,r3   # sum", ["ADD", "r1", "r2", "r3"]), ("HALT", ["HALT"]), ("top:", ["top:"]),
                       ("", []), ("   ", []), ("# only words", []), ("LI r1 , -5# x, y", ["LI", "r1", "-5"]),
                       ("\tJZ\tr4,end # a # b", ["JZ", "r4", "end"]), ("LI r1, $5", ["LI", "r1", "$5"]), ("a:b +3", ["a:b", "+3"])):
        _same(f"split_line({text!r})", split_line(text), want)


def s16():
    from assembler import find_labels
    lines = [["top:"], ["TID", "r1"], [], ["LI", "r2", "5"], ["a:"], ["b:"], ["JMP", "top"], [], ["end:"], ["JOIN"], ["top:", "TID", "r1"], ["last:"]]
    before = [list(words) for words in lines]
    _same("find_labels of\n  " + "\n  ".join(map(str, lines)) + "\n ", find_labels(lines), {"top": 0, "a": 2, "b": 2, "end": 3, "last": 5})
    assert lines == before, "find_labels must not change the lines: they are needed again."
    _same("find_labels([])", find_labels([]), {})
    _same("find_labels([['TID', 'r1'], ['HALT']])", find_labels([["TID", "r1"], ["HALT"]]), {})


def s17():
    from assembler import operand
    labels = {"top": 7, "r": 3, "loop2": 0, "far": 9000}
    for text, field, want in (("r5", "d", 5), ("r0", "a", 0), ("r7", "b", 7), ("top", "imm", 7), ("loop2", "imm", 0),
                              ("12", "imm", 12), ("-3", "imm", -3), ("8191", "imm", 8191), ("-8192", "imm", -8192)):
        _same(f"operand({text!r}, {field!r}, {labels})", _ask(f"operand({text!r}, {field!r}, {labels})", operand, text, field, labels, 1), want)
    for text, field, why in (("r8", "d", "there are only r0 to r7"), ("r12", "a", "there are only r0 to r7"), ("r15", "b", "there are only r0 to r7"), ("r-1", "a", "there are only r0 to r7"),
                             ("far", "imm", "the label is at 9000, and that does not fit into 14 bits"), ("5", "a", "a needs a register"),
                             ("top", "b", "b needs a register"), ("x3", "a", "a register begins with r"),
                             ("rx", "d", "that is no number"), ("r", "a", "the number is missing"), ("r2", "imm", "imm needs a number or a label"),
                             ("nowhere", "imm", "there is no such label"), ("8192", "imm", "that is too large"),
                             ("-8193", "imm", "that is too small")):
        try:
            error = _error(CompileError, operand, text, field, labels, 31)
        except (ValueError, IndexError, KeyError) as other:
            error, why = None, f"{why}, and you let {type(other).__name__} out"
        assert error, f"operand({text!r}, {field!r}, ...) should raise CompileError: {why}"
        assert error.line == 31, f"The error should name line 31, the number you got; it names {error.line}"


def s18():
    from assembler import build
    for words, want in ((["LI", "r1", "5"], Ins("LI", d=1, imm=5)), (["ST", "r2", "r6"], Ins("ST", a=2, b=6)),
                        (["JZ", "r3", "end"], Ins("JZ", a=3, imm=44)), (["SUB", "r4", "r1", "r7"], Ins("SUB", d=4, a=1, b=7)),
                        (["HALT"], Ins("HALT")), (["PUT", "r5", "3"], Ins("PUT", a=5, imm=3))):
        _same(f"build({words}, {{'end': 44}}, 1)", _ask(f"build({words}, {{'end': 44}}, 1)", build, words, {"end": 44}, 1), want)
    for words, why in ((["ADDD", "r1", "r2", "r3"], "ADDD does not exist"), (["ADD", "r1", "r2"], "ADD needs 3 operands"),
                       (["HALT", "r1"], "HALT needs none"), (["TID"], "TID needs 1"), (["LI", "5", "r1"], "5 is no register"), (["JMP", "nowhere"], "there is no such label")):
        try:
            error = _error(CompileError, build, words, {}, 12)
        except (KeyError, IndexError, TypeError, ValueError) as other:
            error, why = None, f"{why}, and you let {type(other).__name__} out"
        assert error, f"build({words}, ...) should raise CompileError: {why}"
        assert error.line == 12, f"The error should name line 12; it names {error.line}"


def s19():
    from assembler import assemble
    text = "# count down\n    LI r2, 3\n\ntop:\n    JZ r2, end   # done?\n    ST r2, r2\n    JMP top\nend:\n    HALT"
    want = [_word("LI", 2, imm=3), _word("JZ", a=2, imm=4), _word("ST", a=2, b=2), _word("JMP", imm=1), _word("HALT")]
    got = _ask(f"{text}\n\n", assemble, text)
    assert got == want, f"{text}\n\nshould give {want};\ngot {got}"
    _same("assemble('')", assemble(""), [])
    for text, line in (("LI r1, 5\n\n# x\nHALT r1", 4), ("\n\nHALT r1\n", 3), ("a:\nb:\nJMP c", 3), ("LI r9, 1", 1), ("HALT\ntop: ADD r1, r2, r3", 2)):
        error = _error(CompileError, assemble, text)
        assert error, f"assemble({text!r}) should raise CompileError"
        assert error.line == line, f"In {text!r} the mistake is in line {line}; the error names line {error.line}"


# --- lexer.py --------------------------------------------------------------------

def s20():
    from lexer import skip
    for text, at, want in (("  // hi\n  x", 0, 10), ("a / b", 2, 2), ("x", 0, 0), ("x  y", 1, 3), ("   ", 0, 3), ("", 0, 0),
                           ("a // end", 2, 8), ("// one\n// two\n\ty", 0, 15), ("x = 1;", 6, 6), ("//a//b\nz", 0, 7),
                           ("a\n\n b", 1, 4), ("x /", 2, 2), ("x // y", 0, 0)):
        _same(f"skip({text!r}, {at})", _ask(f"skip({text!r}, {at})", skip, text, at), want)


def s21():
    from lexer import SYMBOLS, next_token
    for text, at, line, want in (("x <= 10", 2, 1, ("symbol", "<=", 1)), ("iffy = 1", 0, 1, ("name", "iffy", 1)), ("Total2=1", 0, 1, ("name", "Total2", 1)),
                                 ("if (x)", 0, 4, ("key", "if", 4)), ("a = 120;", 4, 2, ("number", "120", 2)),
                                 ("x1_b+2", 0, 9, ("name", "x1_b", 9)), ("_a", 0, 1, ("name", "_a", 1)),
                                 ("mem[tid]", 4, 3, ("key", "tid", 3)), ("a=-1", 1, 5, ("symbol", "=", 5)),
                                 ("a==b", 1, 5, ("symbol", "==", 5)), ("a<b", 1, 5, ("symbol", "<", 5)), ("7", 0, 6, ("number", "7", 6))):
        _same(f"next_token({text!r}, {at}, {line})", next_token(text, at, line), want)
    for symbol in SYMBOLS:
        _same(f"next_token({symbol!r}, 0, 1)", next_token(symbol, 0, 1), ("symbol", symbol, 1))
    for text, at in (("x = 2y;", 4), ("x ? y", 2), ("3_000", 0), ("!", 0)):
        error = _error(CompileError, next_token, text, at, 17)
        assert error, f"next_token({text!r}, {at}, 17) should raise CompileError"
        assert error.line == 17, f"The error should name line 17; it names {error.line}"


def s22():
    from lexer import tokens
    _same("tokens('x\\n= 1')", tokens("x\n= 1"), [("name", "x", 1), ("symbol", "=", 2), ("number", "1", 2), ("end", "", 2)])
    text = "\n// go\nwhile(a<=23){\n\n  b=a; } // stop\n\n"
    want = [("key", "while", 3), ("symbol", "(", 3), ("name", "a", 3), ("symbol", "<=", 3), ("number", "23", 3),
            ("symbol", ")", 3), ("symbol", "{", 3), ("name", "b", 5), ("symbol", "=", 5), ("name", "a", 5),
            ("symbol", ";", 5), ("symbol", "}", 5), ("end", "", 7)]
    got = _ask(f"tokens({text!r})", tokens, text)
    for i, token in enumerate(want):
        assert i < len(got) and got[i] == token, (
            f"tokens({text!r}): number {i} should be {token}; got {got[i] if i < len(got) else 'nothing'}")
    assert len(got) == len(want), f"tokens({text!r}) should end with {want[-1]}; there is more: {got[len(want):]}"
    _same("tokens('')", tokens(""), [("end", "", 1)])
    error = _error(CompileError, tokens, "a = 1;\nb = $;")
    assert error and error.line == 2, f"In 'a = 1;\\nb = $;' the mistake is in line 2; got {error!r}"


# --- parse.py --------------------------------------------------------------------

def _left(parser):
    """What the parser has not read yet."""
    return [text for _, text, _ in parser.tokens[parser.at:-1]]


def _read(method, text, want, left=(), parser=None):
    from parse import Parser
    parser = parser or Parser(text)
    got = _ask(text, getattr(parser, method))
    assert got == want, f"{text}\n  should give {want!r}\n  got         {got!r}"
    assert _left(parser) == list(left), (
        f"{text}\n  Tokens still to read should be {list(left)}; they are {_left(parser)}")


def _refuse(method, text, line=None):
    from parse import Parser
    error = _error(CompileError, getattr(Parser(text), method))
    assert error, f"{text!r} is not complete or has a mistake: {method} should raise CompileError, and it accepted it"
    assert line is None or error.line == line, f"{text!r}: the error should name line {line}; it names {error.line}"


NUM, X, Y, Z = (lambda n: ("num", n)), ("var", "x"), ("var", "y"), ("var", "z")


def s23():
    from parse import Parser

    class Small(Parser):
        """Expressions come in stage 25. Until then an expression is one name."""
        def expression(self):
            if self.kind() != "name":
                raise self.error("no expression")
            return "expression", self.next()

        def binary(self, level):
            return self.expression()

    for text, want, left in (("5", NUM(5), []), ("120 + x", NUM(120), ["+", "x"]), ("x", X, []), ("speed;", ("var", "speed"), [";"]),
                             ("tid * 2", ("tid",), ["*", "2"]), ("(x) + 1", ("expression", "x"), ["+", "1"]),
                             ("mem[y] ;", ("mem", ("expression", "y")), [";"])):
        _read("primary", text, want, left, Small(text))
    for text in ("+", ";", "", "if", "(x", "(x]", "* x", "()", "+x", "x"[1:] + "] x"):
        assert _error(CompileError, Small(text).primary), f"{text!r} is no number, no name and no (...): raise CompileError"
    error = _error(CompileError, Small("\n\n;").primary)
    assert error and error.line == 3, f"The ; is in line 3, so the error should name line 3 (self.error does); got {error!r}"


def _minus(tree):
    return "-", NUM(0), tree


def s24():
    from parse import Parser

    class Part(Parser):
        def expression(self):
            return self.binary(0)

        def binary(self, level):
            if level == 4:
                return self.unary()
            raise AssertionError("-x * y is (-x) * y: a minus belongs to one small part, not to a whole expression.")
    for text, want, left in (("-x", _minus(X), []), ("--x", _minus(_minus(X)), []), ("7", NUM(7), []), ("-5 - y", _minus(NUM(5)), ["-", "y"]),
                             ("x - 1", X, ["-", "1"]), ("---tid", _minus(_minus(_minus(("tid",)))), [])):
        _read("unary", text, want, left, Part(text))
    _refuse("unary", "-")
    _refuse("unary", "+x")
    _refuse("unary", "-;")


def s25():
    for text, want in (
            ("1 + 2 * 3", ("+", NUM(1), ("*", NUM(2), NUM(3)))), ("1 * 2 + 3", ("+", ("*", NUM(1), NUM(2)), NUM(3))),
            ("9 - 3 - 2", ("-", ("-", NUM(9), NUM(3)), NUM(2))), ("x / y / z", ("/", ("/", X, Y), Z)),
            ("9 - (3 - 2)", ("-", NUM(9), ("-", NUM(3), NUM(2)))), ("(1 + x) * y", ("*", ("+", NUM(1), X), Y)),
            ("x + 1 < y * 2", ("<", ("+", X, NUM(1)), ("*", Y, NUM(2)))), ("x < y == z", ("==", ("<", X, Y), Z)),
            ("x == y < z", ("==", X, ("<", Y, Z))), ("x % 2 != 0", ("!=", ("%", X, NUM(2)), NUM(0))),
            ("-x * y", ("*", _minus(X), Y)), ("x - -y", ("-", X, _minus(Y))), ("x >= y", (">=", X, Y)),
            ("x * y / z % x", ("%", ("/", ("*", X, Y), Z), X)), ("x > y <= z", ("<=", (">", X, Y), Z)),
            ("x % y * z", ("*", ("%", X, Y), Z)), ("x == y == z", ("==", ("==", X, Y), Z)), ("x == y != z", ("!=", ("==", X, Y), Z)),
            ("x + y - z", ("-", ("+", X, Y), Z)), ("mem[x + 1] + 2", ("+", ("mem", ("+", X, NUM(1))), NUM(2))), ("x", X)):
        _read("expression", text, want)
    _read("expression", "x + y; z", ("+", X, Y), [";", "z"])
    from parse import Parser
    parser = Parser("x * y + z")
    got = parser.binary(3)
    assert got == ("*", X, Y) and _left(parser) == ["+", "z"], (
        f"binary(3) knows only * / %. For x * y + z it returns {('*', X, Y)} and leaves + z; got {got}, left {_left(parser)}")
    for text in ("1 +", "* 2", "(x + 1", "x + * y"):
        _refuse("expression", text)


def s26():
    for text, want, left in (("x = 1;", ("set", "x", NUM(1)), []), ("mem[0] = x;", ("store", NUM(0), X), []),
                             ("y = x + 1; z = 2;", ("set", "y", ("+", X, NUM(1))), ["z", "=", "2", ";"]),
                             ("mem[x + 1] = mem[y] * 2;", ("store", ("+", X, NUM(1)), ("*", ("mem", Y), NUM(2))), [])):
        _read("assignment", text, want, left)
    _read("assignment", "x = 1;;", ("set", "x", NUM(1)), [";"])
    _refuse("assignment", "x = 1\n\ny = 2;", 3)
    for text in ("x 1;", "x == 1;", "5 = x;", "mem[1 = 2;", "tid = 1;", "x = ;", "(x) = 1;", "x = y = 1;", "x = 1 2;"):
        _refuse("assignment", text)


def s27():
    one, two = ("set", "x", NUM(1)), ("store", X, Y)
    for text, want, left in (("{ }", [], []), ("{ x = 1; }", [one], []), ("{ x = 1; mem[x] = y; x = 1; }", [one, two, one], []),
                             ("{ x = 1; } y = 2;", [one], ["y", "=", "2", ";"])):
        _read("block", text, want, left)
    from parse import Parser

    class Any(Parser):
        """Other statements come later. Here a statement is one name."""
        def statement(self):
            return "statement", self.next()
    _read("block", "{ x y }", [("statement", "x"), ("statement", "y")], (), Any("{ x y }"))
    _refuse("block", "{ x = 1;; }")
    _refuse("block", "{ x = 1;\n", 2)
    _refuse("block", "{")
    _refuse("block", "x = 1; }")
    _refuse("block", "{ x = 1 }")


def s28():
    a, b, c = ([("set", name, NUM(n))] for name, n in (("x", 1), ("y", 2), ("z", 3)))
    for text, want, left in (
            ("if (x) { }", ("if", X, [], []), []), ("if (x) { x = 1; }", ("if", X, a, []), []),
            ("if (x < 2) { x = 1; } else { y = 2; }", ("if", ("<", X, NUM(2)), a, b), []),
            ("if (x) { x = 1; } y = 2;", ("if", X, a, []), ["y", "=", "2", ";"]),
            ("if (x) { x = 1; } else if (y) { y = 2; } else { z = 3; }", ("if", X, a, [("if", Y, b, c)]), []),
            ("if (x) { } else if (y) { } else if (z) { z = 3; } else { x = 1; }", ("if", X, [], [("if", Y, [], [("if", Z, c, a)])]), []),
            ("if (x) { } else if (y) { } z = 3;", ("if", X, [], [("if", Y, [], [])]), ["z", "=", "3", ";"]),
            ("if (x) { if (y) { y = 2; } } else { z = 3; }", ("if", X, [("if", Y, b, [])], c), [])):
        _read("if_", text, want, left)
    for text in ("if x { }", "if (x { }", "if (x) x = 1;", "if (x) { } else x = 1;", "if () { }", "if x) { }", "if (x) < 2 { }"):
        _refuse("if_", text)


    from parse import Parser

    class Any(Parser):
        def while_(self):
            self.at = len(self.tokens) - 1
            return "while", X, []
    assert _error(CompileError, Any("if (x) { } else while (y) { }").if_), "After else comes a { or an if. A while needs { } around it: raise CompileError"


def s29():
    body = [("set", "x", ("-", X, NUM(1)))]
    for text, want, left in (("while (x) { x = x - 1; }", ("while", X, body), []), ("while (x < y) { } z", ("while", ("<", X, Y), []), ["z"]),
                             ("while (x) { while (y) { x = x - 1; } }", ("while", X, [("while", Y, body)]), [])):
        _read("while_", text, want, left)
    for text in ("while x { }", "while (x) x = 1;", "while (x { }", "if (x) { }", "while x) { }", "while (x) < 2 { }"):
        _refuse("while_", text)


def s30():
    from parse import parse
    _same("parse('')", parse(""), [])
    _same("parse('// nothing')", parse("// nothing"), [])
    text = "x = 1;\nif (x) { y = 2; }\nwhile (y) { }\nmem[x] = y;"
    want = [("set", "x", NUM(1)), ("if", X, [("set", "y", NUM(2))], []), ("while", Y, []), ("store", X, Y)]
    got = _ask(text, parse, text)
    assert got == want, f"{text}\n  should give {want}\n  got         {got}"
    for text, line in (("x = 1;\n}", 2), ("\n\n}", 3), ("x = 1;\n\ny", 3), ("x = 1; 5", 1), ("if (x) { } }\nx = 1;", 1)):
        error = _error(CompileError, parse, text)
        assert error, f"parse({text!r}) should raise CompileError"
        assert error.line == line, f"parse({text!r}): the mistake is in line {line}; the error names {error.line}"


# --- tree.py ---------------------------------------------------------------------

def _value(tree, x, y):
    kind = tree[0]
    if kind == "num":
        return tree[1]
    if kind == "var":
        return {"x": x, "y": y}[tree[1]]
    names = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD", "<": "LT", "==": "EQ"}
    assert kind in names, f"{kind!r} should be gone from the tree"
    return _calc(names[kind], _value(tree[1], x, y), _value(tree[2], x, y))


def s31():
    from tree import lower
    tests = {">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, "!=": lambda a, b: a != b,
             "<": lambda a, b: a < b, "==": lambda a, b: a == b}
    for op, test in tests.items():
        tree = lower((op, X, Y))
        for x, y in ((3, 8), (8, 3), (5, 5), (-4, 0), (65536, 0), (BIG - 1, 5), (5, BIG - 1), (BIG - 1, BIG - 1), (-BIG, -BIG), (-BIG, 1)):
            got = _value(tree, x, y)
            assert got == int(test(x, y)), f"{x} {op} {y} should be {int(test(x, y))}; your tree {tree} gives {got}"
    _same("lower(('>', x, 5))", lower((">", X, NUM(5))), ("<", NUM(5), X))
    for tree in (X, NUM(4), ("tid",), ("+", X, ("mem", Y)), ("<", X, ("==", Y, NUM(3)))):
        _same(f"lower({tree})", lower(tree), tree)
    _same("lower(('mem', ('>', x, y)))", lower(("mem", (">", X, Y))), ("mem", ("<", Y, X)), "Change all parts of the tree.")
    tree = lower(("*", (">=", ("!=", X, Y), NUM(1)), ("+", NUM(6), ("<=", X, Y))))
    for x, y, want in ((3, 8, 7), (8, 3, 6), (5, 5, 0)):
        got = _value(tree, x, y)
        assert got == want, f"((x != y) >= 1) * (6 + (x <= y)) with x = {x} and y = {y} should be {want}; got {got}"
    tree = lower((">", (">", X, Y), (">", NUM(0), X)))
    _same("(x > y) > (0 > x) with x = 5 and y = 2", _value(tree, 5, 2), 1)


def s32():
    from tree import fold
    for tree, want in ((("*", ("*", NUM(60), NUM(60)), X), ("*", NUM(3600), X)), (("+", NUM(2), ("-", NUM(9), NUM(4))), NUM(7)),
                       (("*", X, ("*", NUM(60), NUM(60))), ("*", X, NUM(3600))), (X, X), (NUM(3), NUM(3)), (("tid",), ("tid",)),
                       (("-", NUM(0), NUM(5)), NUM(-5)), (("/", NUM(-7), NUM(2)), NUM(-3)), (("%", NUM(-7), NUM(2)), NUM(-1)),
                       (("+", X, Y), ("+", X, Y)), (("+", NUM(1), ("tid",)), ("+", NUM(1), ("tid",))),
                       (("<", NUM(3), NUM(4)), NUM(1)), (("==", NUM(3), NUM(4)), NUM(0)), (("*", NUM(8), NUM(0)), NUM(0)),
                       (("+", NUM(BIG - 1), NUM(1)), NUM(-BIG)), (("mem", ("+", NUM(1), NUM(2))), ("mem", NUM(3))),
                       (("/", NUM(5), NUM(0)), ("/", NUM(5), NUM(0))), (("*", ("/", NUM(1), NUM(0)), NUM(0)), ("*", ("/", NUM(1), NUM(0)), NUM(0))), (NUM(0), NUM(0)),
                       (("%", NUM(5), ("-", NUM(2), NUM(2))), ("%", NUM(5), NUM(0))),
                       (("+", ("mem", NUM(4)), NUM(1)), ("+", ("mem", NUM(4)), NUM(1)))):
        try:
            got = fold(tree)
        except Fault:
            raise AssertionError(f"fold({tree}) stopped with a Fault. A division by 0 stays in the tree.") from None
        assert got == want, f"fold({tree}) should be {want}; got {got}"


# --- codegen.py ------------------------------------------------------------------

def _generator():
    from codegen import Generator
    return Generator()


def _names(code):
    """The names that the code writes to, in order."""
    return [ins[1] for ins in code if ins[0] != "label" and FIELDS[ins[0]][:1] == ("d",)]


def s33():
    for number in (5, 0, -1, LARGEST, SMALLEST, LARGEST + 1, SMALLEST - 1, 4096 * 77, 4000000, -4000000, 123456789, BIG - 1, -BIG):
        g = _generator()
        name = _ask(f"constant({number})", g.constant, number)
        assert isinstance(name, str), f"constant({number}) should return the name of a register; got {name!r}"
        lane = {}
        _play(g.code, [lane])
        assert lane.get(name) == number, f"After constant({number}) register {name} holds {lane.get(name)}. The code is {g.code}"
        if SMALLEST <= number <= LARGEST:
            assert len(g.code) == 1, f"{number} fits into one LI; the code is {g.code}"
        assert len(set(_names(g.code))) == len(g.code), f"Every result needs a name of its own; the code is {g.code}"
    first, second = g.constant(8), g.constant(9)
    assert first != second, "Two constants need two registers."
    assert g.constant(8) != first, "Also the same number again needs a new register: each % name is read only once."


def s34():
    tests = ((("+", X, ("tid",)), 12), (("-", ("*", X, Y), ("-", Y, NUM(3))), 35), (("mem", ("+", X, NUM(1))), 60),
             (("/", NUM(100), Y), 12), (("<", X, Y), 1), (("==", ("%", Y, X), NUM(1)), 0), (("%", Y, X), 3),
             (("+", ("mem", NUM(2)), ("mem", ("tid",))), 90), (("*", NUM(70000), X), 350000), (("tid",), 7), (NUM(6), 6), (X, 5))
    for tree, value in tests:
        g, lane, memory = _generator(), {"x": 5, "y": 8}, [i * 10 for i in range(9)]
        name = g.expression(tree)
        assert isinstance(name, str), f"expression({tree}) should return the name of a register; got {name!r}"
        _play(g.code, [lane], memory, [7])
        assert lane.get(name) == value, (
            f"expression({tree}) with x = 5, y = 8, tid = 7 should leave {value} in {name}; it holds {lane.get(name)}. "
            f"The code is {g.code}")
        assert (lane["x"], lane["y"]) == (5, 8), f"Working out a value must not change a variable; the code is {g.code}"
    g, lane = _generator(), {"x": 5, "y": 0}
    code = [g.expression(("+", X, ("tid",))) for _ in range(2)]
    code += [g.expression(("tid",)) for _ in range(2)]
    assert len(set(code)) == 4, "The same expression again must be worked out again, into a new register: a variable may have changed."
    g = _generator()
    assert g.expression(Y) == "y" and not g.code, "A variable is in its register already: return its name, and emit nothing."


def s35():
    for args, x, stored in ((("set", "x", NUM(5)), 5, None), (("set", "x", Y), 8, None), (("set", "x", NUM(4000000)), 4000000, None), (("set", "x", ("+", X, Y)), 11, None),
                            (("store", NUM(6), X), 3, (6, 3)), (("store", ("+", X, NUM(1)), ("*", Y, NUM(2))), 3, (4, 16)),
                            (("store", X, Y), 3, (3, 8))):
        g, lane, memory = _generator(), {"x": 3, "y": 8}, [0] * 12
        g.assignment(*args)
        _play(g.code, [lane], memory)
        assert lane["x"] == x and lane["y"] == 8, (
            f"{args} with x = 3, y = 8: x should be {x}, y 8; they are {lane['x']} and {lane['y']}. The code is {g.code}")
        want = [0] * 12
        if stored:
            want[stored[0]] = stored[1]
        assert memory == want, f"{args} with x = 3, y = 8: the memory should be {want}; it is {memory}. The code is {g.code}"
    g = _generator()
    g.assignment("set", "x", ("+", X, NUM(1)))
    assert g.code[-1][0] == "MOV" and g.code[-1][1] == "x", (
        f"A set ends with a MOV into the variable, also after a calculation; the code is {g.code}")


def _set(name, n):
    return "set", name, NUM(n)


def _both(make, args, lanes, want, text, tids=None):
    """Emit twice in a row, so that labels must be new each time. Then run once."""
    method, *args = args
    g = make()
    getattr(g, method)(*args)
    once = list(g.code)
    getattr(g, method)(*args)
    labels = [ins[1] for ins in g.code if ins[0] == "label"]
    assert len(labels) == len(set(labels)), f"Two in a row use the same label twice: {labels}. Ask self.new(\"L\") for each."
    _play(once, lanes, None, tids)
    for i, (lane, expect) in enumerate(zip(lanes, want)):
        got = {name: lane.get(name) for name in expect}
        where = f" in lane {i}" if len(lanes) > 1 else ""
        assert got == expect, f"{text}: expected {expect}{where}; got {got}. The code is {once}"
    return once


def s36():
    make = _generator
    then, other = [_set("y", 1), _set("z", 4)], [_set("y", 2)]
    for x, want in ((9, {"y": 1, "z": 4}), (0, {"y": 2, "z": 7}), (-1, {"y": 1, "z": 4})):
        _both(make, ("if_", X, then, other), [{"x": x, "y": 6, "z": 7}], [want],
              f"if (x) {{ y = 1; z = 4; }} else {{ y = 2; }} with x = {x}, y = 6, z = 7")
    for x, y in ((3, 1), (2, 6)):
        _both(make, ("if_", ("==", X, NUM(3)), then, []), [{"x": x, "y": 6, "z": 7}], [{"y": y}], f"if (x == 3) {{ y = 1; }} with x = {x}, y = 6")
    for x, y in ((0, 2), (1, 6)):
        _both(make, ("if_", X, [], other), [{"x": x, "y": 6}], [{"y": y}], f"if (x) {{ }} else {{ y = 2; }} with x = {x}, y = 6")
    for x, want in ((3, 0), (0, 5)):
        _both(make, ("if_", X, [_set("x", 0)], [_set("x", 5)]), [{"x": x}], [{"x": want}], f"if (x) {{ x = 0; }} else {{ x = 5; }} with x = {x}")
        code = _both(make, ("if_", ("/", X, NUM(2)), [], []), [{"x": x}], [{"x": x}], f"if (x / 2) {{ }} with x = {x}")
        assert any(ins[0] == "DIV" for ins in code), "The condition must be worked out also if there is nothing to do: it could fail."
    inner = [("if", Y, [_set("z", 1)], [_set("z", 2)])]
    for x, y, z in ((1, 1, 1), (1, 0, 2), (0, 1, 3), (0, 0, 3)):
        _both(make, ("if_", X, inner, [_set("z", 3)]), [{"x": x, "y": y, "z": 9}], [{"z": z}],
              f"if (x) {{ if (y) {{ z = 1; }} else {{ z = 2; }} }} else {{ z = 3; }} with x = {x}, y = {y}")


DOWN = [("set", "y", ("+", Y, X)), ("set", "x", ("-", X, NUM(1)))]


def s37():
    make = _generator
    for x, want in ((4, {"x": 0, "y": 20}), (1, {"x": 0, "y": 11}), (0, {"x": 0, "y": 10})):
        _both(make, ("while_", X, DOWN), [{"x": x, "y": 10}], [want], f"while (x) {{ y = y + x; x = x - 1; }} with x = {x}, y = 10")
    _both(make, ("while_", ("<", NUM(2), X), DOWN), [{"x": 5, "y": 0}], [{"x": 2, "y": 12}],
          "while (2 < x) { y = y + x; x = x - 1; } with x = 5, y = 0")
    inner = [("set", "z", X), ("while", Z, [("set", "y", ("+", Y, NUM(1))), ("set", "z", ("-", Z, NUM(1)))]), ("set", "x", ("-", X, NUM(1)))]
    _both(make, ("while_", X, inner), [{"x": 3, "y": 0, "z": 0}], [{"x": 0, "y": 6, "z": 0}], "two loops, one inside the other, 3 + 2 + 1 rounds")


    _endless(make, "JZ")


def _endless(make, op):
    g = make()
    g.while_(NUM(1), [])
    assert op in [ins[0] for ins in g.code] and "JMP" in [ins[0] for ins in g.code], f"while (1) {{ }} never ends. Emit the loop also if its body is empty; the code is {g.code}"


def s38():
    from codegen import Generator, generate
    program = [("while", ("<", X, NUM(3)), [("set", "x", ("+", X, NUM(1)))]), ("set", "total", ("+", ("var", "total"), X)), ("store", NUM(1), Z)]
    g, lane, memory = Generator(), {}, [7, 7]
    code = generate(program, g)
    assert isinstance(code, list), f"generate should return the code, a list; got {code!r}"
    assert code is g.code or code == g.code, "Use the generator that you get, not a new one."
    _play(code, [lane], memory)
    assert {"x", "z", "total"} <= set(lane), f"At the end x, z and total should have values; there is only {lane}. The code is {code}"
    assert lane["x"] == 3 and lane["total"] == 3, f"The program should end with x = 3 and total = 3; got {lane}"
    assert memory == [7, 0], f"z was never set, so mem[1] = z; stores 0; the memory is {memory}"
    assert code[-1] == ("HALT",), f"The last instruction should be ('HALT',); it is {code[-1]}"
    zeros = code[:3]
    assert sorted(zeros) == [("LI", name, 0) for name in ("total", "x", "z")], (
        f"The code should begin with LI ..., 0 for x, total and z, before anything else; it begins with {zeros}")
    _same("generate([], Generator())", generate([], Generator()), [("HALT",)])


def s39():
    from codegen import drop_moves
    code = [("LI", "x", 0), ("LI", "%1", 5), ("MOV", "x", "%1"), ("MOV", "y", "x"), ("TID", "%2"), ("ADD", "%3", "x", "%2"),
            ("MOV", "x", "%3"), ("TID", "%7"), ("MOV", "x", "%7"), ("label", "L4"), ("JZ", "x", "L5"), ("ST", "x", "y"), ("LD", "%6", "y"), ("MOV", "z", "%6"), ("label", "L5"), ("HALT",)]
    want = [("LI", "x", 0), ("LI", "x", 5), ("MOV", "y", "x"), ("TID", "%2"), ("ADD", "x", "x", "%2"), ("TID", "x"), ("label", "L4"),
            ("JZ", "x", "L5"), ("ST", "x", "y"), ("LD", "z", "y"), ("label", "L5"), ("HALT",)]
    before = list(code)
    got = drop_moves(code)
    assert got == want, "drop_moves:\n" + "\n".join(
        f"  {str(a):30} {str(b):30}{'' if a == b else ' <-'}" for a, b in zip(["expected"] + want, ["got"] + list(got or [])))
    assert code == before, "Do not change the list that you get. Make a new one."
    _same("drop_moves([])", drop_moves([]), [])


# --- registers.py ----------------------------------------------------------------

def s40():
    from registers import names_in
    for ins, want in ((("JZ", "x", "L2"), ["x"]), (("LI", "%1", 5), ["%1"]), (("ADD", "%3", "L2", "x"), ["%3", "L2", "x"]),
                      (("ST", "b", "a"), ["b", "a"]), (("label", "L1"), []), (("JMP", "L1"), []), (("HALT",), []),
                      (("TID", "L1"), ["L1"]), (("MUL", "x", "x", "x"), ["x", "x", "x"]), (("LD", "%2", "%1"), ["%2", "%1"]), (("SPLIT", "y", "L3"), ["y"]), (("WHILE", "%9", "L3"), ["%9"]), (("ELSE", "L3"), []), (("ENTER",), [])):
        got = _ask(f"names_in({ins})", names_in, ins)
        assert list(got) == want or (ins[0] == "MUL" and list(got) == ["x"]), f"names_in({ins}) should be {want}; got {got!r}"


def s41():
    from registers import live_ranges
    code = [("LI", "x", 0), ("LI", "y", 0), ("label", "L1"), ("TID", "%1"), ("ADD", "%2", "%1", "x"), ("ST", "%2", "y"),
            ("LI", "x", 7), ("JMP", "L1"), ("LI", "z", 1), ("HALT",)]
    got, want = live_ranges(code), {"x": (0, 6), "y": (1, 5), "%1": (3, 4), "%2": (4, 5), "z": (8, 8)}
    assert set(got) == set(want), f"The names are {sorted(want)}; got {sorted(got)}"
    for name in want:
        assert tuple(got[name]) == want[name], f"{name} is used from {want[name][0]} to {want[name][1]}; got {got[name]}"
    _same("live_ranges([])", live_ranges([]), {})


def s42():
    from registers import find_loops
    code = [("LI", "x", 0), ("label", "L1"), ("JZ", "x", "L2"), ("label", "L3"), ("JZ", "y", "L4"), ("JMP", "L3"), ("label", "L4"),
            ("JZ", "x", "L5"), ("JMP", "L6"), ("label", "L5"), ("label", "L6"), ("JMP", "L1"), ("label", "L2"), ("HALT",)]
    got = [tuple(loop) for loop in _ask("find_loops of code with an if (its JMP goes forward)", find_loops, code)]
    assert got == [(3, 5), (1, 11)], (
        f"There is a loop from 3 to 5, and one around it from 1 to 11. The JMP at 8 goes forward. Expected [(3, 5), (1, 11)]; got {got}")
    got = [tuple(loop) for loop in _ask("find_loops of a loop that starts at place 0", find_loops, [("label", "L1"), ("JZ", "x", "L2"), ("JMP", "L1"), ("label", "L2")])]
    assert got == [(0, 2)], f"This loop goes from place 0 to 2; got {got}"
    _same("find_loops without a jump", find_loops([("label", "L1"), ("HALT",)]), [])


def s43():
    from registers import stretch
    ranges = {"x": (0, 5), "%1": (4, 6), "y": (1, 20), "z": (2, 3), "w": (5, 12), "late": (15, 16)}
    before = dict(ranges)
    got = stretch(ranges, [(4, 9)])
    for name, want, why in (("x", (0, 9), "It is there before the loop and used inside"), ("%1", (4, 6), "It begins and ends inside"),
                            ("y", (1, 20), "It lives longer than the loop"), ("z", (2, 3), "It ends before the loop"),
                            ("w", (5, 12), "It begins inside, and ends after the loop"), ("late", (15, 16), "It begins after the loop")):
        assert tuple(got[name]) == want, f"The loop goes from 4 to 9. {name} {before[name]}: {why}, so {want}; got {got[name]}"
    assert ranges == before, "Do not change the dict that you get."
    got = stretch({"x": (0, 7), "y": (4, 7)}, [(6, 8), (3, 12)])
    assert tuple(got["x"]) == (0, 12), f"Loops (6, 8) and around it (3, 12): x (0, 7) should live to 12; got {got['x']}"
    assert tuple(got["y"]) == (4, 8), f"y (4, 7) begins inside the outer loop, before the inner one: it lives to 8; got {got['y']}"
    _same("stretch without loops", {n: tuple(r) for n, r in stretch({"x": (3, 4)}, []).items()}, {"x": (3, 4)})


def s44():
    from registers import victim
    ranges = {"x": (0, 90), "%7": (3, 93), "%4": (7, 9), "a": (50, 60), "b": (2, 95), "c": (80, 81)}
    for names, want in ((["x", "%4"], "x"), (["%4", "x", "a"], "x"), (["%4", "a"], "a"), (["x", "%7", "a"], "%7"), (["c", "a"], "c"), (["x", "b", "c"], "b"), (["%4"], "%4")):
        shown = {name: ranges[name] for name in names}
        _same(f"victim({names}) with {shown}", victim(list(names), ranges), want)


def s45():
    from registers import FREE, free_register
    six = {f"v{i}": FREE[i] for i in range(6)}
    places = {"x": "r0", "y": "r2", "old": "r1", "slot": 0, **six}
    for alive, want, why in (([], "r0", "Nobody is alive"), (["x"], "r1", "`old` is not alive any more, so r1 is free"),
                             (["y"], "r0", "r2 is taken"), (["y", "x"], "r1", "r2 and r0 are taken"), (["y", "old", "x"], "r3", "r0 to r2 are taken"),
                             (["v5", "v1", "v0", "v2", "v3"], "r4", "All but r4 are taken"), (list(six)[:5], "r5", "Only r5 is left"), (list(six), None, "All six are taken")):
        _same(f"free_register({alive}, {places})", free_register(list(alive), dict(places)), want, why)


def s46():
    from registers import FREE, allocate

    def ask(ranges, want, why):
        before = dict(ranges)
        got = allocate(ranges)
        assert got == want, f"{why}\n  ranges   {before}\n  expected {want}\n  got      {got}"
        assert ranges == before, "Do not change the ranges."
    ask({"x": (0, 9), "%1": (1, 2), "%2": (2, 3)}, {"x": "r0", "%1": "r1", "%2": "r1"}, "%1 is finished at 2, so %2 can take over r1.")
    ask({"b": (4, 6), "a": (1, 8), "c": (5, 7)}, {"a": "r0", "b": "r1", "c": "r2"}, "Go by the first use, not by the order in the dict.")
    ask({"a": (0, 3), "b": (1, 9), "c": (5, 6), "d": (6, 8)}, {"a": "r0", "b": "r1", "c": "r0", "d": "r0"}, "Take the first free register in FREE.")
    six = {f"v{i}": (i, 50 + i) for i in range(6)}
    full = {f"v{i}": FREE[i] for i in range(6)}
    ask({**six, "new": (10, 99)}, {**full, "new": 0}, "Seven are alive, and the new one lives longest: it goes to slot 0.")
    ask({**six, "new": (10, 20)}, {**full, "v5": 0, "new": "r5"}, "v5 lives longest. It goes to slot 0, and the new one gets its register.")
    ask({**six, "v2": (2, 80), "p": (10, 20), "q": (11, 21), "s": (22, 23)},
        {**full, "v2": 0, "p": "r2", "v5": 1, "q": "r5", "s": "r2"}, "Two have to go, to slots 0 and 1. Later, two registers are free again.")
    ask({**six, "p": (10, 90), "q": (11, 91), "s": (70, 71)}, {**full, "p": 0, "q": 1, "s": "r0"}, "A name in a slot needs no register.")
    ask({"a": (0, 3), "b": (1, 9), "c": (5, 9), "d": (10, 20)}, {"a": "r0", "b": "r1", "c": "r0", "d": "r0"}, "At 10 both b and c are finished.")
    ask({**six, "p": (10, 90), "q": (11, 91), "s": (12, 92)}, {**full, "p": 0, "q": 1, "s": 2}, "Three slots: 0, 1 and 2.")
    ask({}, {}, "No names, no places.")


def s47():
    from registers import rewrite
    places = {"x": 0, "y": "r2", "z": 3, "w": "r5", "L1": 4}
    for ins, before, middle, after in (
            (("ADD", "x", "x", "y"), [("GET", "r6", 0)], ("ADD", "r6", "r6", "r2"), [("PUT", "r6", 0)]),
            (("ADD", "w", "y", "w"), [], ("ADD", "r5", "r2", "r5"), []),
            (("SUB", "y", "x", "z"), [("GET", "r6", 0), ("GET", "r7", 3)], ("SUB", "r2", "r6", "r7"), []),
            (("ST", "z", "x"), [("GET", "r6", 3), ("GET", "r7", 0)], ("ST", "r6", "r7"), []),
            (("ST", "y", "z"), [("GET", "r7", 3)], ("ST", "r2", "r7"), []),
            (("LI", "z", 41), [], ("LI", "r6", 41), [("PUT", "r6", 3)]), (("LI", "y", 0), [], ("LI", "r2", 0), []),
            (("JZ", "z", "L1"), [("GET", "r6", 3)], ("JZ", "r6", "L1"), []), (("JMP", "L1"), [], ("JMP", "L1"), []),
            (("label", "L1"), [], ("label", "L1"), []), (("HALT",), [], ("HALT",), []),
            (("MUL", "z", "x", "x"), [("GET", "r6", 0), ("GET", "r7", 0)], ("MUL", "r6", "r6", "r7"), [("PUT", "r6", 3)])):
        got, want = _ask(f"rewrite({ins})", rewrite, ins, places), before + [middle] + after
        ok = isinstance(got, list) and len(got) == len(want) and sorted(got[:len(before)]) == before and got[len(before):] == [middle] + after
        assert ok, f"rewrite({ins}) with {places}\n  should give {want}\n  got         {got}"


# --- compiler.py -----------------------------------------------------------------

SUMS = "s = 0; i = 0; while (i < tid) { i = i + 1; if (i % 2 == 0) { s = s + i * i; } else { s = s - 1; } } mem[tid] = s;"
MANY = ("a = tid + 1; b = a * 2; c = b + a; d = c - tid; e = d * 3; f = e + 1; g = f - b; h = g * 2;"
        "mem[tid] = a + b * 2 + c * 3 + d * 4 + e * 5 + f * 6 + g * 7 + h * 8;")
AGAIN = ("k = 7; n = 0; i = 0; while (i < 4) { n = n + k; p = i * 2; q = p + 1; r = q * p; t = r - q; u = t + r + p * (q - (r + (t * 2)));"
         " i = i + 1; } mem[tid] = n;")


TWO = ("j = 0; while (j < 2) { j = j + 1; } " + AGAIN)


def _many(tid):
    a = tid + 1
    b = a * 2
    c = b + a
    d = c - tid
    e = d * 3
    f = e + 1
    g = f - b
    h = g * 2
    return a + b * 2 + c * 3 + d * 4 + e * 5 + f * 6 + g * 7 + h * 8


PROGRAMS = (
    ("mem[tid] = tid * tid;", lambda t: t * t),
    (SUMS, lambda t: sum(i * i if i % 2 == 0 else -1 for i in range(1, t + 1))),
    (MANY, _many),
    (AGAIN, lambda t: 28),
    (TWO, lambda t: 28),
    ("if (tid) { y = tid; } mem[tid] = tid + y;", lambda t: 2 * t),
    ("mem[tid] = 3000000 + -tid;", lambda t: 3000000 - t),
    ("if (tid >= 3) { if (tid != 5) { mem[tid] = 1; } else { mem[tid] = 2; } } else if (tid <= 0) { mem[tid] = 3; }",
     lambda t: 3 if t == 0 else 0 if t < 3 else 2 if t == 5 else 1),
)


def _show(text):
    return text if len(text) < 90 else text[:87] + "..."


def s48():
    from codegen import Generator
    from compiler import compile_text
    from cpu import run_threads
    for text, want in PROGRAMS:
        memory = [0] * 11
        words = compile_text(text)
        assert isinstance(words, list) and all(isinstance(word, int) for word in words), (
            f"compile_text should return a list of numbers; got {words!r:.80}")
        _ask(_show(text), run_threads, words, memory, 11)
        expect = [want(t) for t in range(11)]
        assert memory == expect, f"{_show(text)}\n  should leave {expect}\n  got          {memory}"

    made = []

    class Mine(Generator):
        def __init__(self):
            super().__init__()
            made.append(self)
    compile_text("x = 1;", Mine)
    assert made and made[0].code, "Use make() for the generator. The GPU will need another one."
    error = _error(CompileError, compile_text, "x = 1;\ny = ;")
    assert error and error.line == 2, f"A mistake in line 2 should still give a CompileError for line 2; got {error!r}"


# --- gpu.py ----------------------------------------------------------------------

def _gpu(lanes=4, memory=None, active=None, **registers):
    """A GPU without a program. r1=[...] gives register 1 of each lane."""
    from gpu import GPU
    gpu = GPU([], [0] * 8 if memory is None else memory, range(20, 20 + lanes))
    for name, values in registers.items():
        for lane, value in zip(gpu.lanes, values):
            lane.registers[int(name[1:])] = value
    if active is not None:
        gpu.active = set(active)
    return gpu


def s49():
    gpu = _gpu()
    gpu.work(Ins("TID", d=3))
    got = [lane.registers[3] for lane in gpu.lanes]
    assert got == [20, 21, 22, 23], f"After TID r3 the four lanes hold 20 to 23 in register 3; got {got}"
    assert (gpu.issued, gpu.worked) == (1, 4), f"One instruction and 4 lanes: issued 1, worked 4; got {gpu.issued} and {gpu.worked}"
    gpu.active = {1, 3}
    gpu.work(Ins("LI", d=3, imm=5))
    got = [lane.registers[3] for lane in gpu.lanes]
    assert got == [20, 5, 22, 5], f"Only lanes 1 and 3 are active, so LI r3, 5 gives [20, 5, 22, 5]; got {got}"
    assert (gpu.issued, gpu.worked) == (2, 6), f"Now issued should be 2 and worked 4 + 2 = 6; got {gpu.issued} and {gpu.worked}"
    memory = [1, 2, 3, 4, 5, 6, 7, 8]
    gpu = _gpu(memory=memory, r1=[6, 2, 6, 0], r2=[50, 60, 70, 80])
    gpu.work(Ins("ST", a=1, b=2))
    assert memory == [80, 2, 60, 4, 5, 6, 70, 8], (
        f"Lanes 0 and 2 store at address 6. They go in order, so the 70 of lane 2 stays. Expected [80, 2, 60, 4, 5, 6, 70, 8]; got {memory}")
    memory = [0]
    gpu = _gpu(lanes=12, memory=memory, active={8, 1, 11, 3})
    gpu.work(Ins("TID", d=1))
    gpu.work(Ins("ST", a=0, b=1))
    assert memory == [31], f"Lanes 1, 3, 8 and 11 all store their tid at address 0. In the order of their numbers, 31 stays; got {memory[0]}"
    assert gpu.pc == 0, "work must not move self.pc: step does that."


def s50():
    for r1, active, pc, want in (([3, 1, -2, 9], None, 4, 5), ([1, -1, 2, -2], None, 4, 5), ([0, 0, 0, 0], None, 4, 30), ([0, 7, 0, 7], {1, 3}, 11, 12),
                                 ([0, 7, 0, 7], {0, 2}, 11, 30), ([5, 0, 0, 0], {0}, 2, 3)):
        gpu = _gpu(r1=r1, active=active)
        gpu.pc = pc
        got = _ask(f"JZ r1, 30 with r1 = {r1} and active lanes {sorted(gpu.active)}: these lanes agree, so it", gpu.branch, Ins("JZ", a=1, imm=30))
        assert got == want, (
            f"JZ r1, 30 at pc {pc}, with r1 = {r1} and active lanes {sorted(gpu.active)}: next is {want}; got {got!r}")
        assert gpu.active == (active or {0, 1, 2, 3}) and gpu.pc == pc, "branch only answers. It changes nothing."
    for r1, active in (([0, 0, 0, 1], None), ([2, 0, 3, 4], None), ([0, 0, 1, 1], {1, 2})):
        assert _error(Fault, _gpu(r1=r1, active=active).branch, Ins("JZ", a=1, imm=30)), (
            f"r1 = {r1}, active {sorted(active or {0, 1, 2, 3})}: the lanes disagree, so raise Fault")


def _state(gpu, active, stack, why):
    assert gpu.active == active, f"{why}: the active lanes should be {active}; they are {gpu.active}"
    got = [(set(a), set(b)) for a, b in gpu.stack]
    assert got == stack, f"{why}: the stack should be {stack}; it is {got}"


def s51():
    everybody = {0, 1, 2, 3}
    for r2, active, want, waiting, after in (([1, 0, 5, 0], everybody, {0, 2}, {1, 3}, 7), ([0, 0, 0, 0], everybody, set(), everybody, 40),
                                             ([1, 1, 2, 3], everybody, everybody, set(), 7), ([1, 0, 0, 1], {1, 3}, {3}, {1}, 7),
                                             ([1, 0, 1, 1], {1}, set(), {1}, 40)):
        gpu = _gpu(r2=r2, active=active)
        gpu.pc, gpu.stack = 6, [({9}, {8})]
        got = gpu.split(Ins("SPLIT", a=2, imm=40))
        why = f"SPLIT r2, 40 with r2 = {r2} and active lanes {active}"
        _state(gpu, want, [({9}, {8}), (active, waiting)], why)
        assert got == after, f"{why}, at pc 6: next is {after}; got {got!r}"


def s52():
    outer = ({0, 1, 2, 3}, {3})
    for entry, active, want, after in ((({0, 1, 2}, {1}), {0, 2}, {1}, 10), (({0, 1, 2}, set()), {0, 1, 2}, set(), 33), (({0, 1, 2}, {0, 1, 2}), set(), {0, 1, 2}, 10)):
        gpu = _gpu(active=active)
        gpu.pc, gpu.stack = 9, [outer, entry]
        got = gpu.other(Ins("ELSE", imm=33))
        why = f"ELSE 33 with {entry} on top of the stack"
        _state(gpu, want, [outer, entry], why)
        assert got == after, f"{why}, at pc 9: next is {after}; got {got!r}"


def s53():
    for r4, active, want, after in (([0, 0, 6, 0], {0, 1, 2}, {2}, 15), ([1, 2, 0, 9], {0, 1, 2, 3}, {0, 1, 3}, 15), ([0, 1, 1, 1], {0}, set(), 50),
                                    ([1, 1, 1, 0], {1, 3}, {1}, 15), ([0, 0, 0, 0], {0, 1, 2, 3}, set(), 50)):
        gpu = _gpu(r4=r4, active=active)
        before = set(gpu.active)
        gpu.pc, gpu.stack = 14, [(gpu.active, set())]
        got = gpu.again(Ins("WHILE", a=4, imm=50))
        why = f"WHILE r4, 50 with r4 = {r4} and active lanes {active}"
        _state(gpu, want, [(before, set())], why + ". ENTER put the same set on the stack, so make a new one")
        assert got == after, f"{why}, at pc 14: next is {after}; got {got!r}"


# --- kernel.py -------------------------------------------------------------------

def _gpu_generator():
    from kernel import GpuGenerator
    return GpuGenerator()


def s54():
    make = _gpu_generator
    then, other = [_set("y", 1), _set("z", 4)], [_set("y", 2)]
    for xs in ((9, 0, 0, 5), (0, 0, 0, 0), (1, 2, 3, 4), (0, 1, 1, 1)):
        code = _both(make, ("if_", X, then, other), [{"x": x, "y": 6, "z": 7} for x in xs], [{"y": 1, "z": 4} if x else {"y": 2, "z": 7} for x in xs],
                     f"if (x) {{ y = 1; z = 4; }} else {{ y = 2; }}, x is {xs}")
    lanes = [{"x": 0, "y": 6, "z": 7}] * 1
    alone = _play(code, [dict(lanes[0])])
    mixed = _play(code, [{"x": 0, "y": 6, "z": 7}, {"x": 1, "y": 6, "z": 7}])
    assert alone < mixed, "If no lane wants the first part, SPLIT should jump over it, to the ELSE."
    alone = _play(code, [{"x": 1, "y": 6, "z": 7}])
    assert alone < mixed, "If no lane waits, ELSE should jump over the second part, to the JOIN."
    for xs in ((3, 2, 3, 0),):
        _both(make, ("if_", ("==", X, NUM(3)), then, []), [{"x": x, "y": 6, "z": 7} for x in xs], [{"y": 1 if x == 3 else 6} for x in xs], f"if (x == 3) {{ y = 1; ... }}, x is {xs}")
    _both(make, ("if_", X, [_set("x", 0)], [_set("x", 5)]), [{"x": x} for x in (3, 0, 1)], [{"x": x} for x in (0, 5, 0)], "if (x) { x = 0; } else { x = 5; }, x is 3, 0, 1")
    code = _both(make, ("if_", ("/", NUM(6), X), [], []), [{"x": 2}, {"x": 1}], [{}, {}], "if (6 / x) { }")
    assert any(ins[0] == "DIV" for ins in code), "The condition must be worked out also if there is nothing to do: it could fail."
    inner = [("if", Y, [_set("z", 1)], [_set("z", 2)])]
    _both(make, ("if_", X, inner, [_set("z", 3)]), [{"x": x, "y": y, "z": 9} for x in (0, 1) for y in (0, 1)],
          [{"z": z} for z in (3, 3, 2, 1)], "an if inside an if")


def s55():
    make = _gpu_generator
    for xs in ((4, 0, 1, 2), (0, 0, 0), (3, 3)):
        _both(make, ("while_", X, DOWN), [{"x": x, "y": 10} for x in xs], [{"x": 0, "y": 10 + x * (x + 1) // 2} for x in xs],
              f"while (x) {{ y = y + x; x = x - 1; }} with x = {xs}, y = 10")
    _both(make, ("while_", ("<", NUM(2), X), DOWN), [{"x": x, "y": 0} for x in (5, 1, 3)], [{"x": 2, "y": 12}, {"x": 1, "y": 0}, {"x": 2, "y": 3}],
          "while (2 < x) { y = y + x; x = x - 1; } with x = (5, 1, 3), y = 0")
    inner = [("set", "z", X), ("while", Z, [("set", "y", ("+", Y, NUM(1))), ("set", "z", ("-", Z, NUM(1)))]), ("set", "x", ("-", X, NUM(1)))]
    _both(make, ("while_", X, inner), [{"x": x, "y": 0, "z": 0} for x in (3, 0, 1, 2)], [{"y": y} for y in (6, 0, 1, 3)], "a loop inside a loop")
    _endless(make, "WHILE")


def s56():
    from compiler import compile_text
    from kernel import GpuGenerator, launch
    words = compile_text("mem[tid] = tid + 1;", GpuGenerator)
    n = len(words)
    for threads, size, groups in ((10, 8, 2), (16, 8, 2), (3, 8, 1), (7, 3, 3), (4, 1, 4), (0, 8, 0)):
        memory = [0] * 20
        got = launch(words, memory, threads, size)
        want = [t + 1 for t in range(threads)] + [0] * (20 - threads)
        assert memory == want, f"{threads} threads in groups of {size}: mem[tid] = tid + 1; should leave {want}; got {memory}"
        assert tuple(got) == (groups * n, threads * n), (
            f"{threads} threads in groups of {size}, {n} instructions each: issued {groups * n}, worked {threads * n}; got {got}")
    memory = [0]
    launch(compile_text("mem[0] = tid;", GpuGenerator), memory, 13, 5)
    assert memory == [12], f"13 threads all store their tid at address 0. In their order the last one, 12, stays; got {memory[0]}"
    memory = [3]
    launch(compile_text("if (tid % 3 == 0) { mem[0] = mem[0] * 2 + tid; }", GpuGenerator), memory, 9, 3)
    assert memory == [36], f"Threads 0, 3 and 6 each double mem[0] and add their tid, in three groups. One group after the other, 3 becomes 6, 15, 36; got {memory[0]}"
    memory = [0] * 10
    launch(words, memory, 10)
    assert memory == list(range(1, 11)), f"Without `size`, groups have 8 lanes; the memory is {memory}"
    for text, want in PROGRAMS:
        memory = [0] * 11
        _ask(_show(text), launch, compile_text(text, GpuGenerator), memory, 11)
        expect = [want(t) for t in range(11)]
        assert memory == expect, f"{_show(text)}\n  on the GPU should leave {expect}\n  got                      {memory}"


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 57)]
