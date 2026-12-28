# Stage 16: The same walk

**Edit:** `tensor.py` → `Tensor.backward`

## Context

The walk is the one that you know. Only the last part is different: in place of slope times grad, you ask the node.

## Your task

Set grad to an array of zeros for all nodes in order(self), and to ones for self. Then go backwards. If a node has a `back`, call it with the grad of the node, and add each part to the grad of the input it belongs to.

## Not in this stage

- Usually you start from one number, the loss. If self has more, this gives the slopes of their sum.

## Example

```python
>>> a = Tensor([1, 2])
>>> b = Tensor([5]) + a + a
>>> b.backward()
>>> a.grad
array([2., 2.])
```

## Predict

> `back` may return one array for two inputs. You store it as the grad of both, and later use += on one of them. What happens to the other?

## Check

```bash
forja test autograd-from-scratch --stage 16
```

Next: `forja stage autograd-from-scratch 17`
