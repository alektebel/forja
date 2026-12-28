# Blockchain From Scratch

A small Bitcoin that grows until five computers agree on who has how much: signatures, coins, proof of work, branches, a network, and a thief who tries to pay twice.

**52 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke blockchain-from-scratch
```

## Your first stage

You will build money that nobody is in charge of. Five computers must agree on every detail. The first problem is small: the same data must give the same bytes, and a list must not look like another list.

Return `value` as bytes: a mark, the length of the body in 4 bytes (the large end first), and the body. A list or tuple has mark b"L", and its body is all its parts, encoded one after the other. For anything else the mark is b"V", and the body is its text.

```python
>>> encode(7)
b'V\x00\x00\x00\x017'
>>> encode([7]) == b"L" + b"\x00\x00\x00\x06" + encode(7)
True
```

Predict: Without the lengths, what would [1, 23] and [12, 3] have in common?

```bash
forja guide blockchain-from-scratch 1
forja test blockchain-from-scratch --stage 1
```
