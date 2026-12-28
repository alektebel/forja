"""
What it was all for: a page.
"""


def read_request(data):
    """The path in "GET /path HTTP/1.1" and so on. None if the empty line at the end has not come yet."""
    if b"\r\n\r\n" not in data:
        return None
    words = data.split(b"\r\n")[0].decode("latin-1").split(" ")
    return words[1] if len(words) == 3 and words[0] == "GET" else ""


def answer(pages, path):
    """The bytes to send for this path: 200 with the page, or 404."""
    found = path in pages
    body = pages[path] if found else b"There is no such page.\n"
    head = f"HTTP/1.1 {'200 OK' if found else '404 Not Found'}\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n"
    return head.encode() + body


def site(pages):
    """Given: a function for Stack.servers. It answers one request for each connection."""
    def app(connection):
        path = read_request(connection.received)
        if connection.closing:
            connection.read()                   # whatever else they send
        elif path is not None:
            connection.read()
            connection.write(answer(pages, path))
            connection.close()
        elif connection.ended or not connection.free():
            connection.close()                  # they left, or this will never become a request
    return app
