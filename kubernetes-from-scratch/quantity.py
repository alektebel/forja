"""Quantities: what "500m" and "128Mi" mean, and what a pod really asks for.

Every scheduling decision starts from numbers written as strings. CPU is
counted in millicores (1000m is one core). Memory is counted in bytes, and the
suffix decides everything: Mi is 2**20, M is 10**6, and a lowercase m is
"milli", a thousandth of a byte.

DESIGN DECISION — why integers?
The API server stores quantities exactly and rounds up to the smallest unit.
Floats would make 0.1 + 0.2 cores differ from 0.3, and a pod would fit on one
run and not on the next. Everything here is an int: millicores and bytes.
"""

from fractions import Fraction

_MEMORY = {"Ki": 2 ** 10, "Mi": 2 ** 20, "Gi": 2 ** 30, "Ti": 2 ** 40,
           "k": 10 ** 3, "M": 10 ** 6, "G": 10 ** 9, "T": 10 ** 12}


def _number(text):
    """A non-negative decimal string as an exact Fraction, or ValueError."""
    digits = text.replace(".", "", 1)
    if not digits.isdigit() or not digits.isascii():
        raise ValueError("not a quantity: %r" % (text,))
    return Fraction(text)


def _ceil(value):
    return -((-value.numerator) // value.denominator)


def parse_cpu(text):
    """CPU quantity -> millicores, rounded up to a whole millicore.

    "500m" is 500, "2" is 2000, "0.5" is 500. Raise ValueError for anything
    that is not a non-negative number with an optional trailing "m".
    """
    raise NotImplementedError("stage 1")


def parse_memory(text):
    """Memory quantity -> bytes, rounded up to a whole byte.

    Binary suffixes Ki, Mi, Gi, Ti are powers of 1024. Decimal suffixes
    k, M, G, T are powers of 1000. No suffix is bytes. A lowercase "m" is
    milli: "128m" is 0.128 bytes, which rounds up to 1.
    """
    raise NotImplementedError("stage 2")


def container_requests(container):
    """(millicores, bytes) one container requests.

    A resource with a limit and no request is requested at its limit. A
    resource with neither is 0.
    """
    raise NotImplementedError("stage 3")


def pod_requests(pod):
    """(millicores, bytes) the scheduler reserves for the whole pod.

    Containers run together, so their requests add up. Init containers run
    one at a time before them, so the pod needs the larger of: the sum of its
    containers, and its biggest init container. Each resource on its own.
    """
    raise NotImplementedError("stage 4")


def qos_class(pod):
    """"Guaranteed", "Burstable" or "BestEffort".

    BestEffort: no container sets any request or limit.
    Guaranteed: every container has a cpu limit and a memory limit, and each
    request equals its limit (a missing request counts as equal).
    Burstable: everything else.
    """
    raise NotImplementedError("stage 5")
