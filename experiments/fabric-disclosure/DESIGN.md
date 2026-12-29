# X25. What a verifier receives from a Fabric ledger: design and predictions

*Registered study X25 in the team's shared numbering. This design and its predictions are written
before any code of the study and before the first run. Later changes are listed under
[Changes](#changes); failed predictions will be reported as they fail. Paper: §§1.4, 4.10, 5.4 and 5.5
of manuscript 1.29 ([`LEGACY-NUMBERS.md`](../../LEGACY-NUMBERS.md)).*

## 1. Question

The paper counts the comparisons with the decision D that a proof of Q or of B needs. Section 5.4 asks
for the cost of a proof on a platform in bytes, and §1.4 relates the least proof to data minimisation.
On the two recordings of study X23 (`fabric/ledgers/`), how much of the ledger does a verifier receive
when it is given the extract and a shortest proof, compared with the ledger itself?

The study measures; it runs nothing on Fabric. It uses the recorded blocks unchanged and the functions
of the independent verifier `fabric/verify.py` (decoding, extract, proofs).

## 2. Runs and goals

The runs whose case defines an extract: C2 (two runs), C3 (two) and C4 (six), on each recording, 20 in
all. For each run the goals are Q and B (purposes "outcome" and "history").

## 3. What the verifier receives

* **The extract:** the contents of the window transactions (their envelopes, which carry the
  endorsements), the local streams and the relations known in advance. Contents, not positions.
* **A proof:** for each confirmed event and for D, its position. On Fabric a position is shown by the
  block that holds the transaction: the block data hash is one SHA-256 over all envelopes of the block,
  so the whole block is needed. Two positions in different blocks are related by the chain of headers
  between them.

Measured for each run and goal, with the proof chosen among the shortest so that the bytes are least:

* positions: the transactions whose position is disclosed (|S| + 1) and all transactions of the window;
* order: the pairs of window events whose order is fixed by P alone, by P and the proof, and by the
  ledger (all pairs);
* blocks and bytes: the blocks the proof needs, the headers between them (bytes of their DER encoding),
  the envelopes of the window, and the whole ledger of the run's channel, with and without its
  configuration blocks;
* purpose: for Q, whether the chosen proof also proves B, and whether a shortest proof of Q that does
  not prove B exists (study X24; in C3 the run ACGDH is such a case).

## 4. Predictions

* **M1. Positions.** For each run, the shortest proofs of Q and of B have the sizes a and b of the
  case's expected values in `fabric/cases` (the costs, or the sizes of the expected proofs), and a ≤ b.
* **M2. Fewer blocks.** For each run and goal, the blocks a shortest proof needs are fewer than the
  blocks of the run's ledger.
* **M3. Order beyond P.** For each run, the proof of B fixes the order of D with every event of the
  streams B names; pairs of events that the goal does not name may stay open. In C4 at least one pair of
  window events stays unordered after a shortest proof of B in every run.

The bytes are reported without a prediction. A prediction fails if a single run departs from it.

## 5. Procedure

`run.py` loads each run with `fabric/verify.py`, computes the extract and the shortest proofs, the
quantities of §3 for Q and B, and writes `results.json` and `runs.csv`. `run.py --check` computes
everything again and compares it with the stored results. `tests/test_fabric_disclosure.py` runs the
check.

## 6. What the study does not show

The bytes depend on Fabric's block format and on the single-transaction blocks of these runs; a ledger
with Merkle proofs of inclusion, or with many transactions in a block, would give other numbers. The
study does not measure time, and it does not assess legal compliance: the contents of the window can
themselves be personal data.

## Changes

1. *After the first run, 25 December 2026.* The first run reported M3 as failed. The cause was an error
   in the program, not in the ledgers: the stream `transfers` of C4 contains D itself, and the check
   compared D with itself. D is now left out of the events of the streams that B names. No definition,
   prediction or measured quantity changed; with the correction M1–M3 hold.
2. *Reading of §3, recorded with the results.* Among the shortest proofs of a goal the program takes the
   one with the fewest bytes, and among those the first in sorted order. For Q in the run ACGDH of C3
   (both recordings) this is the proof that also proves B; a shortest proof of Q that leaves B open has
   the same size and almost the same bytes. The column `shortest_Q_not_proving_B_exists` records it.
3. *Correction, 25 December 2026.* An independent review of manuscript 1.34 found that §3 is wrong in one
   point: the envelope of D holds the read set with versions, so the extract does not consist of "contents,
   not positions", and the proofs measured here are not the least ones on Fabric. The design, the program
   and the results stay as they were; study [X28](../fabric-read-set/README.md) measures again with the read
   sets in what the verifier knows.
