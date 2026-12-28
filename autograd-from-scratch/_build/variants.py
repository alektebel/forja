"""Functions written another way: (kind, description, file, target, stage, change).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
A change is a new body, or a pair (text in the function, new text).
"""

V = []


def _for(file, target, stage):
    def add(kind, about, *change):
        V.append((kind, about, file, target, stage, change if len(change) == 2 else change[0]))
    return add


a = _for("slope.py", "slope", 1)
a("W", "only the right side", "return (f(x + step) - f(x)) / step")
a("W", "one step in place of two", ("(2 * step)", "step"))
a("W", "divided by 2, times step", ("/ (2 * step)", "/ 2 * step"))
a("W", "own step", ("(f(x + step) - f(x - step)) / (2 * step)", "(f(x + 1e-6) - f(x - 1e-6)) / 2e-6"))
a("W", "turned around", ("f(x + step) - f(x - step)", "f(x - step) - f(x + step)"))
a("W", "not divided", (" / (2 * step)", ""))
a("C", "with places", "left, right = x - step, x + step\nreturn (f(right) - f(left)) / (right - left)")
a = _for("slope.py", "slopes", 2)
a("W", "all move together", ("xs[:i] + [x] + xs[i + 1:]", "[x + d - xs[i] for d in xs]"))
a("W", "the others become 0", ("xs[:i] + [x] + xs[i + 1:]", "[0] * i + [x] + [0] * (len(xs) - i - 1)"))
a("W", "only the one number", ("xs[:i] + [x] + xs[i + 1:]", "[x]"))
a("W", "the last one is left out", ("range(len(xs))", "range(len(xs) - 1)"))
a("W", "the list stays changed", "found = []\nfor i in range(len(xs)):\n    old = xs[i]\n    xs[i] = old + 1e-5\n    up = f(xs)\n    xs[i] = old - 1e-5\n    found.append((up - f(xs)) / 2e-5)\nreturn found")
a("W", "one longer", ("xs[i + 1:]", "xs[i:]"))
a("W", "a tuple for f", ("f(xs[:i] + [x] + xs[i + 1:])", "f(tuple(xs[:i] + [x] + xs[i + 1:]))"))
a("C", "with a copy", "found = []\nfor i, old in enumerate(xs):\n    def g(x):\n        moved = list(xs)\n        moved[i] = x\n        return f(moved)\n    found.append(slope(g, old))\nreturn found")

