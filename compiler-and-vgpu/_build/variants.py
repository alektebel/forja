"""Functions written another way: (kind, description, file, target, stage, change).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
A change is a new body, or a pair (text in the function, new text).
"""

V = []


def _for(file, target, stage):
    def add(kind, about, *change):
        V.append((kind, about, file, target, stage, change if len(change) == 2 else change[0]))
    return add


a = _for("bits.py", "wrap", 1)
a("W", "unchanged", "return number")
a("W", "never negative", "return number % 2 ** 32")
a("W", "cut to the limits", "return max(-2 ** 31, min(2 ** 31 - 1, number))")
a("W", "only one time around", "return number - 2 ** 32 if number >= 2 ** 31 else number + 2 ** 32 if number < -2 ** 31 else number")
a("W", "the middle on the wrong side", "n = number % 2 ** 32\nreturn n - 2 ** 32 if n > 2 ** 31 else n")
a("W", "31 bits", "return (number + 2 ** 30) % 2 ** 31 - 2 ** 30")
a("W", "sign kept, size cut", "return (abs(number) % 2 ** 31) * (1 if number >= 0 else -1)")
a("C", "with a mask", "n = number & 0xFFFFFFFF\nreturn n - (1 << 32) if n >> 31 else n")
a("C", "in a loop for the sign", "n = number % 2 ** 32\nif n >= 2 ** 31:\n    n -= 2 ** 32\nreturn n")

a = _for("bits.py", "divide", 2)
a("W", "Python's own", "return a // b")
a("W", "sign forgotten", "return abs(a) // abs(b)")
a("W", "rounded to the nearest", "return round(a / b)")
a("W", "only the sign of a", "return abs(a) // abs(b) * (1 if a >= 0 else -1)")
a("W", "one too many", "return a // b + (1 if a * b < 0 else 0)")
a("W", "a decimal number", "q = abs(a) / abs(b)\nreturn q if (a < 0) == (b < 0) else -q")
a("C", "int of a decimal number, exact for 32 bits", "return int(a / b)")
a("C", "from Python's own", "q = a // b\nreturn q + 1 if q < 0 and q * b != a else q")

a = _for("bits.py", "put", 3)
a("W", "neighbours not protected", "return word | value << low")
a("W", "old word forgotten", "return (value % 2 ** bits) << low")
a("W", "low ignored", "return word | value % 2 ** bits")
a("W", "one bit too few", "return word | (value % 2 ** (bits - 1)) << low")
a("W", "size instead of the negative", "return word | (abs(value) % 2 ** bits) << low")
a("W", "bits and low exchanged", "return word | (value % 2 ** low) << bits")
a("C", "with a mask", "return word | (value & ((1 << bits) - 1)) << low")
a("C", "added", "return word + (value % 2 ** bits) * 2 ** low")

a = _for("bits.py", "take", 4)
a("W", "signed ignored", "return (word >> low) % 2 ** bits")
a("W", "always signed", "value = (word >> low) % 2 ** bits\nreturn value - 2 ** bits if value >= 2 ** (bits - 1) else value")
a("W", "upper neighbours come along", "value = word >> low\nif signed and value >= 2 ** (bits - 1):\n    value -= 2 ** bits\nreturn value")
a("W", "the smallest number is positive", ("value >= 2 ** (bits - 1)", "value > 2 ** (bits - 1)"))
a("W", "low ignored", ("(word >> low) %", "word %"))
a("W", "only the sign is lost", ("value -= 2 ** bits", "value -= 2 ** (bits - 1)"))
a("C", "with a mask", "value = word >> low & (1 << bits) - 1\nreturn value - (1 << bits) if signed and value >> (bits - 1) else value")

a = _for("bits.py", "encode", 5)
a("W", "operation forgotten", ("put(0, CODES[ins.op], *LAYOUT[\"op\"])", "0"))
a("W", "all fields, used or not", ("FIELDS[ins.op]", "('d', 'a', 'b', 'imm')"))
a("W", "only the last field", ("word = put(word, getattr", "word = put(put(0, CODES[ins.op], *LAYOUT['op']), getattr"))
a("W", "never imm", ("for field in FIELDS[ins.op]:", "for field in FIELDS[ins.op][:2] if 'imm' not in FIELDS[ins.op] else FIELDS[ins.op][:-1]:"))
a("W", "result thrown away", ("word = put(word, getattr", "put(word, getattr"))
a("C", "with sum", "values = {'op': CODES[ins.op], **{f: getattr(ins, f) for f in FIELDS[ins.op]}}\nreturn sum(put(0, v, *LAYOUT[f]) for f, v in values.items())")

a = _for("bits.py", "decode", 6)
a("W", "no operation: HALT", ("raise Fault(f\"{word:#010x} is not an instruction\")", "return Ins('HALT')"))
a("W", "IndexError comes out", ("if code >= len(NAMES):", "if False:"))
a("W", "one too many", ("code >= len(NAMES)", "code > len(NAMES)"))
a("W", "imm never negative", (", signed=f == \"imm\"", ""))
a("W", "everything signed", ("signed=f == \"imm\"", "signed=True"))
a("W", "reads all fields", ("FIELDS[op]", "('d', 'a', 'b', 'imm')"))
a("W", "returns the name only", ("return Ins(op, **{f: take(word, *LAYOUT[f], signed=f == \"imm\") for f in FIELDS[op]})", "return op"))
a("C", "with try", "code = take(word, *LAYOUT['op'])\ntry:\n    op = NAMES[code]\nexcept IndexError:\n    raise Fault('what is this?')\nins = Ins(op)\nfor f in FIELDS[op]:\n    low, bits = LAYOUT[f]\n    ins = ins._replace(**{f: take(word, low, bits, f == 'imm')})\nreturn ins")

a = _for("cpu.py", "alu", 7)
a("W", "not wrapped", ("return wrap(result)", "return result"))
a("W", "Python's remainder", ("a - b * divide(a, b)", "a % b"))
a("W", "Python's division", ("result = divide(a, b)", "result = a // b"))
a("W", "0 for a division by zero", ("raise Fault(f\"{op} by zero\")", "return 0"))
a("W", "only DIV is checked", ("op in (\"DIV\", \"MOD\") and", "op == 'DIV' and"))
a("W", "every operation with 0 stops", ("op in (\"DIV\", \"MOD\") and b == 0", "b == 0"))
a("W", "less or equal", ("int(a < b)", "int(a <= b)"))
a("W", "wrong way round", ("result = a - b\n", "result = b - a\n"))
a("W", "EQ is not equal", ("int(a == b)", "int(a != b)"))
a("W", "wraps only the sum", ("return wrap(result)", "return wrap(result) if op == 'ADD' else result"))
a("C", "a dict of functions", "if b == 0 and op in ('DIV', 'MOD'):\n    raise Fault('zero')\nreturn wrap({'ADD': lambda: a + b, 'SUB': lambda: a - b, 'MUL': lambda: a * b, 'DIV': lambda: divide(a, b),\n    'MOD': lambda: a - b * divide(a, b), 'LT': lambda: a < b, 'EQ': lambda: a == b}[op]())")

a = _for("cpu.py", "Thread.compute", 8)
a("W", "number of the register, not its value", ("alu(ins.op, r[ins.a], r[ins.b])", "alu(ins.op, ins.a, ins.b)"))
a("W", "MOV copies the number", ("r[ins.d] = r[ins.a]", "r[ins.d] = ins.a"))
a("W", "MOV the wrong way", ("r[ins.d] = r[ins.a]", "r[ins.a] = r[ins.d]"))
a("W", "always the first register", ("r[ins.d] = alu(", "r[0] = alu("))
a("W", "TID is 0", ("self.tid", "0"))
a("W", "a and b exchanged", ("r[ins.a], r[ins.b])", "r[ins.b], r[ins.a])"))
a("W", "returns it", ("r[ins.d] = alu(", "return alu("))
a("W", "LI adds", ("r[ins.d] = ins.imm", "r[ins.d] += ins.imm"))
a("C", "one assignment", "r = self.registers\nif ins.op in ('LI', 'MOV', 'TID'):\n    r[ins.d] = {'LI': ins.imm, 'MOV': r[ins.a], 'TID': self.tid}[ins.op]\nelse:\n    self.registers[ins.d] = alu(ins.op, r[ins.a], r[ins.b])")

a = _for("cpu.py", "Thread.access", 9)
a("W", "a is the address", ("r[ins.d] = memory[r[ins.a]]", "r[ins.d] = memory[ins.a]"))
a("W", "ST exchanged", ("memory[r[ins.a]] = r[ins.b]", "memory[r[ins.b]] = r[ins.a]"))
a("W", "stores the number of b", ("= r[ins.b]", "= ins.b"))
a("W", "negative is allowed", ("not 0 <= r[ins.a] < len(memory)", "r[ins.a] >= len(memory)"))
a("W", "one too many", ("< len(memory)", "<= len(memory)"))
a("W", "slots in the memory", ("self.slots[ins.imm] = r[ins.a]", "memory[ins.imm % len(memory)] = r[ins.a]"))
a("W", "only one slot", "r = self.registers\nif ins.op == 'GET':\n    r[ins.d] = self.slots[0]\nelif ins.op == 'PUT':\n    self.slots = {0: r[ins.a]}\nelif not 0 <= r[ins.a] < len(memory):\n    raise Fault('x')\nelif ins.op == 'LD':\n    r[ins.d] = memory[r[ins.a]]\nelse:\n    memory[r[ins.a]] = r[ins.b]")
a("W", "checks GET and PUT too", "r = self.registers\nif not 0 <= r[ins.a] < len(memory):\n    raise Fault('x')\nif ins.op == 'GET':\n    r[ins.d] = self.slots[ins.imm]\nelif ins.op == 'PUT':\n    self.slots[ins.imm] = r[ins.a]\nelif ins.op == 'LD':\n    r[ins.d] = memory[r[ins.a]]\nelse:\n    memory[r[ins.a]] = r[ins.b]")
a("C", "check first, only for LD and ST", "r = self.registers\naddress = r[ins.a]\nif ins.op in ('LD', 'ST') and (address < 0 or address >= len(memory)):\n    raise Fault('outside')\nif ins.op == 'LD':\n    r[ins.d] = memory[address]\nif ins.op == 'ST':\n    memory[address] = r[ins.b]\nif ins.op == 'GET':\n    r[ins.d] = self.slots.get(ins.imm, 0)\nif ins.op == 'PUT':\n    self.slots[ins.imm] = address")

a = _for("cpu.py", "CPU.fetch", 10)
a("W", "negative counts from the end", ("not 0 <= self.pc < len(self.words)", "self.pc >= len(self.words)"))
a("W", "one too many", ("< len(self.words)", "<= len(self.words)"))
a("W", "not decoded", ("return decode(self.words[self.pc])", "return self.words[self.pc]"))
a("W", "moves on", ("return decode(self.words[self.pc])", "self.pc += 1\nreturn decode(self.words[self.pc - 1])".replace("\n", "\n        ")))
a("W", "always the first", ("self.words[self.pc]", "self.words[0]"))
a("C", "with in range", "if self.pc in range(len(self.words)):\n    return decode(self.words[self.pc])\nraise Fault(f'{self.pc}')")

