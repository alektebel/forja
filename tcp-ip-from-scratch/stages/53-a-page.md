# Stage 53: A page

**Edit:** `web.py` → `answer`

## Context

This is the last function. After it, a page travels through your HTTP, TCP, IP and Ethernet. With `sudo python3 linux.py`, the real curl can ask your computer for it.

## Your task

Return the answer as bytes. The first line is HTTP/1.1 200 OK if the path is in `pages`, otherwise HTTP/1.1 404 Not Found with the text b"There is no such page.\n". Then come the lines Content-Length: and Connection: close, an empty line, and the page. Lines end with \r\n.

## Example

```python
>>> answer({"/": b"Hello\n"}, "/")
b'HTTP/1.1 200 OK\r\nContent-Length: 6\r\nConnection: close\r\n\r\nHello\n'
```

## Predict

> The connection closes at the end. Why say the length too?

## Check

```bash
forja test tcp-ip-from-scratch --stage 53
```

You finished the course.
