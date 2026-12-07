# Terraform From Scratch

Infrastructure as code from the inside: references and the dependency graph, known-after-apply, plan with update against replace, apply that records every step, the state file with its lock and serial, drift, import and move.

**29 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke terraform-from-scratch
```

## Your first stage

A resource points at another one with ${type.name.attribute} written inside a string. Finding those is how the tool learns what depends on what.

In refs.py, write find_refs(text): the content of every ${...} in order. $${ is an escape for a literal ${ and is not a reference. _REF is provided.

```python
return _REF.findall(text.replace("$${", ""))
```

Predict: How many references are in "a-${var.env}-${bucket.logs.arn}"?

```bash
forja guide terraform-from-scratch 1
forja test terraform-from-scratch --stage 1
```
