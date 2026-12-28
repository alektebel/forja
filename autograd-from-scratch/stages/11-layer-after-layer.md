# Stage 11: Layer after layer

**Edit:** `net.py` → `network`

## Context

One neuron can only draw a straight border. A few side by side, and one behind them that mixes their answers, can draw a circle.

## Your task

`layers` is a list of layers, a layer is a list of neurons, and a neuron is its list of weights. All neurons of the first layer get `xs`. Their answers are the inputs of the next layer. Return the answers of the last one, as a list.

## Example

```python
>>> up, down = [Value(1), Value(0)], [Value(-1), Value(0)]
>>> network([[up, down]], [0.5])
[Value(0.462117), Value(-0.462117)]
```

## Predict

> A layer has 6 neurons and gets 2 inputs. How many weights does it have?

## Check

```bash
forja test autograd-from-scratch --stage 11
```

Next: `forja stage autograd-from-scratch 12`