a = _for("value.py", "Value.__add__", 3)
a("W", "forgets its inputs", ("[(self, 1.0), (other, 1.0)]", "[]"))
a("W", "slopes of a product", ("(self, 1.0), (other, 1.0)", "(self, other.data), (other, self.data)"))
a("W", "plain numbers do not work", ("other = value(other)\n", "pass\n"))
a("W", "changes self", "other = value(other)\nself.data += other.data\nreturn Value(self.data, [(self, 1.0), (other, 1.0)])")
a("W", "copies as inputs", ("(self, 1.0), (other, 1.0)", "(Value(self.data), 1.0), (Value(other.data), 1.0)"))
a("W", "only self", ("(self, 1.0), (other, 1.0)", "(self, 1.0)"))
a("C", "with whole numbers and a tuple", "b = value(other)\nreturn Value(b.data + self.data, ((self, 1), (b, 1)))")
a = _for("value.py", "Value.__mul__", 4)
a("W", "slopes exchanged", ("(self, other.data), (other, self.data)", "(self, self.data), (other, other.data)"))
a("W", "slopes of a sum", ("(self, other.data), (other, self.data)", "(self, 1.0), (other, 1.0)"))
a("W", "slopes are Values", ("(self, other.data), (other, self.data)", "(self, other), (other, self)"))
a("W", "plain numbers do not work", ("other = value(other)\n", "pass\n"))
a("W", "one slope with both", ("(self, other.data)", "(self, self.data * other.data)"))
a("C", "with names", "b = value(other)\nx, y = self.data, b.data\nreturn Value(x * y, ((self, y), (b, x)))")
a = _for("value.py", "Value.__pow__", 5)
a("W", "n is not lowered", ("** (n - 1))", "** n)"))
a("W", "without the factor", ("n * self.data ** (n - 1)", "self.data ** (n - 1)"))
a("W", "lowered factor", ("n * self.data", "(n - 1) * self.data"))
a("W", "n as an input", ("[(self,", "[(value(n), 0.0), (self,"))
a("W", "only squares", ("n * self.data ** (n - 1)", "2 * self.data"))
a("W", "without the size of the sign", ("n * self.data", "abs(n) * self.data"))
a("C", "with pow", "slope = n * pow(self.data, n - 1)\nreturn Value(pow(self.data, n), ((self, slope),))")
a = _for("value.py", "Value.tanh", 6)
a("W", "slope from the input", ("1 - result * result", "1 - self.data ** 2"))
a("W", "slope 1 - result", ("1 - result * result", "1 - result"))
a("W", "1 + result squared", ("1 - result * result", "1 + result * result"))
a("W", "slope 1", ("1 - result * result", "1.0"))
a("W", "no inputs", (", [(self, 1 - result * result)]", ""))
a("W", "another formula, too large", "from math import cosh\nreturn Value(tanh(self.data), [(self, 1 / cosh(self.data) ** 2)])")
a = _for("value.py", "order", 7)
a("W", "calls itself", "done, seen = [], set()\ndef visit(node):\n    if id(node) not in seen:\n        seen.add(id(node))\n        for other, _ in node.inputs:\n            visit(other)\n        done.append(node)\nvisit(end)\nreturn done")
a("W", "nothing remembered", "done, stack = [], [(end, False)]\nwhile stack:\n    node, ready = stack.pop()\n    if ready:\n        done.append(node)\n    else:\n        stack.append((node, True))\n        stack.extend((o, False) for o, _ in node.inputs)\nreturn done")
a("W", "in order of discovery, turned around", "done, seen, stack = [], set(), [end]\nwhile stack:\n    node = stack.pop()\n    if id(node) not in seen:\n        seen.add(id(node))\n        done.append(node)\n        stack.extend(o for o, _ in node.inputs)\nreturn done[::-1]")
a("W", "row by row, turned around", "done, seen, row = [], {id(end)}, [end]\nwhile row:\n    done += row\n    after = []\n    for node in row:\n        for o, _ in node.inputs:\n            if id(o) not in seen:\n                seen.add(id(o))\n                after.append(o)\n    row = after\nreturn done[::-1]")
a("W", "equal numbers are the same", "done, seen, stack = [], set(), [(end, False)]\nwhile stack:\n    node, ready = stack.pop()\n    if ready:\n        done.append(node)\n    elif node.data not in seen:\n        seen.add(node.data)\n        stack.append((node, True))\n        stack.extend((o, False) for o, _ in node.inputs)\nreturn done")
a("W", "the end first", ("return done", "return done[::-1]"))
a("W", "without the end", ("return done", "return done[:-1]"))
a("W", "sets of all twos", "done, stack = [], [(end, False)]\nwhile stack:\n    node, ready = stack.pop()\n    if ready:\n        if not any(node is d for d in done):\n            done.append(node)\n    else:\n        stack.append((node, True))\n        stack.extend((o, False) for o, _ in node.inputs)\nreturn done")
a("C", "counts who still waits", "waits, seen, stack = {}, {id(end): end}, [end]\nwhile stack:\n    node = stack.pop()\n    for o, _ in node.inputs:\n        waits[id(o)] = waits.get(id(o), 0) + 1\n        if id(o) not in seen:\n            seen[id(o)] = o\n            stack.append(o)\nout, ready = [], [end]\nwhile ready:\n    node = ready.pop()\n    out.append(node)\n    for o, _ in node.inputs:\n        waits[id(o)] -= 1\n        if waits[id(o)] == 0:\n            ready.append(o)\nreturn out[::-1]")
a("C", "with iterators", "done, seen, stack = [], {id(end)}, [(end, iter(end.inputs))]\nwhile stack:\n    node, rest = stack[-1]\n    for o, _ in rest:\n        if id(o) not in seen:\n            seen.add(id(o))\n            stack.append((o, iter(o.inputs)))\n            break\n    else:\n        stack.pop()\n        done.append(node)\nreturn done")
a = _for("value.py", "backward", 8)
a("W", "one part is lost", ("other.grad +=", "other.grad ="))
a("W", "not cleared", ("node.grad = 0.0", "pass"))
a("W", "the end begins with 0", ("end.grad = 1.0", "end.grad = 0.0"))
a("W", "the end begins with its number", ("end.grad = 1.0", "end.grad = end.data"))
a("W", "forward", ("reversed(nodes)", "nodes"))
a("W", "without its own grad", ("slope * node.grad", "slope"))
a("W", "the first input only", ("in node.inputs:", "in node.inputs[:1]:"))
a("W", "added, not multiplied", ("slope * node.grad", "slope + node.grad"))
a("W", "walks each way for itself", "for node in order(end):\n    node.grad = 0.0\ndef walk(node, grad):\n    node.grad += grad\n    for other, slope in node.inputs:\n        walk(other, slope * node.grad)\nwalk(end, 1.0)")
a("C", "with a while loop", "nodes = order(end)\nfor n in nodes:\n    n.grad = float(n is end)\nwhile nodes:\n    n = nodes.pop()\n    for other, slope in n.inputs:\n        other.grad = other.grad + n.grad * slope")
a = _for("value.py", "largest_gap", 9)
a("W", "signs stay", ("abs(a.grad - b)", "(a.grad - b)"))
a("W", "signs stay, other way", ("abs(a.grad - b)", "(b - a.grad)"))
a("W", "the smallest", ("return max(", "return min("))
a("W", "the sum", ("return max(", "return sum("))
a("W", "only the first", ("zip(inputs, tried))", "zip(inputs[:1], tried))"))
a("W", "always 0", "return 0.0")
a("W", "backward forgotten", ("backward(f(inputs))", "f(inputs)"))
a("W", "compared with itself", "inputs = [Value(x) for x in xs]\nbackward(f(inputs))\nreturn max(abs(a.grad - a.grad) for a in inputs)")
a("C", "with a loop", "found = [Value(x) for x in xs]\nbackward(f(found))\ndef plain(numbers):\n    return f(list(map(Value, numbers))).data\nworst = 0.0\nfor v, s in zip(found, slopes(plain, xs)):\n    worst = max(worst, abs(s - v.grad))\nreturn worst")

a = _for("net.py", "neuron", 10)
a("W", "the last weight forgotten", ("total = weights[-1]", "total = Value(0)"))
a("W", "not bent", ("return total.tanh()", "return total"))
a("W", "the first weight is the extra one", "total = weights[0]\nfor weight, x in zip(weights[1:], xs):\n    total = total + weight * x\nreturn total.tanh()")
a("W", "with data", ("weight * x", "weight.data * x"))
a("W", "each part is bent", "total = weights[-1].tanh()\nfor w, x in zip(weights, xs):\n    total = total + (w * x).tanh()\nreturn total")
a("W", "the last weight twice", "return sum((w * x for w, x in zip(weights, list(xs) + [1])), weights[-1]).tanh()")
a("C", "with an input of 1", "return sum((w * x for w, x in zip(weights, [*xs, 1])), Value(0)).tanh()")
a = _for("net.py", "network", 11)
a("W", "every layer gets the first inputs", "for layer in layers:\n    out = [neuron(w, xs) for w in layer]\nreturn out")
a("W", "only the first layer", "return [neuron(w, xs) for w in layers[0]]")
a("W", "one number", ("return xs", "return xs[0]"))
a("W", "layers from the end", ("in layers:", "in layers[::-1]:"))
a("W", "one after the other inside a layer", "for layer in layers:\n    out = []\n    for w in layer:\n        out.append(neuron(w, list(xs) + out))\n    xs = out\nreturn xs")
a("W", "plain numbers between layers", ("neuron(weights, xs) for", "Value(neuron(weights, xs).data) for"))
a("W", "all answers", "every = []\nfor layer in layers:\n    xs = [neuron(w, xs) for w in layer]\n    every += xs\nreturn every")
a("C", "calls itself", "if not layers:\n    return xs\nreturn network(layers[1:], [neuron(w, xs) for w in layers[0]])")
a = _for("net.py", "error", 12)
a("W", "not divided", (" / len(parts)", ""))
a("W", "not squared", (") ** 2", ") ** 1"))
a("W", "without a sign", ("(network(layers, xs)[0] - wanted) ** 2", "((network(layers, xs)[0] - wanted) ** 2) ** 0.5"))
a("W", "plain numbers", ("network(layers, xs)[0] - wanted", "network(layers, xs)[0].data - wanted"))
a("W", "only the last point", ("in points]", "in points[-1:]]"))
a("W", "divided by 2 as well", ("/ len(parts)", "/ (2 * len(parts))"))
a("W", "square of the average", "d = [network(layers, xs)[0] - wanted for xs, wanted in points]\nreturn (sum(d) / len(d)) ** 2")
a("C", "with a product", "total = Value(0)\nfor xs, wanted in points:\n    (answer,) = network(layers, xs)\n    total = total + (wanted - answer) * (wanted - answer)\nreturn total * (1 / len(points))")
a = _for("net.py", "step", 13)
a("W", "uphill", ("-= rate", "+= rate"))
a("W", "without the rate", ("rate * weight.grad", "weight.grad"))
a("W", "the error after", ("return now.data", "return error(layers, points).data"))
a("W", "a Value", ("return now.data", "return now"))
a("W", "new Values", ("            for weight in weights:\n                weight.data -= rate * weight.grad", "            weights[:] = [Value(w.data - rate * w.grad) for w in weights]"))
a("W", "only the last layer", ("for layer in layers:", "for layer in layers[-1:]:"))
a("W", "the extra weight does not move", ("in weights:\n", "in weights[:-1]:\n"))
a("W", "only the sign", ("rate * weight.grad", "rate * (1 if weight.grad > 0 else -1)"))
a("W", "backward forgotten", ("backward(now)", "pass"))
a("W", "one point after the other", "first = error(layers, points).data\nfor p in points:\n    backward(error(layers, [p]))\n    for layer in layers:\n        for weights in layer:\n            for w in weights:\n                w.data -= rate * w.grad / len(points)\nreturn first")
a("C", "with a list", "e = error(layers, points)\nbackward(e)\nfor w in [w for layer in layers for weights in layer for w in weights]:\n    w.data = w.data - w.grad * rate\nreturn e.data")

