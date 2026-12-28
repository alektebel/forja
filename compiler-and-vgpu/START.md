# Compiler and Virtual GPU

Build a CPU, a GPU and a compiler for both, until one program draws the same picture on each: assembler, parser, register allocation, and lanes that disagree.

**56 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke compiler-and-vgpu
```

## Your first stage

You will build two machines, and a compiler that writes programs for them. Their numbers have 32 bits. When a result is too large, the machine keeps the lowest 32 bits, and no error appears.

Return what is left of `number` in 32 bits. After the largest value, 2**31 - 1, comes the smallest, -2**31, as on a clock.

```python
>>> wrap(2147483647)
2147483647
>>> wrap(2147483648)
-2147483648
```

Predict: A game counts your points on such a machine. What happens to the best player?

```bash
forja guide compiler-and-vgpu 1
forja test compiler-and-vgpu --stage 1
```
