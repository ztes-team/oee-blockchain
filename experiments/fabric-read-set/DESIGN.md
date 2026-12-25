# X28. What the block of the decision itself discloses on Fabric: design and expected values

*Study X28 in the team's shared numbering. This design is committed before any code of the study. It
corrects study [X25](../fabric-disclosure/README.md): an independent review of manuscript 1.34 found
that the block of the decision D, which every proof on Fabric contains, also carries the read set of D
with the version (block, index) of every key it read, and that X25 left this out of what the verifier
knows. Later changes are listed under [Changes](#changes).*

## 1. The error that is corrected

X25 took the extract to be the envelopes of the window transactions and said "contents, not positions".
That is wrong for D: its envelope holds the versions of the keys it read, and a version is the position
of the transaction that wrote the key. The same holds, for its own reads, for every other transaction
whose block is disclosed. The paper requires (§3.5 of manuscript 1.34) that every disclosed address,
version or position enters what the verifier knows at the start. The least numbers of X25 are therefore
the numbers of the model for an extract without read sets. They are not the least numbers of blocks on
Fabric.

## 2. What the verifier knows

* **The extract.** For every event of the window: its stream, its place in the stream, and the keys and
  values it writes. No envelopes, no read sets, no positions. The relations known in advance are those of
  the case file. The rule of the contract is known.
* **Evidence.** Whole blocks, because the data hash of a block is one SHA-256 over all its envelopes. The
  block of D is always disclosed: it shows that D was admitted, with its outcome.
* **What a disclosed block of x shows:** the position of x; the keys x read; for each key read, the
  position of its last writer or that the key was absent; for a range, the keys present and their
  positions.

A **possible order** is an order of the window that keeps the streams and the known relations. It agrees
with the disclosed blocks if (i) positions can be given to the window events so that they increase along
the order, the disclosed events have their true positions, and every key read by a disclosed transaction
was last written by the event whose position is the version read; (ii) the rule, evaluated on the state
the order gives before D, reads exactly the keys that D read and gives the outcome D recorded.

The cost of a goal T in {Q, B} is the least number of blocks **besides the block of D** after which all
possible orders that agree with the blocks give the same T. The number of blocks of the least proof is
one more.

## 3. What is measured

For the 20 runs of X25 (cases C2, C3, C4 on both recordings) and the goals Q and B:

* the least number of further blocks, a′ and b′, and every least set;
* the blocks and the bytes of the least proof with the fewest bytes, headers between the blocks
  included, as in X25, with and without the configuration blocks of the channel in the share;
* the same search with the read sets and the outcome of D ignored. This must give the costs a and b of
  the model, and is the control of the program.

## 4. Expected values

These are not predictions about unknown results. The review computed upper bounds from the same
recordings, and the rule of the contract was read before this text was written.

* **V1. Control.** With read sets ignored, the costs are the a and b of the case files in every run.
* **V2. C4.** The block of D alone determines Q and B in all 12 runs: a′ = b′ = 0. Its range reads name
  every key present, and so the whole cut.
* **V3. C2.** Q needs no further block and B one: a′ = 0, b′ = 1. The version of the consent key does not
  say which of the two acts it is.
* **V4. C3.** Q needs no further block, because only rule d2 reads the consent, and B needs one, because
  a version of the consent key is the position of one of two acts and the block of either act decides
  which. The review's bound was two further blocks.
* **V5. No proof grows.** In every run and for both goals the least proof has at most as many blocks as
  in X25.

Bytes are reported without an expected value.

## 5. Procedure

`run.py` uses the decoding and the rules of `fabric/verify.py` and its own enumeration of the possible
orders. It writes `results.json` and `runs.csv`; `run.py --check` computes everything again and compares.
`tests/test_fabric_read_set.py` runs the check.

## 6. What the study does not show

The result is a property of platforms that record what a decision read, with versions. A ledger without
read sets, or an extract that hides them, stays with the costs of the model. The time stamps in the
headers of the transactions are set by the clients; they are not evidence of order and are not used.
Signatures are checked by a separate program.

## Changes

1. *After the first run, 25 December 2026.* **V1 fails as it was written.** With the read sets ignored,
   but the block numbers known, the least numbers are lower than a and b in 10 of the 20 runs for B and in
   the four runs of C3 for Q. The cause is in the ledger, not in the program: two consecutive blocks show
   that nothing lies between them, which no comparison with D says. A block number is therefore more than
   the comparison of the model. The control now takes what a block shows in three steps: only the side of D
   on which the event lies, the block numbers, and the block numbers with the read sets. The first step
   gives a and b, and exactly the same least proofs, in all 20 runs (`V1 corrected`). `results.json` keeps
   both lines. A fourth column repeats the last step without the use of consecutive blocks; it changes no
   number.