a = _for("tensor.py", "shrink", 14)
a("W", "only the front", "while grad.ndim > len(shape):\n    grad = grad.sum(0)\nreturn grad")
a("W", "only the ones", "for axis, size in enumerate(shape):\n    if size == 1:\n        grad = grad.sum(axis, keepdims=True)\nreturn grad")
a("W", "axes disappear", ("grad.sum(axis, keepdims=True)", "grad.sum(axis)"))
a("W", "from the back", ("grad.sum(0)", "grad.sum(-1)"))
a("W", "only one axis in front", ("while grad", "if grad"))
a("W", "the average", ("grad.sum(axis, keepdims=True)", "grad.mean(axis, keepdims=True)"))
a("W", "reshape", "return grad.reshape(shape) if grad.size == int(np.prod(shape)) else np.full(shape, grad.sum())")
a("W", "takes one", ("grad = grad.sum(0)", "grad = grad[0]"))
a("C", "all at once", "front = grad.ndim - len(shape)\naxes = tuple(range(front)) + tuple(front + i for i, n in enumerate(shape) if n == 1)\nreturn grad.sum(axes, keepdims=True).reshape(shape)")
a = _for("tensor.py", "Tensor.__add__", 15)
a("W", "self not shrunk", ("shrink(grad, self.shape)", "grad"))
a("W", "other not shrunk", ("shrink(grad, other.shape)", "grad"))
a("W", "shapes exchanged", ("(shrink(grad, self.shape), shrink(grad, other.shape))", "(shrink(grad, other.shape), shrink(grad, self.shape))"))
a("W", "no inputs", ("(self, other),", "(),"))
a("W", "no back", ("lambda grad: (shrink(grad, self.shape), shrink(grad, other.shape))", "None"))
a("W", "ones in place of grad", ("shrink(grad, self.shape), shrink(grad, other.shape)", "shrink(np.ones_like(grad), self.shape), shrink(np.ones_like(grad), other.shape)"))
a("W", "plain numbers do not work", ("other = tensor(other)\n", "pass\n"))
a("C", "with def", "b = tensor(other)\ndef back(g):\n    return [shrink(g, x.shape) for x in (self, b)]\nreturn Tensor(self.data + b.data, [self, b], back)")
a = _for("tensor.py", "Tensor.backward", 16)
a("W", "one part is lost", ("other.grad = other.grad + grad", "other.grad = grad"))
a("W", "changes shared arrays", "nodes = order(self)\nfor node in nodes:\n    node.grad = None\nself.grad = np.ones(self.shape)\nfor node in reversed(nodes):\n    if node.back:\n        for other, grad in zip(node.inputs, node.back(node.grad)):\n            if other.grad is None:\n                other.grad = grad\n            else:\n                other.grad += grad")
a("W", "not cleared", ("node.grad = np.zeros(node.shape)", "node.grad = node.grad"))
a("W", "begins with the data", ("np.ones(self.shape)", "self.data"))
a("W", "forward", ("reversed(nodes)", "nodes"))
a("W", "nodes without back", ("if node.back:", "if True:"))
a("W", "only the first input", ("node.back(node.grad)):", "node.back(node.grad)[:1]):"))
a("W", "the last grad for all", ("node.back(node.grad)", "node.back(self.grad)"))
a("W", "one number", ("np.ones(self.shape)", "1.0"))
a("C", "zeros are made late", "nodes = order(self)\nfor n in nodes:\n    n.grad = np.zeros_like(n.data)\nself.grad = np.ones_like(self.data)\nwhile nodes:\n    n = nodes.pop()\n    if n.back is None:\n        continue\n    parts = n.back(n.grad)\n    for i, x in enumerate(n.inputs):\n        x.grad = x.grad + parts[i]")
a = _for("tensor.py", "Tensor.__mul__", 17)
a("W", "slopes exchanged", ("shrink(grad * other.data, self.shape), shrink(grad * self.data, other.shape)", "shrink(grad * self.data, self.shape), shrink(grad * other.data, other.shape)"))
a("W", "shrunk first", ("shrink(grad * self.data, other.shape)", "shrink(grad, other.shape) * shrink(self.data, other.shape)"))
a("W", "without grad", ("shrink(grad * other.data, self.shape)", "shrink(np.ones(grad.shape) * other.data, self.shape)"))
a("W", "not shrunk", ("shrink(grad * self.data, other.shape)", "grad * self.data"))
a("W", "way back of a sum", ("shrink(grad * other.data, self.shape), shrink(grad * self.data, other.shape)", "shrink(grad, self.shape), shrink(grad, other.shape)"))
a("W", "Tensors on the way back", ("shrink(grad * other.data, self.shape)", "shrink(grad * other, self.shape)"))
a("W", "a matrix product", ("self.data * other.data", "self.data @ other.data"))
a("C", "with def", "b = tensor(other)\nx, y = self.data, b.data\ndef back(g):\n    return shrink(y * g, x.shape), shrink(x * g, y.shape)\nreturn Tensor(x * y, (self, b), back)")
a = _for("tensor.py", "Tensor.__pow__", 18)
a("W", "without grad", ("grad * n *", "n *"))
a("W", "without the factor", ("grad * n *", "grad *"))
a("W", "n is not lowered", ("** (n - 1)", "** n"))
a("W", "no tuple", ("(grad * n * self.data ** (n - 1),)", "grad * n * self.data ** (n - 1)"))
a("W", "only squares", ("n * self.data ** (n - 1)", "2 * self.data"))
a("C", "slope first", "slope = n * np.power(self.data, n - 1)\nreturn Tensor(np.power(self.data, n), [self], lambda g: [slope * g])")
a = _for("tensor.py", "Tensor.exp", 19)
a("W", "slope from the input", ("grad * result", "grad * self.data"))
a("W", "grad goes on", ("(grad * result,)", "(grad,)"))
a("W", "without grad", ("(grad * result,)", "(result,)"))
a("W", "exp of grad", ("grad * result", "np.exp(grad)"))
a("W", "2 to the power", ("np.exp(self.data)", "2.718 ** self.data"))
a("C", "calculated twice", "return Tensor(np.exp(self.data), (self,), lambda g: (np.exp(self.data) * g,))")
a = _for("tensor.py", "Tensor.relu", 20)
a("W", "grad always goes on", ("grad * (self.data > 0)", "grad"))
a("W", "grad at 0", ("self.data > 0", "self.data >= 0"))
a("W", "looks at grad", ("grad * (self.data > 0)", "np.maximum(grad, 0)"))
a("W", "without a sign", ("np.maximum(self.data, 0)", "np.abs(self.data)"))
a("W", "a little goes through", ("grad * (self.data > 0)", "np.where(self.data > 0, grad, 0.01 * grad)"))
a("W", "without grad", ("grad * (self.data > 0)", "1.0 * (self.data > 0)"))
a("W", "grad times data", ("(self.data > 0)", "np.maximum(self.data, 0)"))
a("C", "with where", "on = self.data > 0\nreturn Tensor(np.where(on, self.data, 0), (self,), lambda g: (np.where(on, g, 0),))")
a = _for("tensor.py", "Tensor.sum", 21)
a("W", "the axis disappears", ("keepdims=axis is not None", "keepdims=False"))
a("W", "always all axes", ("keepdims=axis is not None", "keepdims=True"))
a("W", "axis ignored", ("self.data.sum(axis, keepdims=axis is not None)", "self.data.sum()"))
a("W", "axis 0 is no axis", ("self.data.sum(axis, keepdims=axis is not None)", "self.data.sum(axis or None, keepdims=bool(axis))"))
a("W", "divided", ("np.broadcast_to(grad, self.shape)", "np.broadcast_to(grad, self.shape) / self.data.size"))
a("W", "not stretched", ("np.broadcast_to(grad, self.shape)", "grad"))
a("W", "ones", ("np.broadcast_to(grad, self.shape)", "np.ones(self.shape)"))
a("C", "with ones", "keep = axis is not None\nreturn Tensor(np.sum(self.data, axis=axis, keepdims=keep), [self], lambda g: [g * np.ones(self.shape)])")
a = _for("tensor.py", "Tensor.__matmul__", 22)
a("W", ".T", ("np.swapaxes(other.data, -1, -2)", "other.data.T"))
a("W", ".T of self", ("np.swapaxes(self.data, -1, -2)", "self.data.T"))
a("W", "other not turned", ("grad @ np.swapaxes(other.data, -1, -2)", "grad @ other.data"))
a("W", "wrong order", ("grad @ np.swapaxes(other.data, -1, -2)", "np.swapaxes(other.data @ np.swapaxes(grad, -1, -2), -1, -2) if other.data.ndim < 2 else np.swapaxes(other.data, -1, -2) @ grad"))
a("W", "self not shrunk", ("shrink(grad @ np.swapaxes(other.data, -1, -2), self.shape)", "grad @ np.swapaxes(other.data, -1, -2)"))
a("W", "other not shrunk", ("shrink(np.swapaxes(self.data, -1, -2) @ grad, other.shape)", "np.swapaxes(self.data, -1, -2) @ grad"))
a("W", "number by number", ("self.data @ other.data", "self.data * other.data"))
a("W", "grads exchanged", "return Tensor(self.data @ other.data, (self, other), lambda grad: (shrink(np.swapaxes(self.data, -1, -2) @ grad, other.shape), shrink(grad @ np.swapaxes(other.data, -1, -2), self.shape)))")
a("C", "with einsum", "other = tensor(other)\ndef back(g):\n    a = np.einsum('...ik,...jk->...ij', g, other.data)\n    b = np.einsum('...ki,...kj->...ij', self.data, g)\n    return shrink(a, self.shape), shrink(b, other.shape)\nreturn Tensor(np.matmul(self.data, other.data), (self, other), back)")
a = _for("tensor.py", "Tensor.reshape", 23)
a("W", "the way back is missing", ("grad.reshape(self.shape)", "grad"))
a("W", "flat", ("grad.reshape(self.shape)", "grad.reshape(-1)"))
a("W", "other order", ("grad.reshape(self.shape)", "grad.reshape(self.shape, order='F')"))
a("W", "columns first", ("self.data.reshape(shape)", "self.data.reshape(shape, order='F')"))
a("W", "turned", ("grad.reshape(self.shape)", "grad.T.reshape(self.shape)"))
a("C", "with np", "old = self.data.shape\nreturn Tensor(np.reshape(self.data, shape), [self], lambda g: [np.reshape(g, old)])")
a = _for("tensor.py", "Tensor.transpose", 24)
a("W", "the same order again", ("np.argsort(axes)", "axes"))
a("W", "all turned", ("grad.transpose(np.argsort(axes))", "grad.T"))
a("W", "only the shape", ("grad.transpose(np.argsort(axes))", "grad.reshape(self.shape)"))
a("W", "order ignored", ("self.data.transpose(axes)", "self.data.T"))
a("W", "order from the end", ("np.argsort(axes)", "axes[::-1]"))
a("W", "undone going forward", ("self.data.transpose(axes)", "self.data.transpose(np.argsort(axes))"))
a("C", "with a list of places", "home = [axes.index(i) for i in range(len(axes))]\nreturn Tensor(np.transpose(self.data, axes), (self,), lambda g: (np.transpose(g, home),))")
a = _for("tensor.py", "Tensor.__getitem__", 25)
a("W", "a place twice counts once", ("np.add.at(full, index, grad)", "full[index] += grad"))
a("W", "the last one wins", ("np.add.at(full, index, grad)", "full[index] = grad"))
a("W", "ones", ("np.add.at(full, index, grad)", "np.add.at(full, index, 1)"))
a("W", "only the part", ("return (full,)", "return (grad,)"))
a("W", "grad everywhere", ("np.zeros(self.shape)", "np.ones(self.shape)"))
a("W", "no tuple", ("return (full,)", "return full"))
a("C", "with places", "where = np.arange(self.data.size).reshape(self.shape)[index]\ndef back(g):\n    return (np.bincount(np.ravel(where), np.ravel(g), self.data.size).reshape(self.shape),)\nreturn Tensor(self.data[index], (self,), back)")
a = _for("tensor.py", "worst_gap", 26)
a("W", "changes the arrays", "worst = 0.0\ninputs = [Tensor(a) for a in arrays]\nf(inputs).backward()\nfor x in inputs:\n    for p in np.ndindex(x.shape):\n        x.data[p] += step\n        up = float(f(inputs).data)\n        x.data[p] -= 2 * step\n        worst = max(worst, abs(x.grad[p] - (up - float(f(inputs).data)) / (2 * step)))\nreturn worst")
a("W", "not moved back", ("            x.data[place] = old\n", ""))
a("W", "only the first array", ("for x in inputs:", "for x in inputs[:1]:"))
a("W", "only one place of each array", ("np.ndindex(x.shape):", "list(np.ndindex(x.shape))[:1]:"))
a("W", "signs stay", ("abs(x.grad[place]", "(x.grad[place]"))
a("W", "the last one", ("np.maximum(worst, abs(", "max(0.0, abs("))
a("W", "one step in place of two", ("(2 * step)", "step"))
a("W", "one side", "inputs = [Tensor(np.array(a, dtype=float)) for a in arrays]\nstart = f(inputs)\nstart.backward()\nworst = 0.0\nfor x in inputs:\n    for p in np.ndindex(x.shape):\n        x.data[p] += step\n        worst = max(worst, abs(x.grad[p] - float(f(inputs).data - start.data) / step))\n        x.data[p] -= step\nreturn worst")
a("W", "always 0", "return 0.0")
a("W", "own step", ("old + step", "old + 1e-5"))
a("C", "with new Tensors", "ts = [Tensor(np.array(a, float)) for a in arrays]\nf(ts).backward()\ndef at(i, p, d):\n    moved = [np.array(a, float) for a in arrays]\n    moved[i][p] += d\n    return float(f([Tensor(m) for m in moved]).data)\nreturn np.max([abs(t.grad[p] - (at(i, p, step) - at(i, p, -step)) / (2 * step)) for i, t in enumerate(ts) for p in np.ndindex(t.shape)])")

