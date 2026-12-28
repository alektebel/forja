# Stage 6: Tokenize new text

**Edit:** `tokenizer.py` → `encode`

## Context

Now apply the learned merges to text the tokenizer has never seen. The order matters: the wrong order gives tokens the model was not trained on.

## Your task

Turn the text into ids. While it contains any known pair, merge the one with the lowest id.

## Example

```python
>>> encode('abab', {(97, 98): 256})
[256, 256]
```

## Predict

> The merges are 'ba' -> 256 and 'ab' -> 257. What are the ids of 'aba'?

## Check

```bash
forja test llm-from-scratch --stage 6
```

Next: `forja stage llm-from-scratch 7`
