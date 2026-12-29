# What a verifier receives from a Fabric ledger (X25)

*Elaboration 14, behind companion §S4. [All elaborations](../../elaborations/README.md).*

> **Corrected by study [X28](../fabric-read-set/README.md).** The block of the decision D also holds the
> versions of the keys that D read, and this study left them out. The numbers of blocks and bytes below are
> what the *confirmations of the model* cost on Fabric. They are not the minimum evidence there: with the read
> set, B needs one or two blocks, not two to five, and in the six orders of C4 the block of D alone
> determines Q and B. The sentence that in every run a minimum certificate for Q leaves B open holds for the
> confirmations of the model only.

The article counts the comparisons with the decision D that a certificate for Q or for B needs. On the two
recorded ledgers of study X23 this study measures what the verifier actually receives when it is given
the extract and a minimum certificate: positions, pairs of events whose order becomes fixed, blocks and
bytes, compared with the ledger of the run's channel. Nothing is executed on Fabric; the recorded
blocks are read unchanged with the decoding, extract and certificates of the independent verifier
[`fabric/verify.py`](../../fabric/verify.py).

- [`DESIGN.md`](DESIGN.md): what is measured and the predictions M1–M3, registered before any code;
  Changes records one correction of the program after the first run.
- [`run.py`](run.py): the measurement, standard library only.
- [`results.json`](results.json), [`runs.csv`](runs.csv): the shares in brief, and one row for each of the
  20 runs (C2, C3, C4 on both recordings) and each goal.

```bash
python experiments/fabric-disclosure/run.py --check      # computes everything again and compares (under 1 s)
```

## Results

The predictions M1–M3 hold (M3 after the correction recorded in the design).

| Goal | Window positions disclosed | Pairs of window events fixed | Blocks needed | Share of the ledger's bytes | Without configuration blocks |
|---|---|---|---|---|---|
| Q | 22–80 % | 60–80 % | 1–4 of 9–15 | 4.8–29.2 % | 12.6–44.2 % |
| B | 33–100 % | 72–100 % | 2–5 of 9–15 | 9.4–36.3 % | 24.9–54.9 % |

* **A position costs a block.** On Fabric the data hash of a block is one SHA-256 over all its
  envelopes, so each disclosed position needs the whole block that holds the transaction, about 5 KB
  here, plus the headers between the blocks (73 bytes each). A certificate for B costs 10–25 KB.
* **The shares are high because the channels are small.** Each run has its own channel of 9–15 blocks.
  The bytes of a certificate grow with the number of comparisons, not with the ledger, so on a long ledger the
  share falls in proportion.
* **Purpose.** In every run a minimum certificate for Q exists that leaves B open. In the run ACGDH of C3 the
  certificate with the fewest bytes is the one that also establishes B; the one that does not has the same size
  (study [X24](../purpose-limitation/README.md)).

The bytes depend on Fabric's block format and on blocks of one transaction; a ledger with Merkle proofs
of inclusion would need fewer. The contents of the window can themselves be personal data; the study
does not assess legal compliance.