a = _for("cpu.py", "CPU.next_pc", 11)
a("W", "jumps when it is not 0", ("== 0:", "!= 0:"))
a("W", "the number of the register", ("self.thread.registers[ins.a] == 0", "ins.a == 0"))
a("W", "jumps from here", ("if ins.op == \"JMP\":\n            return ins.imm", "if ins.op == \"JMP\":\n            return self.pc + ins.imm"))
a("W", "stays", ("return self.pc + 1", "return self.pc"))
a("W", "sets it as well", ("return self.pc + 1", "self.pc += 1\n        return self.pc"))
a("W", "negative is 0", ("== 0:", "<= 0:"))
a("W", "every instruction jumps", ("if ins.op == \"JMP\":", "if ins.imm:"))
a("C", "one condition", "jump = ins.op == 'JMP' or (ins.op == 'JZ' and not self.thread.registers[ins.a])\nreturn ins.imm if jump else self.pc + 1")

a = _for("cpu.py", "CPU.step", 12)
a("W", "steps not counted", ("self.steps += 1", "pass"))
a("W", "HALT not counted", ("self.steps += 1", "self.steps += ins.op != 'HALT'"))
a("W", "never stops", ("self.halted = True", "pass"))
a("W", "stops always", ("self.steps += 1", "self.steps += 1\n        self.halted = True"))
a("W", "pc is not moved", ("self.pc = self.next_pc(ins)", "self.next_pc(ins)"))
a("W", "moves first", "ins = self.fetch()\nself.steps += 1\nself.pc += 1\nif ins.op == 'HALT':\n    self.halted = True\nelif ins.op not in ('JMP', 'JZ'):\n    self.thread.do(ins, self.memory)\nself.pc = self.next_pc(ins)")
a("W", "nothing is done", ("self.thread.do(ins, self.memory)", "pass"))
a("W", "a memory of its own", ("ins, self.memory)", "ins, list(self.memory))"))
a("C", "pc first, from the same question", "ins = self.fetch()\nself.pc = self.next_pc(ins)\nself.steps = self.steps + 1\nself.halted = ins.op == 'HALT'\nif ins.op not in ('HALT', 'JMP', 'JZ'):\n    self.thread.do(ins, self.memory)")

a = _for("cpu.py", "CPU.run", 13)
a("W", "one step", "self.step()")
a("W", "no patience", ("self.steps >= most", "self.steps >= most - 1"))
a("W", "one step too many", ("self.steps >= most", "self.steps > most"))
a("W", "Fault even when it ends in time", "while not self.halted:\n    self.step()\n    if self.steps >= most:\n        raise Fault('x')")
a("W", "stops without a word", ("raise Fault(f\"no end after {most} steps, at pc {self.pc}\")", "return"))
a("W", "most ignored", ("self.steps >= most", "self.steps >= 1_000_000"))
a("W", "one step also when halted", "self.step()\nwhile not self.halted:\n    if self.steps >= most:\n        raise Fault('x')\n    self.step()")
a("C", "with for", "for _ in range(most):\n    if self.halted:\n        return\n    self.step()\nif not self.halted:\n    raise Fault('no end')")

a = _for("cpu.py", "run_threads", 14)
a("W", "always thread 0", ("CPU(words, memory, tid)", "CPU(words, memory)"))
a("W", "steps of the last", ("steps += cpu.steps", "steps = cpu.steps"))
a("W", "one too many", ("range(threads)", "range(threads + 1)"))
a("W", "from 1", ("range(threads)", "range(1, threads + 1)"))
a("W", "own memory for each", ("CPU(words, memory, tid)", "CPU(words, list(memory), tid)"))
a("W", "same machine again", "steps, cpu = 0, CPU(words, memory, 0)\nfor tid in range(threads):\n    cpu.thread.tid, cpu.pc, cpu.halted, cpu.steps = tid, 0, False, 0\n    cpu.run()\n    steps += cpu.steps\nreturn steps")
a("W", "nothing returned", ("return steps", "return None"))
a("C", "list and sum", "cpus = [CPU(words, memory, tid=t) for t in range(threads)]\nfor cpu in cpus:\n    cpu.run()\nreturn sum(cpu.steps for cpu in cpus)")

a = _for("assembler.py", "split_line", 15)
a("W", "comment stays", "return text.replace(',', ' ').split()")
a("W", "commas stay", "return text.split('#')[0].split()")
a("W", "a comma without a blank joins", "return text.split('#')[0].replace(',', '').split()")
a("W", "splits at commas only", "return [w.strip() for w in text.split('#')[0].split(',')]")
a("W", "splits at blanks only", "return [w for w in text.split('#')[0].replace(',', ' ').strip().split(' ') if w]")
a("W", "from the last #", "return text.rsplit('#', 1)[0].replace(',', ' ').split()")
a("W", "only whole comment lines", "return [] if text.strip().startswith('#') else text.replace(',', ' ').split()")
a("C", "regular expression", "import re\nreturn re.findall(r'[^\\s,]+', text.partition('#')[0])")

a = _for("assembler.py", "find_labels", 16)
a("W", "number of the line", "return {w[0][:-1]: i for i, w in enumerate(lines) if w and w[0].endswith(':')}")
a("W", "labels count", ("elif parts:", "if parts:"))
a("W", "empty lines count", ("elif parts:", "else:"))
a("W", "the : stays", ("parts[0][:-1]", "parts[0]"))
a("W", "place before", ("] = number", "] = number - 1"))
a("W", "takes labels out", ("labels[parts[0][:-1]] = number", "labels[parts.pop()[:-1]] = number"))
a("C", "list of instructions", "labels, done = {}, []\nfor parts in lines:\n    if not parts:\n        continue\n    if is_label(parts):\n        labels[parts[0][:-1]] = len(done)\n    else:\n        done.append(parts)\nreturn labels")

a = _for("assembler.py", "operand", 17)
a("W", "r8 is fine", (" and int(text[1:]) < REGISTERS", ""))
a("W", "first letter ignored", ("text[0] == \"r\" and ", ""))
a("W", "no label", ("if text in labels", "if False"))
a("W", "label 0 is no label", ("if text in labels", "if labels.get(text)"))
a("W", "size not checked", ("not SMALLEST <= number <= LARGEST", "False"))
a("W", "only the largest is checked", ("not SMALLEST <= number <= LARGEST", "number > LARGEST"))
a("W", "largest is refused", ("<= LARGEST", "< LARGEST"))
a("W", "smallest is refused", ("SMALLEST <=", "SMALLEST <"))
a("W", "ValueError comes out", ("except ValueError:", "except KeyError:"))
a("W", "line is always 1", ("raise CompileError(line, f\"{text} is not a register\")", "raise CompileError(1, 'x')"))
a("W", "labels for registers", ("if field != \"imm\":", "if field != 'imm' and text not in labels:"))
a("C", "the names of the registers in a list", "names = [f'r{i}' for i in range(REGISTERS)]\nif field in ('d', 'a', 'b'):\n    if text not in names:\n        raise CompileError(line, 'no register')\n    return names.index(text)\ntry:\n    number = labels[text] if text in labels else int(text)\n    assert SMALLEST <= number <= LARGEST\nexcept (ValueError, AssertionError):\n    raise CompileError(line, 'bad number')\nreturn number")

a = _for("assembler.py", "build", 18)
a("W", "number of operands not checked", ("len(texts) != len(FIELDS[op])", "False"))
a("W", "too many is fine", ("len(texts) != len(FIELDS[op])", "len(texts) < len(FIELDS[op])"))
a("W", "too few is fine", ("len(texts) != len(FIELDS[op])", "len(texts) > len(FIELDS[op])"))
a("W", "KeyError comes out", ("if op not in FIELDS:", "if False:"))
a("W", "always d, a, b", ("zip(FIELDS[op], texts)", "zip(('d', 'a', 'b'), texts)"))
a("W", "labels lost", ("operand(t, f, labels, line)", "operand(t, f, {}, line)"))
a("W", "line lost", ("operand(t, f, labels, line)", "operand(t, f, labels, 0)"))
a("W", "texts not translated", ("operand(t, f, labels, line)", "t"))
a("C", "by position", "op = parts[0]\nfields = FIELDS.get(op)\nif fields is None or len(parts) - 1 != len(fields):\n    raise CompileError(line, 'wrong')\nvalues = {}\nfor i, field in enumerate(fields):\n    values[field] = operand(parts[i + 1], field, labels, line)\nreturn Ins(op=op, **values)")

a = _for("assembler.py", "assemble", 19)
a("W", "lines from 0", ("enumerate(lines, 1)", "enumerate(lines)"))
a("W", "counts instructions, not lines", "lines = [w for w in map(split_line, text.split('\\n')) if w]\nlabels = find_labels(lines)\nreturn [encode(build(w, labels, n)) for n, w in enumerate(lines, 1) if not w[0].endswith(':')]")
a("W", "not encoded", ("encode(build(parts, labels, number))", "build(parts, labels, number)"))
a("W", "labels only from above", "out, labels, n = [], {}, 0\nfor number, line in enumerate(text.split('\\n'), 1):\n    w = split_line(line)\n    if w and w[0].endswith(':'):\n        labels[w[0][:-1]] = len(out)\n    elif w:\n        out.append(encode(build(w, labels, number)))\nreturn out")
a("W", "labels are instructions", ("if parts and not is_label(parts)", "if parts"))
a("W", "no labels", ("labels = find_labels(lines)", "labels = {}"))
a("C", "with a loop", "lines = list(map(split_line, text.splitlines()))\nlabels, out = find_labels(lines), []\nfor i in range(len(lines)):\n    if not lines[i] or is_label(lines[i]):\n        continue\n    out.append(encode(build(lines[i], labels, i + 1)))\nreturn out")
a("W", "a label and an instruction in one line", "lines = list(map(split_line, text.splitlines()))\nlabels, out = find_labels(lines), []\nfor i in range(len(lines)):\n    if not lines[i] or lines[i][0].endswith(':'):\n        continue\n    out.append(encode(build(lines[i], labels, i + 1)))\nreturn out")

a = _for("lexer.py", "skip", 20)
a("W", "blanks only", "while at < len(text) and text[at].isspace():\n    at += 1\nreturn at")
a("W", "one comment only", "while at < len(text) and text[at].isspace():\n    at += 1\nif text.startswith('//', at):\n    while at < len(text) and text[at] != '\\n':\n        at += 1\nwhile at < len(text) and text[at].isspace():\n    at += 1\nreturn at")
a("W", "one / is a comment", ("text.startswith(\"//\", at)", "text[at] == '/'"))
a("W", "no new lines", ("text[at].isspace()", "text[at] in ' \\t'"))
a("W", "no tabs", ("text[at].isspace()", "text[at] in ' \\n'"))
a("W", "a comment goes to the end of the text", ("while at < len(text) and text[at] != \"\\n\":", "while at < len(text):"))
a("W", "runs over the end", ("while at < len(text) and text[at] != \"\\n\":", "while text[at] != '\\n':"))
a("W", "from the beginning", "at = 0\n" "while at < len(text) and text[at].isspace():\n    at += 1\nreturn at")
a("C", "regular expression", "import re\nreturn re.compile(r'(\\s|//[^\\n]*)*').match(text, at).end()")
a("C", "with find", "while at < len(text):\n    if text[at:at + 2] == '//':\n        end = text.find('\\n', at)\n        at = len(text) if end < 0 else end\n    elif text[at].isspace():\n        at += 1\n    else:\n        return at\nreturn at")

