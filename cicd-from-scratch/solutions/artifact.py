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
    name, _, pinned = ref.partition("@")
    tag = None
    last = name.rsplit("/", 1)[-1]
    if ":" in last:
        name, _, tag = name.rpartition(":")
    if not name:
        raise ValueError("no repository in %r" % (ref,))
    if tag is None and not pinned:
        tag = "latest"
    return (name, tag, pinned or None)


def push(registry, repo, tag, content):
    """Store the bytes and point the tag at them. Return the digest.

    registry["blobs"] maps digest -> bytes. registry["tags"] maps
    (repo, tag) -> digest. Pushing a tag again moves it; the old content
    stays, reachable by its digest.
    """
    key = digest(content)
    registry["blobs"][key] = content
    registry["tags"][(repo, tag)] = key
    return key


def resolve(registry, ref):
    """The digest an image reference means right now.

    A reference with a digest resolves to that digest, whatever its tag
    says. Otherwise look the tag up. Raise LookupError when the tag does
    not exist or the digest is not in the registry.
    """
    repo, tag, pinned = parse_ref(ref)
    if pinned is None:
        if (repo, tag) not in registry["tags"]:
            raise LookupError("no tag %s:%s" % (repo, tag))
        pinned = registry["tags"][(repo, tag)]
    if pinned not in registry["blobs"]:
        raise LookupError("no blob %s" % pinned)
    return pinned


def deploy(envs, registry, env, ref):
    """Record a deployment and return the digest that is now running.

    Resolve the reference once, now, and store
    {"ref": ref, "digest": the digest, "verified": False} in envs[env].
    What runs is the digest; the ref is kept only for people to read.
    """
    pinned = resolve(registry, ref)
    envs[env] = {"ref": ref, "digest": pinned, "verified": False}
    return pinned


def promote(envs, source, target):
    """A copy of envs with the target running what the source verified.

    The target gets the source's ref and digest, and verified False: it has
    not been checked there yet. Raise ValueError if the source has nothing
    deployed or is not verified. Never resolve the tag again.
    """
    if envs[source]["digest"] is None or not envs[source]["verified"]:
        raise ValueError("%s has nothing verified to promote" % source)
    result = copy.deepcopy(envs)
    result[target] = {"ref": envs[source]["ref"], "digest": envs[source]["digest"],
                      "verified": False}
    return result


def next_version(version, commits):
    """The next semantic version, from conventional commit messages.

    A commit's first line is "type: text", "type(scope): text", or either
    with "!" before the colon. "!" or a line starting "BREAKING CHANGE:"
    anywhere in the message is a major bump. Type feat is a minor bump. Types fix
    and perf are a patch bump. Anything else changes nothing. Apply the
    largest bump once and reset the lower parts to 0.
    """
    major, minor, patch = (int(part) for part in version.split("."))
    level = 0
    for message in commits:
        head = message.split("\n", 1)[0].partition(":")[0].strip()
        if head.endswith("!") or any(line.startswith("BREAKING CHANGE:")
                                     for line in message.split("\n")):
            level = max(level, 3)
            continue
        kind = head.partition("(")[0]
        if kind == "feat":
            level = max(level, 2)
        elif kind in ("fix", "perf"):
            level = max(level, 1)
    if level == 3:
        return "%d.0.0" % (major + 1)
    if level == 2:
        return "%d.%d.0" % (major, minor + 1)
    if level == 1:
        return "%d.%d.%d" % (major, minor, patch + 1)
    return version
