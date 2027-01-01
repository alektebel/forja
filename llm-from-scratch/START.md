# LLM From Scratch

Build one program that grows from splitting text into bytes to a small GPT you train in seconds: BPE tokenizer, sampling, a bigram baseline, attention, rotary positions, a transformer, AdamW, and generation with a KV cache. Then clean a small web as FineWeb does, and measure what each filter is worth.

**156 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke llm-from-scratch
```

## Your first stage

A language model only handles numbers. Every string is already a row of bytes, each from 0 to 255.

Return the UTF-8 bytes of the text as a list of ints.

```python
>>> text_to_ids('hi')
[104, 105]
```

Predict: How many ids does 'é' give?

```bash
forja guide llm-from-scratch 1
forja test llm-from-scratch --stage 1
```
