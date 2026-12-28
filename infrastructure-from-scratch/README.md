# Infrastructure From Scratch

One program that grows: a link shortener. At stage 4 it answers its first visit. Then the
database dies for 70 seconds while one client asks for 300 codes a second. At the end it
serves almost everybody anyway:

```
$ python3 run.py
  bad minutes    without protection, 6.2% got their link (0.0% while the database was down)
  cache          1000 visits cost 20 database reads
  pool           500 reads through 8 connections
  ring           a 4th server moves 24% of the codes (with a plain remainder: 75%)
  bad minutes    your service, 99.3% got their link (98.8% while the database was down)
```

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your service can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same. You need Python 3 and nothing else. The page
for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-4 | `links.py` | **It answers a visit** |
| 5-11 | `cache.py` | It hardly asks the database |
| 12-14 | `pool.py` | It asks through a few connections |
| 15-21 | `limits.py` | One client cannot take everything |
| 22-27 | `balance.py` | It can run on many servers |
| 28-35 | `faults.py` | It behaves when others fail |
| 36-40 | `clicks.py` | It counts clicks, and does nothing twice |
| 41-46 | `copies.py` | The data survives a dead machine |
| 47-50 | `service.py` | **It survives two bad minutes** |
| 51 | `threads.py` | Optional: the same with real threads |

Given, not exercises: `world.py` (the clock, the database, the machines), `traffic.py`
(the bad minutes) and `run.py` (the program).

## What each part is worth

The same two minutes, with one part taken out:

| Without | All visitors | While the database is down |
|---|---|---|
| nothing | 99.3% | 98.8% |
| the cache | 40.7% | 0% |
| the pool | 54.5% | 56.1% |
| old answers (34) | 61.8% | 37.2% |
| the limiter | 78.6% | 70.1% |
| the breaker | 99.3% | 98.8%, but the slowest 1% wait 0.5 s and not 0.05 s |
| single flight, retries, early refusal | 99.3% | 98.8% |

The last row is not a mistake. In **this** scenario those three do not change how many
visitors are served: they help with other troubles. Early refusal, for example, shows when
300 people ask for 300 different links in 1.2 seconds. With it 225 get an answer. Without
it 160 do, and the breaker opens although the database is healthy.

## Decisions

- **Time is simulated.** Two minutes take about a second, a test never depends on how
  fast your computer is, and everything works in the browser.
- **Tasks, not threads.** A task can only stop at an `await`. That hides a whole family of
  bugs, where two threads change one number at once. Stage 51 shows it, on your own computer.
- **One question per stage.** Queues with leases, dead letters and ordering are not here:
  `aws-from-scratch` builds them.

## Where it stops

`balance.py`, `clicks.py` and `copies.py` are tested alone; the final service runs on one
server with one database, and never forgets quiet clients. There is no real network, no disk and no agreement between machines
(consensus). Next: `dynamo-paper` for copies in depth, `deploy-and-debug` for running it.
The essays in `docs/` are extra reading on the bigger design questions.