a = _for("lexer.py", "next_token", 21)
a("W", "no keywords", ("\"key\" if word in KEYWORDS else \"name\"", "\"name\""))
a("W", "begins like a keyword", ("word in KEYWORDS", "word.startswith(KEYWORDS)"))
a("W", "2y is a name", ("if word[0].isdigit():", "if False:"))
a("W", "short symbols first", ("for symbol in SYMBOLS:", "for symbol in sorted(SYMBOLS, key=len):"))
a("W", "one character for each symbol", "word = read_word(text, at)\nif word.isdigit():\n    return 'number', word, line\nif word and word[0].isdigit():\n    raise CompileError(line, 'x')\nif word:\n    return 'key' if word in KEYWORDS else 'name', word, line\nif text[at] in SYMBOLS:\n    return 'symbol', text[at], line\nraise CompileError(line, 'x')")
a("W", "a number, not a text", ("return \"number\", word, line", "return \"number\", int(word), line"))
a("W", "line always 1", ("return \"symbol\", symbol, line", "return \"symbol\", symbol, 1"))
a("W", "from the beginning", ("read_word(text, at)", "read_word(text, 0)"))
a("W", "None for a strange character", ("raise CompileError(line, f\"what is {text[at]!r}?\")", "return None"))
a("C", "symbol first", "for symbol in SYMBOLS:\n    if text[at:at + len(symbol)] == symbol:\n        return ('symbol', symbol, line)\nword = read_word(text, at)\nif not word or (word[0].isdigit() and not word.isdigit()):\n    raise CompileError(line, 'no')\nkind = 'number' if word.isdigit() else 'key' if word in KEYWORDS else 'name'\nreturn (kind, word, line)")

a = _for("lexer.py", "tokens", 22)
a("W", "no end", ("return found + [(\"end\", \"\", text.count(\"\\n\") + 1)]", "return found"))
a("W", "end in line 1", ("text.count(\"\\n\") + 1)]", "1)]"))
a("W", "end in the line of the last token", ("text.count(\"\\n\") + 1)]", "found[-1][2] if found else 1)]"))
a("W", "lines from 0", ("text.count(\"\\n\", 0, at) + 1", "text.count(\"\\n\", 0, at)"))
a("W", "all in line 1", ("text.count(\"\\n\", 0, at) + 1", "1"))
a("W", "begins with a blank", ("skip(text, 0)", "0"))
a("W", "one character further", ("at + len(token[1])", "at + 1"))
a("C", "counts the lines on the way", "found, at, line = [], 0, 1\nwhile True:\n    new = skip(text, at)\n    line += text[at:new].count('\\n')\n    at = new\n    if at >= len(text):\n        break\n    found.append(next_token(text, at, line))\n    at += len(found[-1][1])\nfound.append(('end', '', line))\nreturn found")

a = _for("parse.py", "Parser.primary", 23)
a("W", "a text, not a number", ("int(self.next())", "self.next()"))
a("W", "does not go on", ("return \"var\", self.next()", "return \"var\", self.peek()"))
a("W", "stays at tid", ("            self.next()\n            return (\"tid\",)", "            return (\"tid\",)"))
a("W", "tid is a variable", ("return (\"tid\",)", "return \"var\", \"tid\""))
a("W", "no )", ("        self.expect(\")\")\n", ""))
a("W", "( ) in the tree", ("return inside", "return '()', inside"))
a("W", "a symbol is a variable", ("if self.kind() == \"name\":", "if self.kind() != 'number' and self.peek() not in ('tid', 'mem', '('):"))
a("C", "dispatch by kind", "kind, text, line = self.tokens[self.at]\nif kind == 'number':\n    self.next()\n    return ('num', int(text))\nif kind == 'name':\n    self.next()\n    return ('var', text)\nif text == 'mem':\n    return self.memory()\nif text == 'tid':\n    self.expect('tid')\n    return ('tid',)\nif text != '(':\n    raise self.error('what?')\nself.next()\ntree = self.expression()\nself.expect(')')\nreturn tree")
a("C", "binary(0) in place of expression", ("self.expression()", "self.binary(0)"))

a = _for("parse.py", "Parser.unary", 24)
a("W", "no minus", "return self.primary()")
a("W", "one minus only", ("(\"num\", 0), self.unary()", "(\"num\", 0), self.primary()"))
a("W", "minus is forgotten", ("return \"-\", (\"num\", 0), self.unary()", "return self.unary()"))
a("W", "wrong way round", ("(\"num\", 0), self.unary()", "self.unary(), (\"num\", 0)"))
a("W", "takes all that follows", ("(\"num\", 0), self.unary()", "(\"num\", 0), self.expression()"))
a("C", "counts them", "count = 0\nwhile self.peek() == '-':\n    self.next()\n    count += 1\ntree = self.primary()\nfor _ in range(count):\n    tree = ('-', ('num', 0), tree)\nreturn tree")

a = _for("parse.py", "Parser.binary", 25)
a("W", "grows on the right", "if level == len(LEVELS):\n    return self.unary()\nleft = self.binary(level + 1)\nif self.peek() in LEVELS[level]:\n    op = self.next()\n    return op, left, self.binary(level)\nreturn left")
a("W", "one operator only", ("while self.peek() in LEVELS[level]:", "if self.peek() in LEVELS[level]:"))
a("W", "all on one level", "left = self.unary()\nwhile any(self.peek() in ops for ops in LEVELS):\n    op = self.next()\n    left = op, left, self.unary()\nreturn left")
a("W", "the right side is only a small part", ("left = op, left, self.binary(level + 1)", "left = op, left, self.unary()"))
a("W", "the right side takes everything", ("left = op, left, self.binary(level + 1)", "left = op, left, self.binary(level)"))
a("W", "exchanged", ("op, left, self.binary(level + 1)", "op, self.binary(level + 1), left"))
a("W", "last level forgotten", ("level == len(LEVELS)", "level == len(LEVELS) - 1"))
a("C", "with a list of parts", "if level >= len(LEVELS):\n    return self.unary()\ntree = self.binary(level + 1)\nwhile True:\n    if self.peek() not in LEVELS[level]:\n        return tree\n    op = self.next()\n    right = self.binary(level + 1)\n    tree = (op, tree, right)")

a = _for("parse.py", "Parser.assignment", 26)
a("W", "; not needed", ("        self.expect(\";\")\n", "        if self.peek() == ';':\n            self.next()\n"))
a("W", "; is left", ("        self.expect(\";\")\n", ""))
a("W", "whole mem in the tree", ("self.memory()[1]", "self.memory()"))
a("W", "= not checked", ("self.expect(\"=\")", "self.next()"))
a("W", "small values only", ("value = self.expression()", "value = self.primary()"))
a("W", "always set", ("kind, target = \"store\"", "kind, target = \"set\""))
a("C", "from primary", "left = self.primary() if self.kind() == 'name' else self.memory()\nself.expect('=')\nvalue = self.expression()\nself.expect(';')\nreturn {'var': 'set', 'mem': 'store'}[left[0]], left[1], value")

a = _for("parse.py", "Parser.block", 27)
a("W", "one statement", "self.expect('{')\nfound = [] if self.peek() == '}' else [self.statement()]\nself.expect('}')\nreturn found")
a("W", "} is left", ("        self.expect(\"}\")\n", ""))
a("W", "end is fine", "self.expect('{')\nfound = []\nwhile self.peek() != '}' and self.kind() != 'end':\n    found.append(self.statement())\nif self.peek() == '}':\n    self.next()\nreturn found")
a("W", "a tuple", ("return found", "return tuple(found)"))
a("W", "{ not needed", ("self.expect(\"{\")", "self.peek() == '{' and self.next()"))
a("W", "never empty", ("found = []", "found = [self.statement()]"))
a("C", "expect finds the end", "self.expect('{')\nfound = []\nwhile self.kind() != 'end' and self.peek() != '}':\n    found.append(self.statement())\nself.expect('}')\nreturn found")

a = _for("parse.py", "Parser.if_", 28)
a("W", "no else", ("if self.peek() == \"else\":", "if False:"))
a("W", "no else if", ("[self.if_()] if self.peek() == \"if\" else self.block()", "self.block()"))
a("W", "else if without a list", ("[self.if_()] if", "self.if_() if"))
a("W", "None without else", ("self.block(), []", "self.block(), None"))
a("W", "parts exchanged", ("return \"if\", condition, then, other", "return \"if\", condition, other, then"))
a("W", "else is needed", ("if self.peek() == \"else\":", "self.expect('else')\n        if True:"))
a("W", "( ) not needed", ("self.expect(\"(\")", "self.peek() == '(' and self.next()"))
a("C", "primary reads the ( )", "self.expect('if')\nif self.peek() != '(':\n    raise self.error('(')\ncondition = self.primary()\nthen = self.block()\nif self.peek() != 'else':\n    return 'if', condition, then, []\nself.expect('else')\nif self.peek() == 'if':\n    return 'if', condition, then, [self.if_()]\nreturn 'if', condition, then, self.block()")

a = _for("parse.py", "Parser.while_", 29)
a("W", "becomes an if", ("return \"while\"", "return \"if\""))
a("W", "body lost", ("condition, self.block()", "condition, []"))
a("W", "any word is fine", ("self.expect(\"while\")", "self.next()"))
a("W", "one statement", ("self.block()", "self.statement()"))
a("W", "with an else", ("condition, self.block()", "condition, self.block(), []"))
a("W", "small condition", ("condition = self.expression()", "condition = self.primary()"))
a("C", "names for the parts", "for word in ('while', '('):\n    self.expect(word)\ncondition = self.expression()\nself.expect(')')\nbody = self.block()\nreturn ('while', condition, body)")

a = _for("parse.py", "parse", 30)
a("W", "one statement", "return [Parser(text).statement()] if text else []")
a("W", "stops at a }", ("while parser.kind() != \"end\":", "while parser.kind() != 'end' and parser.peek() != '}':"))
a("W", "stops quietly at a mistake", "parser, found = Parser(text), []\ntry:\n    while parser.kind() != 'end':\n        found.append(parser.statement())\nexcept CompileError:\n    pass\nreturn found")
a("W", "a block with braces", "return Parser('{' + text + '}').block()")
a("W", "assignments only", ("parser.statement()", "parser.assignment()"))
a("C", "loop with break", "p = Parser(text)\nout = []\nwhile True:\n    if p.kind() == 'end':\n        break\n    out += [p.statement()]\nreturn out")

