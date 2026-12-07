# Kubernetes From Scratch

The control plane as code: quantities, selectors, the scheduler, probes, the ReplicaSet loop, rolling updates with maxSurge and maxUnavailable, the autoscaler, disruption budgets, and one reconcile pass that ties them together.

**45 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke kubernetes-from-scratch
```

## Your first stage

Every scheduling decision starts from a string like "500m". CPU is counted in thousandths of a core, and the API server keeps it exact.

In quantity.py, write parse_cpu(text): millicores as an int. "500m" is 500, "2" is 2000, "0.5" is 500. Round up to a whole millicore. Raise ValueError for anything else. _number() and _ceil() are provided.

```python
return _ceil(_number(text) * 1000)
```

Predict: Is "0.1" exactly 100 millicores if you multiply a float by 1000?

```bash
forja guide kubernetes-from-scratch 1
forja test kubernetes-from-scratch --stage 1
```
