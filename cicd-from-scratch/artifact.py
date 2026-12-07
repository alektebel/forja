"""Artifacts: build once, and ship the exact bytes that were tested.

A tag is a name that can be moved. A digest is the content itself. Every
"it worked in staging" incident that was not a config difference was a tag
that pointed somewhere else by the time production pulled it.

DESIGN DECISION — why promote and not rebuild?
Building again for production gives you a second artifact that nobody
tested. Promotion copies a digest from one environment to the next, so what
runs in production is byte for byte what passed in staging.
"""

import copy

from cache import digest


def parse_ref(ref):
    """(repository, tag, digest) from an image reference.

    "app" is ("app", "latest", None). "app:1.2" has a tag. "app@sha256:ab"
    has a digest and its tag is None, unless one is written too
    ("app:1.2@sha256:ab"). A colon inside the registry host is a port, not a
    tag: "localhost:5000/app" is ("localhost:5000/app", "latest", None).
    Raise ValueError for an empty repository.
    """
    raise NotImplementedError("stage 13")


def push(registry, repo, tag, content):
    """Store the bytes and point the tag at them. Return the digest.

    registry["blobs"] maps digest -> bytes. registry["tags"] maps
    (repo, tag) -> digest. Pushing a tag again moves it; the old content
    stays, reachable by its digest.
    """
    raise NotImplementedError("stage 14")


def resolve(registry, ref):
    """The digest an image reference means right now.

    A reference with a digest resolves to that digest, whatever its tag
    says. Otherwise look the tag up. Raise LookupError when the tag does
    not exist or the digest is not in the registry.
    """
    raise NotImplementedError("stage 15")


def deploy(envs, registry, env, ref):
    """Record a deployment and return the digest that is now running.

    Resolve the reference once, now, and store
    {"ref": ref, "digest": the digest, "verified": False} in envs[env].
    What runs is the digest; the ref is kept only for people to read.
    """
    raise NotImplementedError("stage 16")


def promote(envs, source, target):
    """A copy of envs with the target running what the source verified.

    The target gets the source's ref and digest, and verified False: it has
    not been checked there yet. Raise ValueError if the source has nothing
    deployed or is not verified. Never resolve the tag again.
    """
    raise NotImplementedError("stage 17")


def next_version(version, commits):
    """The next semantic version, from conventional commit messages.

    A commit's first line is "type: text", "type(scope): text", or either
    with "!" before the colon. "!" or a line starting "BREAKING CHANGE:"
    anywhere in the message is a major bump. Type feat is a minor bump. Types fix
    and perf are a patch bump. Anything else changes nothing. Apply the
    largest bump once and reset the lower parts to 0.
    """
    raise NotImplementedError("stage 18")