a = _for("tree.py", "lower", 31)
a("W", "only the top", ("*(lower(part) for part in node[1:])", "*node[1:]"))
a("W", "> is not <", ("return \"<\", parts[1], parts[0]", "return '==', ('<', *parts), ('num', 0)"))
a("W", "<= is <", ("return \"==\", (\"<\", parts[1], parts[0]), (\"num\", 0)", "return \"<\", *parts"))
a("W", ">= is >", ("return \"==\", (\"<\", *parts), (\"num\", 0)", "return \"<\", parts[1], parts[0]"))
a("W", "<= and >= exchanged", "if node[0] in ('num', 'var', 'tid'):\n    return node\nk, *p = node[0], *(lower(x) for x in node[1:])\nif k == '>':\n    return '<', p[1], p[0]\nif k == '>=':\n    return '==', ('<', p[1], p[0]), ('num', 0)\nif k == '<=':\n    return '==', ('<', *p), ('num', 0)\nif k == '!=':\n    return '==', ('==', *p), ('num', 0)\nreturn k, *p")
a("W", "!= stays", ("return \"==\", (\"==\", *parts), (\"num\", 0)", "return kind, *parts"))
a("W", "!= is minus", ("return \"==\", (\"==\", *parts), (\"num\", 0)", "return '-', *parts"))
a("W", "nothing below another operation", ("return kind, *parts", "return node"))
a("C", "!= by two comparisons", ("return \"==\", (\"==\", *parts), (\"num\", 0)", "return '+', ('<', *parts), ('<', parts[1], parts[0])"))
a("C", "minus from 1", ("return \"==\", (\"<\", *parts), (\"num\", 0)", "return '-', ('num', 1), ('<', *parts)"))

a = _for("tree.py", "fold", 32)
a("W", "only the top", ("*(fold(part) for part in node[1:])", "*node[1:]"))
a("W", "not wrapped", ("return \"num\", alu(OPS[kind], left, right)", "return 'num', {'+': left + right, '-': left - right, '*': left * right}.get(kind) if kind in '+-*' else alu(OPS[kind], left, right)"))
a("W", "division by zero stops", ("if right != 0 or kind not in (\"/\", \"%\"):", "if True:"))
a("W", "0 on the right is never folded", ("right != 0 or kind not in (\"/\", \"%\")", "right != 0"))
a("W", "one number is enough", "if node[0] in ('num', 'var', 'tid'):\n    return node\nkind, *p = node[0], *(fold(x) for x in node[1:])\nif kind in OPS and p[1][0] == 'num' and (p[1][1] or kind not in '/%'):\n    return 'num', alu(OPS[kind], p[0][1] if p[0][0] == 'num' else 0, p[1][1])\nreturn kind, *p")
a("W", "Python's division", ("return \"num\", alu(OPS[kind], left, right)", "return 'num', left // right if kind == '/' else alu(OPS[kind], left, right)"))
a("W", "only the parts", ("return \"num\", alu(OPS[kind], left, right)", "return kind, *parts"))
a("W", "the old node", ("return kind, *parts", "return node"))
a("C", "alu says when it is impossible", "from isa import Fault\nif node[0] in ('num', 'var', 'tid'):\n    return node\nparts = [fold(p) for p in node[1:]]\nif node[0] in OPS and [p[0] for p in parts] == ['num', 'num']:\n    try:\n        return ('num', alu(OPS[node[0]], parts[0][1], parts[1][1]))\n    except Fault:\n        pass\nreturn (node[0], *parts)")

a = _for("codegen.py", "Generator.constant", 33)
a("W", "LI for everything", "result = self.new()\nself.emit('LI', result, number)\nreturn result")
a("W", "largest is too large", ("<= LARGEST", "< LARGEST"))
a("W", "low part forgotten", ("self.emit(\"ADD\", result, product, low)", "self.emit(\"MOV\", result, product)"))
a("W", "high does not fit", ("self.constant(number // 4096), self.constant(4096)", "self.new(), self.constant(4096)\n        self.emit('LI', high, number // 4096)"))
a("W", "same register twice", ("low, result = self.constant(number % 4096), self.new()", "low = result = self.constant(number % 4096)"))
a("W", "nothing returned", ("self.emit(\"LI\", result, number)\n            return result", "self.emit(\"LI\", result, number)"))
a("W", "always long", ("if SMALLEST <= number <= LARGEST:", "if 0 <= number <= LARGEST:"))
a("C", "divmod", "if SMALLEST <= number <= LARGEST:\n    name = self.new()\n    self.emit('LI', name, number)\n    return name\nhigh, low = divmod(number, 4096)\na, b, c = self.constant(high), self.constant(4096), self.constant(low)\np = self.new()\nself.emit('MUL', p, a, b)\nr = self.new()\nself.emit('ADD', r, c, p)\nreturn r")

a = _for("codegen.py", "Generator.expression", 34)
a("W", "copies a variable", ("        if node[0] == \"var\":\n            return node[1]\n", "        if node[0] == \"var\":\n            r = self.new()\n            self.emit('MOV', r, node[1])\n            return r\n"))
a("W", "parts exchanged", ("for part in node[1:]]", "for part in node[:0:-1]]"))
a("W", "result in the first part", ("result = self.new()", "result = parts[0] if parts else self.new()"))
a("W", "nothing returned", ("return result", "return None"))
a("W", "address in place of the value", ("\"mem\": \"LD\"", "\"mem\": \"MOV\""))
a("W", "LI for a number", ("return self.constant(node[1])", "r = self.new()\n            self.emit('LI', r, node[1])\n            return r"))
a("W", "operation before its parts", "if node[0] == 'num':\n    return self.constant(node[1])\nif node[0] == 'var':\n    return node[1]\nresult, at = self.new(), len(self.code)\nparts = [self.expression(p) for p in node[1:]]\nself.code.insert(at, ({'tid': 'TID', 'mem': 'LD', **OPS}[node[0]], result, *parts))\nreturn result")
a("C", "right part first", ("parts = [self.expression(part) for part in node[1:]]", "parts = [self.expression(part) for part in reversed(node[1:])][::-1]"))
a("C", "case by case", "kind = node[0]\nif kind == 'num':\n    return self.constant(node[1])\nif kind == 'var':\n    return node[1]\nif kind == 'tid':\n    r = self.new()\n    self.emit('TID', r)\nelif kind == 'mem':\n    a = self.expression(node[1])\n    r = self.new()\n    self.emit('LD', r, a)\nelse:\n    a, b = self.expression(node[1]), self.expression(node[2])\n    r = self.new()\n    self.emit(OPS[kind], r, a, b)\nreturn r")

a = _for("codegen.py", "Generator.assignment", 35)
a("W", "MOV the wrong way", ("self.emit(\"MOV\", target, self.expression(value))", "self.emit(\"MOV\", self.expression(value), target)"))
a("W", "ST exchanged", ("self.emit(\"ST\", address, self.expression(value))", "self.emit(\"ST\", self.expression(value), address)"))
a("W", "address is a MOV", ("self.emit(\"ST\", address, self.expression(value))", "self.emit(\"MOV\", address, self.expression(value))"))
a("W", "nothing emitted", ("self.emit(\"MOV\", target, self.expression(value))", "self.expression(value)"))
a("W", "the tree is not worked out", ("self.emit(\"MOV\", target, self.expression(value))", "self.emit(\"MOV\", target, value)"))
a("W", "store always at 0", ("address = self.expression(target)", "address = self.expression(('num', 0))"))
a("C", "value first", "result = self.expression(value)\nif kind == 'store':\n    self.emit('ST', self.expression(target), result)\nelse:\n    self.emit('MOV', target, result)")

a = _for("codegen.py", "Generator.if_", 36)
a("W", "runs into the other part", ("        self.emit(\"JMP\", end)\n", ""))
a("W", "parts exchanged", "otherwise, end = self.new('L'), self.new('L')\nself.emit('JZ', self.expression(condition), otherwise)\nself.statements(other)\nself.emit('JMP', end)\nself.emit('label', otherwise)\nself.statements(then)\nself.emit('label', end)")
a("W", "fixed labels", ("self.new(\"L\"), self.new(\"L\")", "'La', 'Lb'"))
a("W", "one label", ("otherwise, end = self.new(\"L\"), self.new(\"L\")", "otherwise = end = self.new(\"L\")"))
a("W", "JZ to the end", ("self.expression(condition), otherwise)", "self.expression(condition), end)"))
a("W", "JMP to the other part", ("self.emit(\"JMP\", end)", "self.emit(\"JMP\", otherwise)"))
a("W", "end not set", ("        self.emit(\"label\", end)", "        pass"))
a("W", "first part always", ("self.emit(\"JZ\", self.expression(condition), otherwise)", "self.expression(condition)"))
a("C", "labels in another order", "end = self.new('L')\nregister = self.expression(condition)\nno = self.new('L')\nself.emit('JZ', register, no)\nself.statements(then)\nself.emit('JMP', end)\nself.emit('label', no)\nself.statements(other)\nself.emit('label', end)")
a("C", "short without else", "no, end = self.new('L'), self.new('L')\nself.emit('JZ', self.expression(condition), no)\nself.statements(then)\nif other:\n    self.emit('JMP', end)\nself.emit('label', no)\nif other:\n    self.statements(other)\n    self.emit('label', end)")

a = _for("codegen.py", "Generator.while_", 37)
a("W", "condition only once", "top, end = self.new('L'), self.new('L')\nregister = self.expression(condition)\nself.emit('label', top)\nself.emit('JZ', register, end)\nself.statements(body)\nself.emit('JMP', top)\nself.emit('label', end)")
a("W", "an if", ("        self.emit(\"JMP\", top)\n", ""))
a("W", "body at least once", "top = self.new('L')\nend = self.new('L')\nself.emit('label', top)\nself.statements(body)\nself.emit('JZ', self.expression(condition), end)\nself.emit('JMP', top)\nself.emit('label', end)")
a("W", "fixed labels", ("self.new(\"L\"), self.new(\"L\")", "'La', 'Lb'"))
a("W", "never leaves", ("self.emit(\"JZ\", self.expression(condition), end)", "self.expression(condition)"))
a("W", "end before the JMP", "top, end = self.new('L'), self.new('L')\nself.emit('label', top)\nself.emit('JZ', self.expression(condition), end)\nself.statements(body)\nself.emit('label', end)\nself.emit('JMP', top)")
a("C", "names first", "names = [self.new('L') for _ in range(2)]\nself.emit('label', names[1])\nregister = self.expression(condition)\nself.emit('JZ', register, names[0])\nself.statements(body)\nself.emit('JMP', names[1])\nself.emit('label', names[0])")

a = _for("codegen.py", "generate", 38)
a("W", "no zeros", ("generator.emit(\"LI\", name, 0)", "pass"))
a("W", "no HALT", ("    generator.emit(\"HALT\")\n", ""))
a("W", "own generator", ("for name in variables(program):", "generator = Generator()\n    for name in variables(program):"))
a("W", "zeros at the end", "generator.statements(program)\nfor name in variables(program):\n    generator.emit('LI', name, 0)\ngenerator.emit('HALT')\nreturn generator.code")
a("W", "returns the generator", ("return generator.code", "return generator"))
a("W", "only the first variable", ("in variables(program):", "in variables(program)[:1]:"))
a("W", "HALT first", ("    for name in variables(program):", "    generator.emit('HALT')\n    for name in variables(program):"))
a("C", "sorted zeros", "zeros = [('LI', name, 0) for name in sorted(variables(program))]\ngenerator.code += zeros\ngenerator.statements(program)\ngenerator.emit('HALT')\nreturn generator.code")

