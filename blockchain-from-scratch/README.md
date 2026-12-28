# Blockchain from Scratch

You build money that nobody is in charge of. Five computers check every payment and agree
on one list. At the end you see a thief win, although nobody made a mistake:

```
cut          the shop is alone for 25 minutes. The thief pays there, and pays himself with the same coin outside
             blocks: ann 42, bob 42, shop 25, eve 42, thief 42
             the shop sees its 4000 with 3 confirmations
healed       blocks: ann 56, bob 56, shop 56, eve 56, thief 56
             now the shop sees 0 confirmations for its 4000, and 34 for the same coin, paid to the thief
```

Then you calculate how long the shop should have waited.

Each stage asks for **one function**. `python3 run.py` runs as much as you have written.

## How to work

```bash
python3 check.py          # grade up to the first stage that is not done
python3 check.py 12       # grade one stage
python3 run.py            # see what your money can do now
```

The pages say `forja test …`. That command is `./forja`, in the root of the repository,
and `python3 check.py N` here does the same. You need Python 3 and nothing else. The page
for each stage is in `stages/`.

## The path

| Stages | File | When you finish |
|---|---|---|
| 1-6 | `hashes.py` | One fingerprint stands for a thousand payments, and ten prove that yours is in it |
| 7-14 | `keys.py` | **You can sign**, and steal the key of somebody who signs carelessly |
| 15-22 | `money.py` | Payments, change, fees, and what makes a payment wrong |
| 23-32 | `blocks.py` | Blocks that cost work, and new money for it |
| 33-38 | `chain.py` | Two branches, and a rule that chooses one |
| 39-42 | `pool.py` | Payments wait, and the best ones go first |
| 43-48 | `node.py` | **Five computers agree**, and the thief uses a cut |
| 49-52 | `attack.py` | How many confirmations are enough |

Given, not exercises: `world.py` (the shapes of the data, the curve and the network) and
`run.py`.

## Decisions

- **The curve of Bitcoin, with real sizes.** Everybody could break a small one. So you do not
  check the sums by hand, but your keys are as strong as real ones on paper. In practice they
  are not: see below.
- **Coins, not accounts.** Each coin can be used once. So nobody can send your payment twice.
- **The coins after each block are kept.** Going back to another branch means looking at
  another entry. Real programs save the memory and take back each payment.
- **A simulated network.** Messages take seconds and the winner of each block is chance, but
  with the same start you see the same story.

## Where it stops

- **Do not use this for real money.** The time that `times` needs depends on the secret, and
  somebody could measure it. The secrets of the demo are 11 to 15.
- The bytes are not those of Bitcoin, and there are no scripts. An owner is a public key, not
  an address.
- A payment that needs another waiting payment is refused by the pool.
- Times may be far in the future, and then blocks soon become very hard to find. Nobody limits
  how many blocks can wait. Real programs check both.
- A lost payment that needs another lost payment does not wait again.
- Whatever a stranger sends goes through `sound` in `world.py` first. It is given, because
  checking shapes is long and teaches little. But without it, one strange message stops you.
- `risk` is a calculation with decimal numbers, exact up to about 1000 confirmations.
- Only proof of work. With proof of stake, other things decide which branch counts.

`python3 validate_course.py` lets random networks run, with cuts and payments, and counts the
coins in another way. Next: `consensus-from-scratch`, where the computers know each other.
