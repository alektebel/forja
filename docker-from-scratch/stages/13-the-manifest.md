# Stage 13: The manifest

**Edit:** `image.py` → `make_manifest`

## Context

An image is a small JSON document that lists a config and the layers, each by digest and size. The image's own name is the digest of that document.

## Your task

In image.py, write make_manifest(config, layers): {"schemaVersion": 2, "config": {"digest", "size"}, "layers": [...]} for the given bytes, layers in order.

## Example edit

```python
return {"digest": digest(blob), "size": len(blob)}
```

## Predict

> Two images share three of four layers. How many layer blobs does the registry hold?

## Check

```bash
forja test docker-from-scratch --stage 13
```

Next: `forja stage docker-from-scratch 14`
