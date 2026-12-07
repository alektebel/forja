# Docker From Scratch

A container taken apart: layers and whiteouts, the overlay mount, the build cache and why Dockerfile order matters, pull by digest, PID 1 and namespaces, CPU throttling and the OOM killer, capabilities, health checks and docker run.

**31 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke docker-from-scratch
```

## Your first stage

A layer can only add entries, so a deletion is an entry too: an empty file named .wh.<name>. The file it hides is still in the layer below.

In layers.py, write whiteout_target(path): ("delete", path of the hidden file), ("opaque", directory) for a name of exactly .wh..wh..opq, or None for an ordinary file. Look at the last path component only.

```python
head, _, name = path.rpartition("/")
```

Predict: You RUN rm secret.key in a later step. Is the key still in the image?

```bash
forja guide docker-from-scratch 1
forja test docker-from-scratch --stage 1
```