a = _for("codegen.py", "drop_moves", 39)
a("W", "nothing", "return list(code)")
a("W", "all moves", ("ins[0] == \"MOV\" and ins[2].startswith(\"%\")", "ins[0] == \"MOV\""))
a("W", "only behind ADD", ("ins[0] == \"MOV\" and ins[2].startswith(\"%\")", "ins[0] == \"MOV\" and ins[2].startswith(\"%\") and short[-1][0] == 'ADD'"))
a("W", "moves only thrown away", "return [i for i in code if not (i[0] == 'MOV' and i[2].startswith('%'))]")
a("W", "changes the list", "i = 0\nwhile i < len(code):\n    if code[i][0] == 'MOV' and code[i][2].startswith('%'):\n        code[i - 1] = (code[i - 1][0], code[i][1], *code[i - 1][2:])\n        del code[i]\n    else:\n        i += 1\nreturn code")
a("W", "keeps the instruction too", ("short.pop()", "short[-1]"))
a("C", "looks ahead", "out, i = [], 0\nwhile i < len(code):\n    after = code[i + 1] if i + 1 < len(code) else ('',)\n    if after[0] == 'MOV' and after[2][0] == '%':\n        out.append((code[i][0], after[1]) + tuple(code[i][2:]))\n        i += 2\n    else:\n        out.append(code[i])\n        i += 1\nreturn out")

a = _for("registers.py", "names_in", 40)
a("W", "everything", ("if field != \"imm\"", ""))
a("W", "all texts", "return [w for w in ins[1:] if isinstance(w, str)] if ins[0] != 'label' else []")
a("W", "guesses labels by the L", "return [w for w in ins[1:] if isinstance(w, str) and w[0] != 'L']")
a("W", "a label crashes", ("    if ins[0] == \"label\":\n        return []\n", ""))
a("W", "without the target", ("zip(FIELDS[ins[0]], ins[1:])", "list(zip(FIELDS[ins[0]], ins[1:]))[ins[0] not in ('ST', 'JZ', 'SPLIT'):]"))
a("W", "sorted", ("return [name for field, name in zip(FIELDS[ins[0]], ins[1:]) if field != \"imm\"]", "return sorted(name for field, name in zip(FIELDS[ins[0]], ins[1:]) if field != \"imm\")"))
a("C", "with get", "names = []\nfor i, field in enumerate(FIELDS.get(ins[0], ())):\n    if field in ('d', 'a', 'b'):\n        names.append(ins[i + 1])\nreturn names")

a = _for("registers.py", "live_ranges", 41)
a("W", "first is the last", ("first = ranges[name][0] if name in ranges else at", "first = at"))
a("W", "last is the first", ("first, at", "first, first"))
a("W", "from 1", ("enumerate(code)", "enumerate(code, 1)"))
a("W", "labels not counted", "ranges, at = {}, 0\nfor ins in code:\n    for name in names_in(ins):\n        ranges[name] = ranges.get(name, (at,))[0], at\n    at += ins[0] != 'label'\nreturn ranges")
a("W", "after the last", ("first, at\n", "first, at + 1\n"))
a("C", "all places", "places = {}\nfor at, ins in enumerate(code):\n    for name in names_in(ins):\n        places.setdefault(name, []).append(at)\nreturn {name: (min(p), max(p)) for name, p in places.items()}")

a = _for("registers.py", "find_loops", 42)
a("W", "all jumps", "labels = {i[1]: at for at, i in enumerate(code) if i[0] == 'label'}\nreturn [(labels[i[1]], at) for at, i in enumerate(code) if i[0] == 'JMP']")
a("W", "order of the labels", ("return loops", "return sorted(loops)"))
a("W", "exchanged", ("(labels[ins[1]], at)", "(at, labels[ins[1]])"))
a("W", "only one", ("return loops", "return loops[:1]"))
a("W", "only the last", ("return loops", "return loops[-1:]"))
a("W", "name and not place", ("(labels[ins[1]], at)", "(ins[1], at)"))
a("C", "all labels first, then compare", "labels = {i[1]: at for at, i in enumerate(code) if i[0] == 'label'}\nreturn [(labels[i[1]], at) for at, i in enumerate(code) if i[0] == 'JMP' and labels[i[1]] < at]")

a = _for("registers.py", "stretch", 43)
a("W", "unchanged", "return dict(ranges)")
a("W", "everything in the loop", ("first < start <= last <= end", "start <= last <= end"))
a("W", "those that end later become shorter", ("first < start <= last <= end", "first < start <= last"))
a("W", "those that ended before too", ("first < start <= last <= end", "first < start and last <= end"))
a("W", "only the first loop", ("in loops:", "in loops[:1]:"))
a("W", "only the last loop", ("in loops:", "in loops[-1:]:"))
a("W", "changes the ranges", ("longer = dict(ranges)", "longer = ranges"))
a("C", "looks at the old ranges", ("in longer.items():", "in ranges.items():"))
a("C", "max", "out = {}\nfor name, (first, last) in ranges.items():\n    for start, end in loops:\n        if first < start and start <= last:\n            last = max(last, end)\n    out[name] = (first, last)\nreturn out")

a = _for("registers.py", "victim", 44)
a("W", "the first to end", "return min(names, key=lambda n: ranges[n][1])")
a("W", "the oldest", "return min(names, key=lambda n: ranges[n][0])")
a("W", "the newest", "return names[-1]")
a("W", "the longest range", "return max(names, key=lambda n: ranges[n][1] - ranges[n][0])")
a("W", "among all names", "return max(ranges, key=lambda n: ranges[n][1])")
a("W", "the last by name", "return max(names)")
a("W", "the last to begin", "return max(names, key=lambda n: ranges[n])")
a("C", "a loop", "worst = names[0]\nfor name in names:\n    if ranges[name][1] > ranges[worst][1]:\n        worst = name\nreturn worst")
a("C", "sorted", "return sorted(names, key=lambda n: ranges[n][1])[-1]")

a = _for("registers.py", "free_register", 45)
a("W", "the last one", ("in FREE:", "in reversed(FREE):"))
a("W", "nobody has one", ("[places[name] for name in alive]", "[]"))
a("W", "all that were ever given", ("[places[name] for name in alive]", "list(places.values())"))
a("W", "by number", "return FREE[len(alive)] if len(alive) < len(FREE) else None")
a("W", "a scratch register", ("return None", "return 'r6'"))
a("W", "no answer for the last one", ("in FREE:", "in FREE[:5]:"))
a("C", "next", "taken = {places[name] for name in alive}\nreturn next((r for r in FREE if r not in taken), None)")

a = _for("registers.py", "allocate", 46)
a("W", "never free again", (" if ranges[other][1] > ranges[name][0]]", "]"))
a("W", "free one step later", ("ranges[other][1] > ranges[name][0]", "ranges[other][1] >= ranges[name][0]"))
a("W", "order of the dict", ("sorted(ranges, key=lambda name: ranges[name][0])", "ranges"))
a("W", "always the same slot", ("slots += 1", "slots += 0"))
a("W", "slots from 1", ("slots = {}, [], 0", "slots = {}, [], 1"))
a("W", "the new one always goes", ("loser = victim(alive, ranges)", "loser = name"))
a("W", "an old one always goes", ("loser = victim(alive, ranges)", "loser = victim(alive[:-1], ranges)"))
a("W", "the loser keeps its place in the list", ("            alive.remove(loser)\n", ""))
a("W", "the new one is not alive", ("        alive.append(name)\n        if places[name] is None:\n            loser = victim(alive, ranges)\n            alive.remove(loser)", "        if places[name] is not None:\n            alive.append(name)\n        else:\n            loser = victim(alive + [name], ranges)\n            if loser in alive:\n                alive.remove(loser)"))
a("C", "a set of free registers", "places, alive, slots = {}, [], 0\nfree = list(FREE)\nfor name, (first, last) in sorted(ranges.items(), key=lambda x: x[1][0]):\n    for old in [o for o in alive if ranges[o][1] <= first]:\n        alive.remove(old)\n        free.append(places[old])\n    alive.append(name)\n    if free:\n        free.sort()\n        places[name] = free.pop(0)\n    else:\n        out = victim(alive, ranges)\n        alive.remove(out)\n        if out != name:\n            places[name] = places[out]\n        places[out] = slots\n        slots += 1\nreturn places")

a = _for("registers.py", "rewrite", 47)
a("W", "one scratch register", ("\"r7\" if field == \"b\" else \"r6\"", "\"r6\""))
a("W", "result is not stored", ("after = [(\"PUT\", scratch, place)]", "pass"))
a("W", "result is read before", ("        if field != \"imm\" and isinstance(place, int):", "        if field == 'd' and isinstance(place, int):\n            before.append(('GET', 'r6', place))\n        if field != \"imm\" and isinstance(place, int):"))
a("W", "result in r7", ("\"r7\" if field == \"b\" else \"r6\"", "\"r7\" if field != \"a\" else \"r6\""))
a("W", "PUT before", ("return before + [tuple(words)] + after", "return after + before + [tuple(words)]"))
a("W", "GET after", ("return before + [tuple(words)] + after", "return [tuple(words)] + before + after"))
a("W", "imm is a slot", ("if field != \"imm\" and isinstance(place, int)", "if isinstance(place, int)"))
a("W", "looks up imm as well", ("word if field == \"imm\" else places[word]", "places.get(word, word)"))
a("W", "no list for a label", ("return [ins]", "return ins"))
a("W", "slot 0 is a register", ("isinstance(place, int)", "isinstance(place, int) and place"))
a("C", "field by field", "if ins[0] == 'label':\n    return [ins]\nfields = dict(zip(FIELDS[ins[0]], ins[1:]))\nout, end = [], []\nfor field, scratch in (('b', 'r7'), ('a', 'r6'), ('d', 'r6')):\n    if field not in fields:\n        continue\n    place = places[fields[field]]\n    fields[field] = place\n    if not isinstance(place, str):\n        fields[field] = scratch\n        if field == 'd':\n            end.append(('PUT', scratch, place))\n        else:\n            out.append(('GET', scratch, place))\nreturn out + [(ins[0], *fields.values())] + end")

a = _for("compiler.py", "compile_text", 48)
a("W", "make is ignored", ("make()", "Generator()"))
a("W", "loops forgotten", ("stretch(live_ranges(code), find_loops(code))", "live_ranges(code)"))
a("W", "text and no numbers", ("return assemble(to_text(", "return (to_text("))
a("W", "nothing brought in", ("[new for ins in code for new in rewrite(ins, places)]", "[rewrite(ins, places)[-1] for ins in code]"))
a("W", "no spilled results", ("[new for ins in code for new in rewrite(ins, places)]", "[new for ins in code for new in rewrite(ins, places) if new[0] != 'PUT']"))
a("C", "step by step", "code = translate(text, make())\nranges = stretch(live_ranges(code), find_loops(code))\nplaces = allocate(ranges)\nout = []\nfor ins in code:\n    out += rewrite(ins, places)\nreturn assemble(to_text(out))")

a = _for("gpu.py", "GPU.work", 49)
a("W", "all lanes", ("sorted(self.active)", "range(len(self.lanes))"))
a("W", "counts each lane", ("self.issued += 1", "self.issued += len(self.active)"))
a("W", "worked is the size", ("self.worked += len(self.active)", "self.worked += len(self.lanes)"))
a("W", "worked is not a sum", ("self.worked += len(self.active)", "self.worked = len(self.active)"))
a("W", "from the last to the first", ("sorted(self.active)", "sorted(self.active, reverse=True)"))
a("W", "a memory for each", ("ins, self.memory)", "ins, list(self.memory))"))
a("W", "moves the pc", ("self.issued += 1", "self.issued += 1\n        self.pc += 1"))
a("C", "over all, with if", "for number, lane in enumerate(self.lanes):\n    if number in self.active:\n        lane.do(ins, self.memory)\n        self.worked += 1\nself.issued += 1")

