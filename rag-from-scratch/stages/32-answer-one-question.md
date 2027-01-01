# Stage 32: Answer one question

**Edit:** `generate.py` → `rag_answer`

## Context

Generation, last: the ranked chunks become a context, the context a prompt, the prompt an answer. The ids travel with it.

## Your task

select_context with the budget, build_prompt, call llm(prompt) once: it returns {'text', 'cites'}. Return {'answer': its text, 'cites': its cites, 'context': the ids of the context}.

## Example

```python
>>> rag_answer('?', ['a'], {'a': 'Yes.'}, lambda p: {'text': 'Yes.', 'cites': ['a']}, 100)['context']
['a']
```

## Predict

> The model answers wrongly. Which of the three fields tells you whether it had the right chunk?

## Check

```bash
forja test rag-from-scratch --stage 32
```

Next: `forja stage rag-from-scratch 33`
