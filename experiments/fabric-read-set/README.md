# What the block of the decision itself discloses on Fabric (X28)

*Elaboration 15, behind the block columns of Table 6 of the article and companion §S4. [All elaborations](../../elaborations/README.md).*

On Hyperledger Fabric the evidence is made of blocks, and the block of the decision D is always one of them.
That block also holds the read set of D: every key it read, with the block and index of the transaction
that wrote it. Study [X25](../fabric-disclosure/README.md) counted the blocks that the confirmations of
the model need and left the read set out. This study puts everything a disclosed block shows into what
the verifier knows and computes the minimum numbers of blocks again. It corrects X25; the error was found
by an independent review of manuscript 1.34.

- [`DESIGN.md`](DESIGN.md): the error, what the verifier knows, the expected values and where they come
  from. One of them failed, and Changes says why.
- [`run.py`](run.py): the computation, standard library only, with its own enumeration of the possible orders.
- [`results.json`](results.json), [`runs.csv`](runs.csv): the numbers in brief, and one row for each of the 20
  runs and each goal.

```bash
python experiments/fabric-read-set/run.py --check      # computes everything again and compares (under 1 s)
```

## Results

Blocks needed **besides** the block of D, in all runs of the case on both recordings:

| Case | Goal | Comparisons only (the model) | With block numbers | With block numbers and read sets |
|---|---|---|---|---|
| C2, renewal of consent | Q | 0 | 0 | 0 |
| | B | 1 | 1 | 1 |
| C3, activation and renewal | Q | 3 | 2 | 0 |
| | B | 3–4 | 2 | 1 |
| C4, the second transfer | Q | 1 | 1 | 0 |
| | B | 2–3 | 1–2 | 0 |

* **The decision carries most of its own evidence.** In C4 the block of D alone determines the verdict and
  the whole basis: its range reads name every request, check, override and transfer that existed. In C2
  and C3 one more block is enough. The version of the consent key is the position of the record that was
  read, but not which record it was; the block of either record decides that.
* **The minimum evidence for B is one or two blocks,** 5–10 KB, 4–16 % of the ledger of the run's channel and
  9–25 % without its configuration blocks. X25 gave two to five blocks. In 16 of the 20 runs the number is
  lower than in X25, for Q and for B alike.
* **A block number is more than a comparison.** Two consecutive blocks show that nothing lies between them.
  This alone lowers the cost of B in 10 of the 20 runs, before any read set is used. The expected value V1
  of the design overlooked it and failed.
* **The comparisons of the model are confirmed.** When a block shows only on which side of D its event
  lies, this program gives the same costs and exactly the same minimum certificates as `fabric/verify.py`, which
  computes them in another way.

**What follows for the article.** The costs a, b and d hold for an extract that does not show what the
decision read. A platform that records the read versions with the decision has already put the evidence for the
basis into the decision, up to the identity of the records. On such a platform the model says what would have
to be supplied if the read set were left out or withheld.
