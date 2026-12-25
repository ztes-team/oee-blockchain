# What a verifier receives from a Fabric ledger (X25)

*Elaboration 14 of the paper (§4.10). [All elaborations](../../elaborations/README.md).*

The paper counts the comparisons with the decision D that a proof of Q or of B needs. On the two
recorded ledgers of study X23 this study measures what the verifier actually receives when it is given
the extract and a shortest proof: positions, pairs of events whose order becomes fixed, blocks and
bytes, compared with the ledger of the run's channel. Nothing is executed on Fabric; the recorded
blocks are read unchanged with the decoding, extract and proofs of the independent verifier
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
  here, plus the headers between the blocks (about 70 bytes each). A proof of B costs 10–25 KB.
* **The shares are high because the channels are small.** Each run has its own channel of 9–15 blocks.
  The bytes of a proof grow with the number of comparisons, not with the ledger, so on a long ledger the
  share falls in proportion.
* **Purpose.** In every run a shortest proof of Q exists that leaves B open. In the run ACGDH of C3 the
  proof with the fewest bytes is the one that also proves B; the one that does not has the same size
  (study [X24](../purpose-limitation/README.md)).

The bytes depend on Fabric's block format and on blocks of one transaction; a ledger with Merkle proofs
of inclusion would need fewer. The contents of the window can themselves be personal data; the study
does not assess legal compliance.
