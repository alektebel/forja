"""
What it was all for: a page.
"""


def read_request(data):
    """The path in "GET /path HTTP/1.1" and so on. None if the empty line at the end has not come yet."""
    # TODO: stage 53: Is that all?
    raise NotImplementedError("read_request")


def answer(pages, path):
    """The bytes to send for this path: 200 with the page, or 404."""
    # TODO: stage 54: A page
    raise NotImplementedError("answer")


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
