# Stage 53: Is that all?

**Edit:** `web.py` → `read_request`

## Context

TCP carries bytes, not messages. A request can arrive in three pieces, or two at once. So the program needs its own sign for the end. In HTTP it is an empty line.

## Your task

If b"\r\n\r\n" is not in data yet, return None. Otherwise look at the first line. If it has three words with single spaces between them and the first is GET, return the second as text. If not, return "". Strange bytes must not stop the server: .decode("latin-1") works for all.

## Example

```python
>>> read_request(b"GET /cats HTTP/1.1\r\nHost: we") is None
True
>>> read_request(b"GET /cats HTTP/1.1\r\nHost: web\r\n\r\n")
'/cats'
```

## Predict

> Why not wait until the browser closes the connection?

## Check

```bash
forja test tcp-ip-from-scratch --stage 53
```

Next: `forja stage tcp-ip-from-scratch 54`