a = _for("gpu.py", "GPU.branch", 50)
a("W", "first lane decides", "return self.pc + 1 if min(self.active) in self.choose(ins.a) else ins.imm")
a("W", "one is enough", ("if yes and yes != self.active:", "if False:"))
a("W", "wrong way", ("self.pc + 1 if yes else ins.imm", "ins.imm if yes else self.pc + 1"))
a("W", "compares with all lanes", ("yes != self.active", "len(yes) != len(self.lanes)"))
a("W", "0 in all is a disagreement", ("if yes and yes != self.active:", "if yes != self.active:"))
a("W", "switches lanes off", ("return self.pc + 1", "self.active = yes or self.active\n        self.pc += 1\n        return self.pc"))
a("C", "three cases", "yes = self.choose(ins.a)\nif not yes:\n    return ins.imm\nif self.active - yes:\n    raise Fault('disagree')\nreturn self.pc + 1")

a = _for("gpu.py", "GPU.split", 51)
a("W", "all others wait", ("self.active - yes)", "set(range(len(self.lanes))) - yes)"))
a("W", "exchanged", ("(self.active, self.active - yes)", "(self.active - yes, self.active)"))
a("W", "remembers the new active", "yes = self.choose(ins.a)\nno = self.active - yes\nself.active = yes\nself.stack.append((self.active, no))\nreturn self.pc + 1 if yes else ins.imm")
a("W", "the wrong ones go on", ("self.active = yes", "self.active = self.active - yes"))
a("W", "never jumps", ("self.pc + 1 if yes else ins.imm", "self.pc + 1"))
a("W", "jumps if one waits", ("self.pc + 1 if yes else ins.imm", "self.pc + 1 if yes == self.stack[-1][0] else ins.imm"))
a("W", "replaces the stack", ("self.stack.append((self.active, self.active - yes))", "self.stack = [(self.active, self.active - yes)]"))
a("W", "stack only if they disagree", ("self.stack.append((self.active, self.active - yes))", "if self.active - yes:\n            self.stack.append((self.active, self.active - yes))"))
a("C", "waiting first", "before = set(self.active)\nyes = self.choose(ins.a)\nwaiting = {lane for lane in before if lane not in yes}\nself.stack.append((before, waiting))\nself.active = before - waiting\nif not self.active:\n    return ins.imm\nreturn self.pc + 1")

a = _for("gpu.py", "GPU.other", 52)
a("W", "takes it from the stack", ("self.stack[-1][1]", "self.stack.pop()[1]"))
a("W", "the bottom of the stack", ("self.stack[-1][1]", "self.stack[0][1]"))
a("W", "everybody", ("self.stack[-1][1]", "self.stack[-1][0]"))
a("W", "adds them", ("self.active = self.stack[-1][1]", "self.active = self.active | self.stack[-1][1]"))
a("W", "never jumps", ("self.pc + 1 if self.active else ins.imm", "self.pc + 1"))
a("W", "wrong way", ("self.pc + 1 if self.active else ins.imm", "ins.imm if self.active else self.pc + 1"))
a("C", "with names", "before, waiting = self.stack[-1]\nself.active = set(waiting)\nif waiting:\n    return self.pc + 1\nreturn ins.imm")

a = _for("gpu.py", "GPU.again", 53)
a("W", "stops when the first is finished", "yes = self.choose(ins.a)\nif yes != self.active:\n    return ins.imm\nreturn self.pc + 1")
a("W", "nobody leaves", ("self.active = self.choose(ins.a)\n        return self.pc + 1 if self.active", "return self.pc + 1 if self.choose(ins.a)"))
a("W", "the wrong ones leave", ("self.active = self.choose(ins.a)", "self.active = self.active - self.choose(ins.a)"))
a("W", "never ends", ("self.pc + 1 if self.active else ins.imm", "self.pc + 1"))
a("W", "takes from the stack", ("self.active = self.choose(ins.a)", "self.active = self.choose(ins.a)\n        self.active or self.stack.pop()"))
a("W", "pushes each time", ("self.active = self.choose(ins.a)", "self.stack.append((self.active, set()))\n        self.active = self.choose(ins.a)"))
a("C", "with &", "self.active = self.active & self.choose(ins.a)\nif len(self.active) == 0:\n    return ins.imm\nreturn self.pc + 1")

a = _for("kernel.py", "GpuGenerator.if_", 54)
a("W", "the old one", "super().if_(condition, then, other)")
a("W", "no JOIN", ("        self.emit(\"JOIN\")", "        pass"))
a("W", "no ELSE", ("        self.emit(\"ELSE\", end)\n", ""))
a("W", "JOIN before the end", "otherwise, end = self.new('L'), self.new('L')\nself.emit('SPLIT', self.expression(condition), otherwise)\nself.statements(then)\nself.emit('label', otherwise)\nself.emit('ELSE', end)\nself.statements(other)\nself.emit('JOIN')\nself.emit('label', end)")
a("W", "SPLIT behind the ELSE", "otherwise, end = self.new('L'), self.new('L')\nself.emit('SPLIT', self.expression(condition), otherwise)\nself.statements(then)\nself.emit('ELSE', end)\nself.emit('label', otherwise)\nself.statements(other)\nself.emit('label', end)\nself.emit('JOIN')")
a("W", "with the old JMP", ("        self.emit(\"label\", otherwise)\n", "        self.emit('JMP', end)\n        self.emit(\"label\", otherwise)\n"))
a("W", "SPLIT to the end", ("self.expression(condition), otherwise)", "self.expression(condition), end)"))
a("W", "parts exchanged", "otherwise, end = self.new('L'), self.new('L')\nself.emit('SPLIT', self.expression(condition), otherwise)\nself.statements(other)\nself.emit('label', otherwise)\nself.emit('ELSE', end)\nself.statements(then)\nself.emit('label', end)\nself.emit('JOIN')")
a("W", "fixed labels", ("self.new(\"L\"), self.new(\"L\")", "'La', 'Lb'"))
a("C", "labels in another order", "end = self.new('L')\nelse_ = self.new('L')\nregister = self.expression(condition)\nself.emit('SPLIT', register, else_)\nself.statements(then)\nself.emit('label', else_)\nself.emit('ELSE', end)\nself.statements(other)\nself.emit('label', end)\nself.emit('JOIN')")

a = _for("kernel.py", "GpuGenerator.while_", 55)
a("W", "the old one", "super().while_(condition, body)")
a("W", "no JOIN", ("        self.emit(\"JOIN\")", "        pass"))
a("W", "ENTER in every round", "top, end = self.new('L'), self.new('L')\nself.emit('label', top)\nself.emit('ENTER')\nself.emit('WHILE', self.expression(condition), end)\nself.statements(body)\nself.emit('JMP', top)\nself.emit('label', end)\nself.emit('JOIN')")
a("W", "no ENTER", ("        self.emit(\"ENTER\")\n", ""))
a("W", "still JZ", ("self.emit(\"WHILE\"", "self.emit(\"JZ\""))
a("W", "JOIN before the end", "top, end = self.new('L'), self.new('L')\nself.emit('ENTER')\nself.emit('label', top)\nself.emit('WHILE', self.expression(condition), end)\nself.statements(body)\nself.emit('JMP', top)\nself.emit('JOIN')\nself.emit('label', end)")
a("W", "condition only once", "top, end = self.new('L'), self.new('L')\nregister = self.expression(condition)\nself.emit('ENTER')\nself.emit('label', top)\nself.emit('WHILE', register, end)\nself.statements(body)\nself.emit('JMP', top)\nself.emit('label', end)\nself.emit('JOIN')")
a("W", "fixed labels", ("self.new(\"L\"), self.new(\"L\")", "'La', 'Lb'"))
a("C", "names later", "self.emit('ENTER')\nback = self.new('L')\nself.emit('label', back)\nregister = self.expression(condition)\nout = self.new('L')\nself.emit('WHILE', register, out)\nself.statements(body)\nself.emit('JMP', back)\nself.emit('label', out)\nself.emit('JOIN')")

a = _for("kernel.py", "launch", 56)
a("W", "all at once", ("range(0, threads, size)", "range(0, min(threads, 1))"))
a("W", "always full groups", ("min(first + size, threads)", "first + size"))
a("W", "last group lost", ("range(0, threads, size)", "range(0, threads - size + 1, size)"))
a("W", "size is 8", "issued = worked = 0\nfor first in range(0, threads, 8):\n    gpu = GPU(words, memory, range(first, min(first + 8, threads)))\n    gpu.run()\n    issued += gpu.issued\n    worked += gpu.worked\nreturn issued, worked")
a("W", "counts of the last group", ("issued += gpu.issued", "issued = gpu.issued"))
a("W", "exchanged", ("return issued, worked", "return worked, issued"))
a("W", "tids from 0 in each group", ("range(first, min(first + size, threads))", "range(min(size, threads - first))"))
a("W", "worked is issued times size", ("worked += gpu.worked", "worked += gpu.issued * size"))
a("C", "list of groups", "tids = list(range(threads))\ngpus = [GPU(words, memory, tids[i:i + size]) for i in range(0, threads, size)]\nfor gpu in gpus:\n    gpu.run()\nreturn sum(g.issued for g in gpus), sum(g.worked for g in gpus)")

