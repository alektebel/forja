# Infrastructure From Scratch

One link shortener that grows until it survives a dead database and an abusive client: cache, connection pool, rate limits, circuit breaker, quorums.

**51 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke infrastructure-from-scratch
```

## Your first stage

A link shortener gives each address a number. Written with 62 characters instead of 10, the number becomes a short code.

Return `number` in base 62 as text, using the digits in LETTERS. The most important digit comes first, as in normal numbers.

```python
>>> encode(61)
'Z'
>>> encode(62)
'10'
```

Predict: How many different texts of 3 characters can you write with these 62?

```bash
forja guide infrastructure-from-scratch 1
forja test infrastructure-from-scratch --stage 1
```
