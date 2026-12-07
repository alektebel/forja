"""Building and pulling images: caching by content, trusting by digest.

A Dockerfile is a list of steps and each step makes a layer. The build
cache decides which steps can be skipped, and the rule it uses explains
every "why did it reinstall all my dependencies" you have ever asked.
Pulling is the same idea seen from the other side: every blob is named by
its digest, so a layer you already have is never downloaded twice and a
tampered one is never accepted.

DESIGN DECISION — why does one changed line rebuild everything after it?
A step's result depends on the filesystem it started from. Its cache key
therefore includes its parent's key, and a miss anywhere changes every key
below it.
"""

import json

from world import digest


def parse_dockerfile(text):
    """[(INSTRUCTION, arguments)] from the text of a Dockerfile.

    Skip blank lines and lines whose first non-space character is "#". A
    line ending in a backslash continues on the next line: join them with
    one space. The instruction is the first word, upper-cased; the
    arguments are the rest, stripped.
    """
    steps = []
    pending = ""
    for raw in text.split("\n"):
        line = raw.strip()
        if not pending and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            pending += line[:-1].strip() + " "
            continue
        word, _, rest = (pending + line).strip().partition(" ")
        steps.append((word.upper(), rest.strip()))
        pending = ""
    return steps


def step_key(parent_key, step, files):
    """The cache key of one build step.

    digest of parent_key + "\\n" + instruction + " " + arguments. For COPY
    and ADD, append "\\n" and one more digest: that of the files being
    copied, where the source is the first word of the arguments ("." means
    every file, otherwise the file itself or everything under that
    directory) and the content is path + "\\0" + digest(bytes) + "\\n" for
    each path in sorted order. Any other instruction ignores the files.
    """
    instruction, arguments = step
    text = "%s\n%s %s" % (parent_key, instruction, arguments)
    if instruction in ("COPY", "ADD"):
        source = arguments.split()[0]
        chosen = sorted(path for path in files
                        if source == "." or path == source or path.startswith(source + "/"))
        listing = "".join("%s\0%s\n" % (path, digest(files[path])) for path in chosen)
        text += "\n" + digest(listing.encode("utf-8"))
    return digest(text.encode("utf-8"))


def build_plan(steps, files, cache):
    """[("CACHED" | "BUILD", key)] for each step of a build.

    Chain the keys: the first step's parent key is "". A step is CACHED
    when its key is in `cache`, but only while every step before it was
    CACHED too. After the first BUILD, everything is BUILD.
    """
    plan = []
    key = ""
    hit = True
    for step in steps:
        key = step_key(key, step, files)
        hit = hit and key in cache
        plan.append(("CACHED" if hit else "BUILD", key))
    return plan


def make_manifest(config, layers):
    """The manifest of an image, as a dict.

    {"schemaVersion": 2, "config": {"digest", "size"}, "layers": [...]}
    where config and each layer are bytes, described by their digest and
    their length in bytes, layers in the order given.
    """
    def describe(blob):
        return {"digest": digest(blob), "size": len(blob)}

    return {"schemaVersion": 2, "config": describe(config),
            "layers": [describe(blob) for blob in layers]}


def pull(registry, ref, store):
    """Download an image into the local store. Return what was downloaded.

    registry["tags"][ref] is the manifest's digest (LookupError if the tag
    is missing) and registry["blobs"] maps digests to bytes. The manifest
    is JSON. Fetch the manifest, then the config, then each layer, in that
    order, skipping any digest the store already has. Before storing a
    blob check that its digest is the one asked for; raise ValueError if
    not, and for config and layers also if its length is not the manifest's
    size. Return the list of digests that were fetched.
    """
    if ref not in registry["tags"]:
        raise LookupError("no such image %s" % ref)
    fetched = []

    def fetch(name, size=None):
        if name in store:
            return
        blob = registry["blobs"][name]
        if digest(blob) != name or (size is not None and len(blob) != size):
            raise ValueError("blob %s does not match its digest or size" % name)
        store[name] = blob
        fetched.append(name)

    top = registry["tags"][ref]
    fetch(top)
    manifest = json.loads(store[top])
    for item in [manifest["config"]] + manifest["layers"]:
        fetch(item["digest"], item["size"])
    return fetched