a = _for("layers.py", "log_softmax", 27)
a("W", "too large numbers", ("x.data - x.data.max(-1, keepdims=True)", "x.data"))
a("W", "the largest of all", ("x.data.max(-1, keepdims=True)", "x.data.max()"))
a("W", "sum of all", ("np.exp(top).sum(-1, keepdims=True)", "np.exp(top).sum()"))
a("W", "the chances", ("return Tensor(result,", "return Tensor(np.exp(result),"))
a("W", "one row has another axis", ("grad.sum(-1, keepdims=True)", "grad.sum(0, keepdims=True)"))
a("W", "grad without the sum", ("grad - np.exp(result) * grad.sum(-1, keepdims=True)", "grad - np.exp(result) * grad"))
a("W", "grad goes on", ("grad - np.exp(result) * grad.sum(-1, keepdims=True)", "grad"))
a("W", "sum of all grads", ("grad.sum(-1, keepdims=True)", "grad.sum()"))
a("W", "log of the chances", "top = x.data - x.data.max(-1, keepdims=True)\ne = np.exp(top)\np = e / e.sum(-1, keepdims=True)\nreturn Tensor(np.log(p), (x,), lambda g: (g - p * g.sum(-1, keepdims=True),))")
a("C", "with logaddexp", "low = np.logaddexp.reduce(x.data, axis=-1, keepdims=True)\nout = x.data - low\ndef back(g):\n    return [g - g.sum(axis=-1, keepdims=True) * np.exp(out)]\nreturn Tensor(out, [x], back)")
a = _for("layers.py", "fill", 28)
a("W", "turned around", ("np.where(mask, number, x.data)", "np.where(mask, x.data, number)"))
a("W", "grad goes on", ("np.where(mask, 0, grad)", "grad"))
a("W", "grad turned around", ("np.where(mask, 0, grad)", "np.where(mask, grad, 0)"))
a("W", "number on the way back", ("np.where(mask, 0, grad)", "np.where(mask, number, grad)"))
a("W", "added", ("np.where(mask, number, x.data)", "x.data + np.where(mask, number, 0)"))
a("W", "looks at the number", ("np.where(mask, 0, grad)", "np.where(x.data == number, 0, grad)"))
a("C", "with a product", "keep = ~mask\nreturn Tensor(np.where(keep, x.data, number), (x,), lambda g: (g * keep,))")
a = _for("layers.py", "surprise", 29)
a("W", "without the minus", ("-log_softmax", "log_softmax"))
a("W", "the sum", (" / len(targets)", ""))
a("W", "all rows with all targets", ("[rows, targets]", "[:, targets]"))
a("W", "average of everything", ("/ len(targets)", "/ scores.data.size"))
a("W", "scores, not chances", ("-log_softmax(scores)", "-scores"))
a("W", "only the first row", ("[rows, targets]", "[0, targets]"))
a("W", "no way back", "x = log_softmax(scores).data\nreturn Tensor(-x[np.arange(len(targets)), targets].mean())")
a("C", "with a mask", "right = np.zeros(scores.shape)\nright[np.arange(len(targets)), targets] = -1 / len(targets)\nreturn (log_softmax(scores) * right).sum()")
a = _for("layers.py", "detach", 30)
a("W", "the same one", "return x")
a("W", "keeps its inputs", ("Tensor(x.data)", "Tensor(x.data, x.inputs, x.back)"))
a("W", "cuts the old one", "x.inputs, x.back = (), None\nreturn x")
a("W", "x as its input", ("Tensor(x.data)", "Tensor(x.data, (x,))"))
a("W", "the array", ("Tensor(x.data)", "x.data"))
a("C", "a copy", "return Tensor(np.array(x.data))")
a = _for("layers.py", "memory", 31)
a("W", "data counts too", (" if node.inputs", ""))
a("W", "nodes counted", ("node.data.size", "1"))
a("W", "rows counted", ("node.data.size", "(node.shape or (1,))[0]"))
a("W", "only data", ("if node.inputs", "if not node.inputs"))
a("W", "only the end", "return end.data.size if end.inputs else 0")
a("W", "used twice counts twice", "return (end.data.size if end.inputs else 0) + sum(memory(x) for x in end.inputs)")
a("W", "bytes", ("node.data.size", "node.data.nbytes"))
a("C", "with a loop", "total = 0\nfor node in order(end):\n    if node.back is not None:\n        total += int(np.prod(node.shape))\nreturn total")
a = _for("layers.py", "checkpoint", 32)
a("W", "just f", "return f(*inputs)")
a("W", "no way back", "return detach(f(*[detach(x) for x in inputs]))")
a("W", "grad ignored", ("(f(*copies) * grad).sum()", "f(*copies).sum()"))
a("W", "the inside is remembered", "copies = [detach(x) for x in inputs]\ninside = f(*copies)\ndef back(grad):\n    (inside * grad).sum().backward()\n    return [x.grad for x in copies]\nreturn Tensor(inside.data, inputs, back)")
a("W", "walks into the real inputs", ("copies = [detach(x) for x in inputs]", "copies = list(inputs)"))
a("W", "one grad only", ("return [x.grad for x in copies]", "return [copies[0].grad]"))
a("W", "inputs forgotten", (".data, inputs, back)", ".data, (), back)"))
a("W", "real inputs going forward", ("Tensor(f(*[detach(x) for x in inputs]).data", "Tensor(f(*inputs).data"))
a("W", "the copies as inputs", "copies = [detach(x) for x in inputs]\ndef back(grad):\n    (f(*copies) * grad).sum().backward()\n    return [x.grad for x in copies]\nreturn Tensor(f(*copies).data, copies, back)")
a("C", "begins with its own walk", "inputs = tuple(inputs)\nout = f(*map(detach, inputs)).data\ndef back(grad):\n    new = tuple(map(detach, inputs))\n    end = (Tensor(grad) * f(*new)).sum()\n    end.backward()\n    return tuple(n.grad for n in new)\nreturn Tensor(out, inputs, back)")