# From a reviewer who got these past the checks. They are caught now.
V += [('W', 'decimal number in between', 'bits.py', 'wrap', 1, 'import math\nreturn number - 2 ** 32 * math.floor(number / 2 ** 32 + 0.5)'),
 ('W',
  'sign bit of the word',
  'bits.py',
  'take',
  4,
  'value = (word >> low) % 2 ** bits\nif signed and word >> (low + bits - 1):\n    value -= 2 ** bits\nreturn value'),
 ('W',
  'GPU operations have no fields',
  'bits.py',
  'encode',
  5,
  "word = put(0, CODES[ins.op], *LAYOUT['op'])\n"
  "if CODES[ins.op] > CODES['JZ']:\n"
  '    return word\n'
  'for field in FIELDS[ins.op]:\n'
  '    word = put(word, getattr(ins, field), *LAYOUT[field])\n'
  'return word'),
 ('W',
  'imm only for some operations',
  'bits.py',
  'encode',
  5,
  'word = CODES[ins.op] << 26\n'
  'for field in FIELDS[ins.op]:\n'
  "    if field == 'imm' and ins.op not in ('LI', 'JMP', 'JZ', 'PUT'):\n"
  '        continue\n'
  '    word = put(word, getattr(ins, field), *LAYOUT[field])\n'
  'return word'),
 ('W',
  '-8192 is positive',
  'bits.py',
  'decode',
  6,
  "code = take(word, *LAYOUT['op'])\n"
  'if code >= len(NAMES):\n'
  "    raise Fault('x')\n"
  'parts = {f: take(word, *LAYOUT[f]) for f in FIELDS[NAMES[code]]}\n'
  "if parts.get('imm', 0) > 8192:\n"
  "    parts['imm'] -= 16384\n"
  'return Ins(NAMES[code], **parts)'),
 ('W', 'LT by the sign of the wrapped difference', 'cpu.py', 'alu', 7, ('int(a < b)', 'int(wrap(a - b) < 0)')),
 ('W', 'EQ with is', 'cpu.py', 'alu', 7, ('int(a == b)', 'int(a is b)')),
 ('W',
  'MOD: b taken off also when nothing is left',
  'cpu.py',
  'alu',
  7,
  ('result = a - b * divide(a, b)', 'result = a % b - (b if (a < 0) != (b < 0) else 0)')),
 ('W',
  'MOD: two negative numbers give a positive rest',
  'cpu.py',
  'alu',
  7,
  ('result = a - b * divide(a, b)', 'result = abs(a) % abs(b) * (-1 if a < 0 < b else 1)')),
 ('W',
  'list of operations without DIV and EQ',
  'cpu.py',
  'Thread.compute',
  8,
  ('        else:\n', "        elif ins.op in ('ADD', 'SUB', 'MUL', 'MOD', 'LT'):\n")),
 ('W',
  'a result of 0 is not written',
  'cpu.py',
  'Thread.compute',
  8,
  'r = self.registers\n'
  "if ins.op == 'LI':\n"
  '    value = ins.imm\n'
  "elif ins.op == 'MOV':\n"
  '    value = r[ins.a]\n'
  "elif ins.op == 'TID':\n"
  '    value = self.tid\n'
  'else:\n'
  '    value = alu(ins.op, r[ins.a], r[ins.b])\n'
  'if value:\n'
  '    r[ins.d] = value'),
 ('W', 'address 0 is refused', 'cpu.py', 'Thread.access', 9, ('not 0 <= r[ins.a]', 'not 0 < r[ins.a]')),
 ('W',
  'every slot can be written once',
  'cpu.py',
  'Thread.access',
  9,
  ('self.slots[ins.imm] = r[ins.a]', 'self.slots.setdefault(ins.imm, r[ins.a])')),
 ('W', 'GET takes it away', 'cpu.py', 'Thread.access', 9, ('self.slots[ins.imm]\n', 'self.slots.pop(ins.imm)\n')),
 ('W',
  'counts a step',
  'cpu.py',
  'CPU.fetch',
  10,
  "if not 0 <= self.pc < len(self.words):\n    raise Fault('x')\nself.steps += 1\nreturn decode(self.words[self.pc])"),
 ('W',
  'a jump to 0 is no jump',
  'cpu.py',
  'CPU.next_pc',
  11,
  "target = None\nif ins.op == 'JMP' or ins.op == 'JZ' and self.thread.registers[ins.a] == 0:\n    target = ins.imm\nreturn target or self.pc + 1"),
 ('W',
  'pc stays at HALT',
  'cpu.py',
  'CPU.step',
  12,
  'ins = self.fetch()\n'
  'self.steps += 1\n'
  "if ins.op == 'HALT':\n"
  '    self.halted = True\n'
  '    return\n'
  "if ins.op not in ('JMP', 'JZ'):\n"
  '    self.thread.do(ins, self.memory)\n'
  'self.pc = self.next_pc(ins)'),
 ('W', 'JMP goes to do', 'cpu.py', 'CPU.step', 12, ('not in ("JMP", "JZ")', 'not in ("JZ",)')),
 ('W',
  'quiet end when the pc leaves the program',
  'cpu.py',
  'CPU.run',
  13,
  ('while not self.halted:', 'while not self.halted and 0 <= self.pc < len(self.words):')),
 ('W',
  'a Fault of a step ends quietly',
  'cpu.py',
  'CPU.run',
  13,
  "while not self.halted:\n    if self.steps >= most:\n        raise Fault('x')\n    try:\n        self.step()\n    except Fault:\n        return"),
 ('W', 'from the last thread to the first', 'cpu.py', 'run_threads', 14, ('range(threads)', 'reversed(range(threads))')),
 ('W',
  'one step of each in turn',
  'cpu.py',
  'run_threads',
  14,
  'cpus = [CPU(words, memory, t) for t in range(threads)]\n'
  'while any(not c.halted for c in cpus):\n'
  '    for c in cpus:\n'
  '        if not c.halted:\n'
  '            c.step()\n'
  'return sum(c.steps for c in cpus)'),
 ('W', 'only small words and numbers', 'assembler.py', 'split_line', 15, "import re\nreturn re.findall(r'-?\\w+:?', text.split('#')[0])"),
 ('W',
  'single words are labels unless HALT',
  'assembler.py',
  'find_labels',
  16,
  'labels, number = {}, 0\n'
  'for parts in lines:\n'
  "    if len(parts) == 1 and parts[0] != 'HALT':\n"
  '        labels[parts[0][:-1]] = number\n'
  '    elif parts:\n'
  '        number += 1\n'
  'return labels'),
 ('W',
  'r12 is register 12: digits looked up in a text',
  'assembler.py',
  'operand',
  17,
  "if field != 'imm':\n"
  "    if text[0] == 'r' and text[1:] and text[1:] in '01234567':\n"
  '        return int(text[1:])\n'
  "    raise CompileError(line, 'x')\n"
  'if text in labels:\n'
  '    return labels[text]\n'
  'try:\n'
  '    number = int(text)\n'
  'except ValueError:\n'
  "    raise CompileError(line, 'x') from None\n"
  'if not SMALLEST <= number <= LARGEST:\n'
  "    raise CompileError(line, 'x')\n"
  'return number'),
 ('W',
  'r15 is register 1: only the second letter counts',
  'assembler.py',
  'operand',
  17,
  "if field != 'imm':\n"
  "    if text[0] == 'r' and text[1:2].isdigit() and int(text[1]) < REGISTERS:\n"
  '        return int(text[1])\n'
  "    raise CompileError(line, 'x')\n"
  'if text in labels:\n'
  '    return labels[text]\n'
  'try:\n'
  '    number = int(text)\n'
  'except ValueError:\n'
  "    raise CompileError(line, 'x') from None\n"
  'if not SMALLEST <= number <= LARGEST:\n'
  "    raise CompileError(line, 'x')\n"
  'return number'),
 ('W',
  'r-1 is a register',
  'assembler.py',
  'operand',
  17,
  "if field != 'imm':\n"
  '    try:\n'
  "        if text[0] == 'r' and int(text[1:]) < REGISTERS:\n"
  '            return int(text[1:])\n'
  '    except ValueError:\n'
  '        pass\n'
  "    raise CompileError(line, 'x')\n"
  'if text in labels:\n'
  '    return labels[text]\n'
  'try:\n'
  '    number = int(text)\n'
  'except ValueError:\n'
  "    raise CompileError(line, 'x') from None\n"
  'if not SMALLEST <= number <= LARGEST:\n'
  "    raise CompileError(line, 'x')\n"
  'return number'),
 ('W',
  'unknown label is 0',
  'assembler.py',
  'build',
  18,
  ('operand(t, f, labels, line)', "operand(t, f, labels, line) if f != 'imm' or t in labels or t.lstrip('-').isdigit() else 0")),
 ('W', 'blank lines at the start are not counted', 'assembler.py', 'assemble', 19, ('text.split("\\n")', 'text.strip().split("\\n")')),
 ('W',
  'only small letters',
  'lexer.py',
  'next_token',
  21,
  'import re\n'
  "m = re.compile('[a-z_][a-z0-9_]*|[0-9]+(?![a-z0-9_])').match(text, at)\n"
  'if m:\n'
  '    w = m.group()\n'
  "    return 'number' if w.isdigit() else 'key' if w in KEYWORDS else 'name', w, line\n"
  'for s in SYMBOLS:\n'
  '    if text.startswith(s, at):\n'
  "        return 'symbol', s, line\n"
  "raise CompileError(line, 'x')"),
 ('W',
  'the error is always in line 1',
  'parse.py',
  'Parser.primary',
  23,
  ('        self.expect("(")\n', "        if self.peek() != '(':\n            raise CompileError(1, 'what is this?')\n        self.next()\n")),
 ('W',
  'empty ( ) is 0',
  'parse.py',
  'Parser.primary',
  23,
  ('        inside = self.expression()\n',
   "        if self.peek() == ')':\n            self.next()\n            return 'num', 0\n        inside = self.expression()\n")),
 ('W',
  'plus too',
  'parse.py',
  'Parser.unary',
  24,
  ('if self.peek() == "-":', 'if self.peek() == \'+\':\n            self.next()\n            return self.unary()\n        if self.peek() == "-":')),
 ('W',
  '== only once',
  'parse.py',
  'Parser.binary',
  25,
  ('while self.peek() in LEVELS[level]:',
   'while self.peek() in LEVELS[level]:\n            if level == 0 and left[0] in LEVELS[0]:\n                break')),
 ('W',
  '% binds less than *',
  'parse.py',
  'Parser.binary',
  25,
  "L = (('==', '!='), ('<', '>', '<=', '>='), ('+', '-'), ('%',), ('*', '/'))\n"
  'def go(i):\n'
  '    if i == 5:\n'
  '        return self.unary()\n'
  '    left = go(i + 1)\n'
  '    while self.peek() in L[i]:\n'
  '        op = self.next()\n'
  '        left = op, left, go(i + 1)\n'
  '    return left\n'
  'return go(level)'),
 ('W',
  '(x) = 1; is fine',
  'parse.py',
  'Parser.assignment',
  26,
  'left = self.primary()\n'
  "if left[0] not in ('var', 'mem'):\n"
  "    raise self.error('x')\n"
  "self.expect('=')\n"
  'value = self.expression()\n'
  "self.expect(';')\n"
  "return {'var': 'set', 'mem': 'store'}[left[0]], left[1], value"),
 ('W',
  'more than one ; is fine',
  'parse.py',
  'Parser.assignment',
  26,
  ('        self.expect(";")\n', '        self.expect(";")\n        while self.peek() == \';\':\n            self.next()\n')),
 ('W',
  'x = y = 1;',
  'parse.py',
  'Parser.assignment',
  26,
  ('value = self.expression()',
   "value = self.expression()\n        while self.peek() == '=':\n            self.next()\n            value = self.expression()")),
 ('W', 'assignments only', 'parse.py', 'Parser.block', 27, ('self.statement()', 'self.assignment()')),
 ('W',
  'if (x) < 2 { }: the ( ) need not hold all',
  'parse.py',
  'Parser.if_',
  28,
  "self.expect('if')\n"
  "if self.peek() != '(':\n"
  "    raise self.error('(')\n"
  'condition = self.expression()\n'
  'then, other = self.block(), []\n'
  "if self.peek() == 'else':\n"
  '    self.next()\n'
  "    other = [self.if_()] if self.peek() == 'if' else self.block()\n"
  "return 'if', condition, then, other"),
 ('W',
  'only one else if',
  'parse.py',
  'Parser.if_',
  28,
  'def head():\n'
  "    self.expect('if')\n"
  "    self.expect('(')\n"
  '    c = self.expression()\n'
  "    self.expect(')')\n"
  '    return c, self.block()\n'
  'condition, then = head()\n'
  'other = []\n'
  "if self.peek() == 'else':\n"
  '    self.next()\n'
  "    if self.peek() == 'if':\n"
  '        c, t = head()\n'
  '        last = []\n'
  "        if self.peek() == 'else':\n"
  '            self.next()\n'
  '            last = self.block()\n'
  "        other = [('if', c, t, last)]\n"
  '    else:\n'
  '        other = self.block()\n'
  "return 'if', condition, then, other"),
 ('W',
  'else while is fine',
  'parse.py',
  'Parser.if_',
  28,
  ('[self.if_()] if self.peek() == "if" else', '[self.statement()] if self.kind() == "key" else')),
 ('W',
  'while (x) < 2 { }: the ( ) need not hold all',
  'parse.py',
  'Parser.while_',
  29,
  "self.expect('while')\nif self.peek() != '(':\n    raise self.error('(')\ncondition = self.expression()\nreturn 'while', condition, self.block()"),
 ('W', 'strips the text', 'parse.py', 'parse', 30, ('Parser(text)', 'Parser(text.strip())')),
 ('W',
  'a <= b is a < b + 1: wrong for the largest number',
  'tree.py',
  'lower',
  31,
  ('return "==", ("<", parts[1], parts[0]), ("num", 0)', "return '<', parts[0], ('+', parts[1], ('num', 1))")),
 ('W',
  'a >= b is b < a + 1: wrong for the largest number',
  'tree.py',
  'lower',
  31,
  ('return "==", ("<", *parts), ("num", 0)', "return '<', parts[1], ('+', parts[0], ('num', 1))")),
 ('W',
  'a != b is 0 < (a - b) * (a - b)',
  'tree.py',
  'lower',
  31,
  ('return "==", ("==", *parts), ("num", 0)', "return '<', ('num', 0), ('*', ('-', *parts), ('-', *parts))")),
 ('W',
  'anything * 0 is 0, also a division by 0',
  'tree.py',
  'fold',
  32,
  ('    return kind, *parts', "    if kind == '*' and ('num', 0) in parts:\n        return 'num', 0\n    return kind, *parts")),
 ('W',
  'remembers a number that it has already',
  'codegen.py',
  'Generator.constant',
  33,
  ('        if SMALLEST <= number <= LARGEST:\n',
   "        known = self.__dict__.setdefault('known', {})\n"
   '        if number in known:\n'
   '            return known[number]\n'
   '        if SMALLEST <= number <= LARGEST:\n'
   "            known[number] = f'%{self.used + 1}'\n")),
 ('W',
  'one TID for the whole program',
  'codegen.py',
  'Generator.expression',
  34,
  ('        parts = [',
   "        if node[0] == 'tid' and hasattr(self, 'mine'):\n"
   '            return self.mine\n'
   "        if node[0] == 'tid':\n"
   "            self.mine = f'%{self.used + 1}'\n"
   '        parts = [')),
 ('W',
  'remembers trees, really',
  'codegen.py',
  'Generator.expression',
  34,
  "if node[0] == 'num':\n"
  '    return self.constant(node[1])\n'
  "if node[0] == 'var':\n"
  '    return node[1]\n'
  "done = self.__dict__.setdefault('done', {})\n"
  'if node not in done:\n'
  '    parts = [self.expression(part) for part in node[1:]]\n'
  '    done[node] = self.new()\n'
  "    self.emit({'tid': 'TID', 'mem': 'LD', **OPS}[node[0]], done[node], *parts)\n"
  'return done[node]'),
 ('W',
  'a number goes into the variable with LI, large or not',
  'codegen.py',
  'Generator.assignment',
  35,
  ('        if kind == "set":\n',
   '        if kind == \'set\' and value[0] == \'num\':\n            self.emit(\'LI\', target, value[1])\n        elif kind == "set":\n')),
 ('W',
  'else is a second if: the condition is worked out again',
  'codegen.py',
  'Generator.if_',
  36,
  "for test, part in ((condition, then), (('==', condition, ('num', 0)), other)):\n"
  "    end = self.new('L')\n"
  "    self.emit('JZ', self.expression(test), end)\n"
  '    self.statements(part)\n'
  "    self.emit('label', end)"),
 ('W',
  'condition gone when both parts are empty',
  'codegen.py',
  'Generator.if_',
  36,
  ('        otherwise, end', '        if not then and not other:\n            return\n        otherwise, end')),
 ('W',
  'body empty: nothing',
  'codegen.py',
  'Generator.while_',
  37,
  ('        top, end', '        if not body:\n            return\n        top, end')),
 ('C',
  'zeros only for names that are read',
  'codegen.py',
  'generate',
  38,
  'read = [w for w in str(program).split("\'var\', \'")[1:]]\n'
  'read = {w.split("\'")[0] for w in read}\n'
  'for name in variables(program):\n'
  '    if name in read:\n'
  "        generator.emit('LI', name, 0)\n"
  'generator.statements(program)\n'
  "generator.emit('HALT')\n"
  'return generator.code'),
 ('W',
  'crashes on TID before the MOV',
  'codegen.py',
  'drop_moves',
  39,
  'short = []\n'
  'for ins in code:\n'
  "    if ins[0] == 'MOV' and ins[2][0] == '%':\n"
  '        old = short.pop()\n'
  '        short.append((old[0], ins[1], old[2]) if len(old) < 4 else (old[0], ins[1], old[2], old[3]))\n'
  '    else:\n'
  '        short.append(ins)\n'
  'return short'),
 ('W',
  'ELSE and WHILE: the label is a register',
  'registers.py',
  'names_in',
  40,
  'op, *words = ins\n'
  "if op in ('label', 'JMP', 'HALT'):\n"
  '    return []\n'
  "if op in ('JZ', 'SPLIT'):\n"
  '    return words[:1]\n'
  'return [w for w in words if isinstance(w, str)]'),
 ('W',
  'GPU operations unknown',
  'registers.py',
  'names_in',
  40,
  ('if ins[0] == "label":', "if ins[0] in ('label', 'WHILE', 'ELSE', 'JOIN', 'ENTER'):")),
 ('W',
  'a label at place 0 is not seen',
  'registers.py',
  'find_loops',
  42,
  'labels, loops = {}, []\n'
  'for at, ins in enumerate(code):\n'
  "    if ins[0] == 'label':\n"
  '        labels[ins[1]] = at\n'
  "    elif ins[0] == 'JMP' and labels.get(ins[1]):\n"
  '        loops.append((labels[ins[1]], at))\n'
  'return loops'),
 ('W', 'last by end, then the first letter', 'registers.py', 'victim', 44, "return max(names, key=lambda n: (n[0] != '%', ranges[n][1]))"),
 ('W',
  'removes from the list while it goes through it',
  'registers.py',
  'allocate',
  46,
  'places, alive, slots = {}, [], 0\n'
  'for name in sorted(ranges, key=lambda n: ranges[n][0]):\n'
  '    for o in alive:\n'
  '        if ranges[o][1] <= ranges[name][0]:\n'
  '            alive.remove(o)\n'
  '    taken = [places[o] for o in alive]\n'
  '    free = [r for r in FREE if r not in taken]\n'
  '    alive.append(name)\n'
  '    if not free:\n'
  '        loser = victim(alive, ranges)\n'
  '        alive.remove(loser)\n'
  '        free = [places.get(loser)]\n'
  '        places[loser] = slots\n'
  '        slots += 1\n'
  '    if name in alive:\n'
  '        places[name] = free[0]\n'
  'return places'),
 ('W',
  'only one name is finished at a time',
  'registers.py',
  'allocate',
  46,
  'places, alive, slots = {}, [], 0\n'
  'for name in sorted(ranges, key=lambda n: ranges[n][0]):\n'
  '    for o in alive:\n'
  '        if ranges[o][1] <= ranges[name][0]:\n'
  '            alive.remove(o)\n'
  '            break\n'
  '    taken = [places[o] for o in alive]\n'
  '    free = [r for r in FREE if r not in taken]\n'
  '    alive.append(name)\n'
  '    if not free:\n'
  '        loser = victim(alive, ranges)\n'
  '        alive.remove(loser)\n'
  '        free = [places.get(loser)]\n'
  '        places[loser] = slots\n'
  '        slots += 1\n'
  '    if name in alive:\n'
  '        places[name] = free[0]\n'
  'return places'),
 ('W', 'only two slots', 'registers.py', 'allocate', 46, ('slots += 1', 'slots = (slots + 1) % 2')),
 ('W', 'only the first loop', 'compiler.py', 'compile_text', 48, ('find_loops(code)', 'find_loops(code)[:1]')),
 ('W', 'order of the set, not of the numbers', 'gpu.py', 'GPU.work', 49, ('sorted(self.active)', 'self.active')),
 ('W',
  'sum of the values',
  'gpu.py',
  'GPU.branch',
  50,
  'v = [self.lanes[l].registers[ins.a] for l in self.active]\n'
  'if 0 in v and any(v):\n'
  "    raise Fault('x')\n"
  'return self.pc + 1 if sum(v) else ins.imm'),
 ('W', 'changes the set that ENTER remembers', 'gpu.py', 'GPU.again', 53, ('self.active = self.choose(ins.a)', 'self.active &= self.choose(ins.a)')),
 ('W',
  'takes lanes out one by one, from the remembered set',
  'gpu.py',
  'GPU.again',
  53,
  'for lane in list(self.active):\n'
  '    if self.lanes[lane].registers[ins.a] == 0:\n'
  '        self.active.remove(lane)\n'
  'return self.pc + 1 if self.active else ins.imm'),
 ('W',
  'else runs as a second if',
  'kernel.py',
  'GpuGenerator.if_',
  54,
  "self.emit('SPLIT', self.expression(condition), a := self.new('L'))\n"
  'self.statements(then)\n'
  "self.emit('label', a)\n"
  "self.emit('JOIN')\n"
  "self.emit('SPLIT', self.expression(('==', condition, ('num', 0))), b := self.new('L'))\n"
  'self.statements(other)\n'
  "self.emit('label', b)\n"
  "self.emit('JOIN')"),
 ('W',
  'condition gone when both parts are empty',
  'kernel.py',
  'GpuGenerator.if_',
  54,
  ('        otherwise, end', '        if not then and not other:\n            return\n        otherwise, end')),
 ('W',
  'body empty: nothing',
  'kernel.py',
  'GpuGenerator.while_',
  55,
  ('        top, end', '        if not body:\n            return\n        top, end')),
 ('W', 'groups from the last to the first', 'kernel.py', 'launch', 56, ('range(0, threads, size)', 'reversed(range(0, threads, size))')),
 ('W',
  'at most two full groups are different',
  'kernel.py',
  'launch',
  56,
  ('range(first, min(first + size, threads))', 'sorted(range(first, min(first + size, threads)), reverse=True)')),
 ('W',
  'a copy of the start for each group',
  'kernel.py',
  'launch',
  56,
  'issued = worked = 0\n'
  'start = list(memory)\n'
  'for first in range(0, threads, size):\n'
  '    own = list(start)\n'
  '    gpu = GPU(words, own, range(first, min(first + size, threads)))\n'
  '    gpu.run()\n'
  '    for i, (x, y) in enumerate(zip(start, own)):\n'
  '        if x != y:\n'
  '            memory[i] = y\n'
  '    issued += gpu.issued\n'
  '    worked += gpu.worked\n'
  'return issued, worked')]
