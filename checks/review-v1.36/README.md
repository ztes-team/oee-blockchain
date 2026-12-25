# Checks of the statements added in manuscript 1.36

*Part of Elaboration 10 of the paper. [All elaborations](../../elaborations/README.md).*

**`audit_names_and_branches.py` tests what manuscript 1.36 brought back from the first full draft (1.16) in
the terms of the present model: Proposition 12′, on checking the ground of a decision without the contents
of the events, and the paragraph of §5.2 on branches and finality. It found no violation; the proofs are in
the manuscript.** Nothing is imported from the other checks.

```bash
python checks/review-v1.36/audit_names_and_branches.py --check     # everything again, compared with results.json (about 2 s)
```

It needs only Python 3.10 or later.

| Part | Statement | Cases |
|---|---|---|
| Proposition 12′(a), (b) | under H2 the proofs of B are the same for every evaluation of the prefixes; the outcome follows from B and reads only its prefixes; b − a ≤ d | 3,000 random systems of up to six events, two evaluations each |
| | the proofs of Q do depend on the evaluation | they differ in 1,564 of the 3,000 |
| | once the verifier uses the fact that the decision was accepted, the proofs of B depend on it too | they differ in 1,237 of the 3,000 |
| Proposition 12′(c) | an injective renaming of the events keeps a, b, d and every total cost | 3,000 random systems |
| §5.2, branches | the same events on two branches have the same length and weight, and may differ in Q | 21,812 pairs of branches, 16,753 with another Q |
| | a proof of B from direct sources stands on the other branch exactly when B is the same | 41,239 proofs |
| | a proof of Q may fall although Q is the same | in 5,059 pairs some proof does |
| §5.2, finality | the prefix that ends with D fixes the sign of every event | 872 orders of up to five events |

**Why these statements.** The first draft claimed that a conflict can be detected over encrypted events, since the
key of the resource is in the address and not in the contents, and that a choice of a branch by length or weight does
not tell under which rule its events were admitted. In the present model both have a sharper form: the ground B can be
checked from names, order and the streams each activation names, the outcome cannot, and a proof belongs to the branch
in which the block of the decision is final.