# From a reviewer who got these past the checks. They are caught now.
V += [('W', 'rounded to 6 places', 'slope.py', 'slope', 1, 'return round((f(x + step) - f(x - step)) / (2 * step), 6)'),
 ('W',
  'finds the place with index',
  'slope.py',
  'slopes',
  2,
  'found = []\nfor x in xs:\n    i = xs.index(x)\n    found.append(slope(lambda y: f(xs[:i] + [y] + xs[i + 1:]), x))\nreturn found'),
 ('W',
  'only the right side, small step',
  'slope.py',
  'slopes',
  2,
  'found = []\n'
  'start = f(xs)\n'
  'for i in range(len(xs)):\n'
  '    moved = list(xs)\n'
  '    moved[i] += 1e-7\n'
  '    found.append((f(moved) - start) / 1e-7)\n'
  'return found'),
 ('W',
  'only whole numbers are turned into Values',
  'value.py',
  'Value.__add__',
  3,
  ('other = value(other)', 'if isinstance(other, int): other = Value(other)')),
 ('W',
  'only whole numbers are turned into Values',
  'value.py',
  'Value.__mul__',
  4,
  ('other = value(other)', 'if isinstance(other, int): other = Value(other)')),
 ('W', 'grad moved at once', 'value.py', 'Value.__add__', 3, ('return Value(', 'self.grad += 1.0; other.grad += 1.0\n        return Value(')),
 ('W', 'slope for other as result / other', 'value.py', 'Value.__mul__', 4, ('(other, self.data)', '(other, self.data * other.data / other.data)')),
 ('W',
  'times 0 is just 0',
  'value.py',
  'Value.__mul__',
  4,
  ('return Value(', 'if other.data == 0: return Value(0, [(self, 0.0), (other, 0.0)])\n        return Value(')),
 ('W', 'slope as n * result / x', 'value.py', 'Value.__pow__', 5, 'result = self.data ** n\nreturn Value(result, [(self, n * result / self.data)])'),
 ('W', 'slope with abs', 'value.py', 'Value.__pow__', 5, ('n * self.data ** (n - 1)', 'n * abs(self.data) ** (n - 1)')),
 ('W',
  'from exp, overflows',
  'value.py',
  'Value.tanh',
  6,
  'from math import exp\n'
  'up, down = exp(self.data), exp(-self.data)\n'
  'result = (up - down) / (up + down)\n'
  'return Value(result, [(self, 1 - result * result)])'),
 ('W',
  '1/cosh**2, overflows',
  'value.py',
  'Value.tanh',
  6,
  'from math import cosh\nreturn Value(tanh(self.data), [(self, 1 / cosh(self.data) ** 2)])'),
 ('W',
  'higher recursion limit',
  'value.py',
  'order',
  7,
  'import sys\n'
  'sys.setrecursionlimit(20000)\n'
  'done, seen = [], set()\n'
  'def visit(node):\n'
  '    if id(node) not in seen:\n'
  '        seen.add(id(node))\n'
  '        for other, _ in node.inputs:\n'
  '            visit(other)\n'
  '        done.append(node)\n'
  'visit(end)\n'
  'return done'),
 ('W', 'inputs with slope 0 are left out', 'value.py', 'order', 7, ('for other, _ in node.inputs', 'for other, slope in node.inputs if slope')),
 ('W',
  'own order that calls itself',
  'value.py',
  'backward',
  8,
  'nodes, seen = [], set()\n'
  'def visit(node):\n'
  '    if id(node) not in seen:\n'
  '        seen.add(id(node))\n'
  '        for other, _ in node.inputs:\n'
  '            visit(other)\n'
  '        nodes.append(node)\n'
  'visit(end)\n'
  'for node in nodes:\n'
  '    node.grad = 0.0\n'
  'end.grad = 1.0\n'
  'for node in reversed(nodes):\n'
  '    for other, slope in node.inputs:\n'
  '        other.grad += slope * node.grad'),
 ('W', 'only positive parts', 'value.py', 'backward', 8, ('other.grad += slope * node.grad', 'other.grad += max(0.0, slope * node.grad)')),
 ('W', 'slope as a size', 'value.py', 'backward', 8, ('other.grad += slope * node.grad', 'other.grad += abs(slope) * node.grad')),
 ('W', 'sorted by number', 'value.py', 'backward', 8, ('nodes = order(end)', 'nodes = sorted(order(end), key=lambda n: n.data)')),
 ('W',
  'small grads are skipped',
  'value.py',
  'backward',
  8,
  ('for other, slope in node.inputs:', 'if node.grad < 1e-6: continue\n        for other, slope in node.inputs:')),
 ('W',
  'walks each way for itself, right',
  'value.py',
  'backward',
  8,
  'for node in order(end):\n'
  '    node.grad = 0.0\n'
  'def walk(node, grad):\n'
  '    node.grad += grad\n'
  '    for other, slope in node.inputs:\n'
  '        walk(other, slope * grad)\n'
  'walk(end, 1.0)'),
 ('W', 'as a part of the slope', 'value.py', 'largest_gap', 9, ('abs(a.grad - b)', 'abs(a.grad - b) / max(1.0, abs(b))')),
 ('W', 'sorted first', 'value.py', 'largest_gap', 9, ('zip(inputs, tried)', 'zip(sorted(inputs, key=lambda v: v.grad), sorted(tried))')),
 ('W',
  'rounded',
  'value.py',
  'largest_gap',
  9,
  ('return max(abs(a.grad - b) for a, b in zip(inputs, tried))', 'return round(max(abs(a.grad - b) for a, b in zip(inputs, tried)), 4)')),
 ('W', 'inputs as plain numbers', 'net.py', 'neuron', 10, ('weight * x', 'weight * (x.data if isinstance(x, Value) else x)')),
 ('W',
  'only grads of one answer',
  'net.py',
  'network',
  11,
  ('xs = [neuron(weights, xs) for weights in layer]',
   'xs = [neuron(weights, xs if i == 0 else [Value(x.data) if isinstance(x, Value) else x for x in xs]) for i, weights in enumerate(layer)]')),
 ('W',
  'divides the data of the sum',
  'net.py',
  'error',
  12,
  ('return sum(parts) / len(parts)', 'total = sum(parts)\n    total.data /= len(parts)\n    return total')),
 ('W',
  'one factor as data',
  'net.py',
  'error',
  12,
  'parts = []\nfor xs, wanted in points:\n    d = network(layers, xs)[0] - wanted\n    parts.append(d * d.data)\nreturn sum(parts) / len(parts)'),
 ('W', 'only the first and the last layer', 'net.py', 'step', 13, ('in layers:', 'in (layers[0], layers[-1]):')),
 ('W', 'grads are cut at 1', 'net.py', 'step', 13, ('rate * weight.grad', 'rate * max(-1.0, min(1.0, weight.grad))')),
 ('W',
  'at most two axes in front',
  'tensor.py',
  'shrink',
  14,
  ('while grad.ndim > len(shape):\n        grad = grad.sum(0)',
   'if grad.ndim > len(shape):\n        grad = grad.sum(0)\n    if grad.ndim > len(shape):\n        grad = grad.sum(0)')),
 ('W',
  'only whole numbers and arrays',
  'tensor.py',
  'Tensor.__add__',
  15,
  ('other = tensor(other)', 'if isinstance(other, (int, np.ndarray)): other = Tensor(other)')),
 ('W',
  'only whole numbers and arrays',
  'tensor.py',
  'Tensor.__mul__',
  17,
  ('other = tensor(other)', 'if isinstance(other, (int, np.ndarray)): other = Tensor(other)')),
 ('W', 'zeros in the shape of the end', 'tensor.py', 'Tensor.backward', 16, ('np.zeros(node.shape)', 'np.zeros(self.shape)')),
 ('W',
  'own order that calls itself, too deep',
  'tensor.py',
  'Tensor.backward',
  16,
  ('nodes = order(self)',
   'nodes, seen = [], set()\n'
   '        def visit(n):\n'
   '            if id(n) not in seen:\n'
   '                seen.add(id(n))\n'
   '                for o in n.inputs: visit(o)\n'
   '                nodes.append(n)\n'
   '        visit(self)')),
 ('W',
  'grad fits only same shape',
  'tensor.py',
  'Tensor.backward',
  16,
  ('other.grad = other.grad + grad', 'other.grad = np.resize(other.grad + grad, self.shape)')),
 ('W',
  'each way for itself',
  'tensor.py',
  'Tensor.backward',
  16,
  'for n in order(self):\n'
  '    n.grad = np.zeros(n.shape)\n'
  'def walk(n, g):\n'
  '    n.grad = n.grad + g\n'
  '    if n.back:\n'
  '        for o, p in zip(n.inputs, n.back(g)):\n'
  '            walk(o, p)\n'
  'walk(self, np.ones(self.shape))'),
 ('W',
  'by division',
  'tensor.py',
  'Tensor.__mul__',
  17,
  'other = tensor(other)\n'
  'r = self.data * other.data\n'
  'return Tensor(r, (self, other), lambda grad: (shrink(grad * r / self.data, self.shape), shrink(grad * r / other.data, other.shape)))'),
 ('W', 'slope with abs', 'tensor.py', 'Tensor.__pow__', 18, ('self.data ** (n - 1)', 'np.abs(self.data) ** (n - 1)')),
 ('W',
  'slope as n * result / x',
  'tensor.py',
  'Tensor.__pow__',
  18,
  'result = self.data ** n\nreturn Tensor(result, (self,), lambda grad: (grad * n * result / self.data,))'),
 ('W',
  'exp and log',
  'tensor.py',
  'Tensor.__pow__',
  18,
  'return Tensor(np.sign(self.data) * np.exp(n * np.log(np.abs(self.data))), (self,), lambda grad: (grad * n * np.abs(self.data) ** (n - 1),))'),
 ('W', 'cut to -10 .. 10', 'tensor.py', 'Tensor.exp', 19, ('np.exp(self.data)', 'np.exp(np.clip(self.data, -10, 10))')),
 ('W', 'cut at 50', 'tensor.py', 'Tensor.exp', 19, ('np.exp(self.data)', 'np.exp(np.minimum(self.data, 50))')),
 ('W', 'cut at 6', 'tensor.py', 'Tensor.relu', 20, ('np.maximum(self.data, 0)', 'np.clip(self.data, 0, 6)')),
 ('W',
  'shrinks when axes differ',
  'tensor.py',
  'Tensor.__matmul__',
  22,
  ('shrink(np.swapaxes(self.data, -1, -2) @ grad, other.shape)',
   'shrink(np.swapaxes(self.data, -1, -2) @ grad, other.shape) if self.data.ndim > other.data.ndim else np.swapaxes(self.data, -1, -2) @ grad')),
 ('W',
  'add.at only without slices',
  'tensor.py',
  'Tensor.__getitem__',
  25,
  ('np.add.at(full, index, grad)',
   'if isinstance(index, tuple) and any(isinstance(i, slice) for i in index):\n'
   '                full[index] += grad\n'
   '            else:\n'
   '                np.add.at(full, index, grad)')),
 ('W',
  'as a part of the tried slope',
  'tensor.py',
  'worst_gap',
  26,
  ('worst = np.maximum(worst, abs(x.grad[place] - (up - down) / (2 * step)))',
   'tried = float(up - down) / (2 * step)\n            worst = max(worst, abs(x.grad[place] - tried) / max(1.0, abs(tried)))')),
 ('W',
  'flat may be a copy',
  'tensor.py',
  'worst_gap',
  26,
  'inputs = [Tensor(np.array(a, dtype=float)) for a in arrays]\n'
  'f(inputs).backward()\n'
  'worst = 0.0\n'
  'for x in inputs:\n'
  '    flat, grads = x.data.reshape(-1), x.grad.reshape(-1)\n'
  '    for i in range(flat.size):\n'
  '        old = flat[i]\n'
  '        flat[i] = old + step\n'
  '        up = float(f(inputs).data)\n'
  '        flat[i] = old - step\n'
  '        down = float(f(inputs).data)\n'
  '        flat[i] = old\n'
  '        worst = max(worst, abs(grads[i] - (up - down) / (2 * step)))\n'
  'return worst'),
 ('W', 'mask as a factor', 'layers.py', 'fill', 28, ('np.where(mask, number, x.data)', 'x.data * ~mask + number * mask')),
 ('W',
  'looks for number in the result',
  'layers.py',
  'fill',
  28,
  'result = np.where(mask, number, x.data)\nreturn Tensor(result, (x,), lambda grad: (np.where(result == number, 0, grad),))'),
 ('W', 'grad 0 where result is not x', 'layers.py', 'fill', 28, ('np.where(mask, 0, grad)', 'grad * (np.where(mask, number, x.data) == x.data)')),
 ('W',
  'own way back without grad',
  'layers.py',
  'surprise',
  29,
  'n = len(targets)\n'
  'logs = log_softmax(scores).data\n'
  'right = np.zeros(scores.shape)\n'
  'right[np.arange(n), targets] = 1\n'
  'return Tensor(-(logs * right).sum() / n, (scores,), lambda grad: ((np.exp(logs) - right) / n,))'),
 ('W',
  'own chances, too large numbers',
  'layers.py',
  'surprise',
  29,
  'n = len(targets)\n'
  'e = np.exp(scores.data)\n'
  'p = e / e.sum(-1, keepdims=True)\n'
  'right = np.zeros(scores.shape)\n'
  'right[np.arange(n), targets] = 1\n'
  'return Tensor(-np.log(p[np.arange(n), targets]).mean(), (scores,), lambda grad: (grad * (p - right) / n,))'),
 ('W', 'grad of the old one is thrown away', 'layers.py', 'detach', 30, ('return', 'x.grad = None\n    return')),
 ('W', 'whole numbers', 'layers.py', 'detach', 30, ('Tensor(x.data)', 'Tensor(np.array(x.data, dtype=int))')),
 ('W',
  'calls itself',
  'layers.py',
  'memory',
  31,
  'seen = set()\n'
  'def count(n):\n'
  '    if id(n) in seen or not n.inputs:\n'
  '        return 0\n'
  '    seen.add(id(n))\n'
  '    return n.data.size + sum(count(o) for o in n.inputs)\n'
  'return count(end)'),
 ('W', 'rows times columns', 'layers.py', 'memory', 31, ('node.data.size', '(len(node.data) * node.data.shape[-1] if node.data.ndim else 1)')),
 ('W',
  'the first result stays with back',
  'layers.py',
  'checkpoint',
  32,
  'out = f(*[detach(x) for x in inputs])\n'
  'def back(grad):\n'
  '    copies = [detach(x) for x in inputs]\n'
  '    (f(*copies) * grad.reshape(out.shape)).sum().backward()\n'
  '    return [x.grad for x in copies]\n'
  'return Tensor(out.data, inputs, back)'),
 ('W',
  'grads are kept for the next walk',
  'layers.py',
  'checkpoint',
  32,
  'saved = []\n'
  'def back(grad):\n'
  '    if not saved:\n'
  '        copies = [detach(x) for x in inputs]\n'
  '        (f(*copies) * grad).sum().backward()\n'
  '        saved.extend(x.grad for x in copies)\n'
  '    return saved\n'
  'return Tensor(f(*[detach(x) for x in inputs]).data, inputs, back)'),
 ('W', 'nan is not noticed', 'tensor.py', 'worst_gap', 26, ('np.maximum', 'max')),
 ('W', 'only a Tensor', 'tensor.py', 'Tensor.__matmul__', 22, ('other = tensor(other)', 'pass'))]
