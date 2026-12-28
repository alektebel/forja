"""
What it was all for: a page.
"""


def read_request(data):
    """The path in "GET /path HTTP/1.1" and so on. None if the empty line at the end has not come yet."""
    # TODO: stage 52: Is that all?
    raise NotImplementedError("read_request")


def answer(pages, path):
    """The bytes to send for this path: 200 with the page, or 404."""
    # TODO: stage 53: A page
    raise NotImplementedError("answer")


def site(pages):
    """Given: a function for Stack.servers. It answers one request for each connection."""
    def app(connection):
        path = read_request(connection.received)
        if path is not None and not connection.closing:
            connection.read()
            connection.write(answer(pages, path))
            connection.close()
    return app
