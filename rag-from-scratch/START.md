# RAG From Scratch

Chunking, TF-IDF, BM25, rank fusion, a reranker, citations, tenant isolation and generation, with a diagnosis of where each wrong answer got lost.

**35 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke rag-from-scratch
```

## Your first stage

A document is cut into chunks before it is indexed: a whole document is too long to match one question. First the windows: where each chunk starts and ends.

Return (start, end) pairs over n characters: windows of size, each starting size - overlap after the last, the last cut at n, none after the window that reaches n. size <= 0, or overlap not in 0..size-1: ValueError.

```python
>>> spans(7, 3, 1)
[(0, 3), (2, 5), (4, 7)]
```

Predict: spans(10, 4, 2): how many windows, and which is the last?

```bash
forja guide rag-from-scratch 1
forja test rag-from-scratch --stage 1
```
