# Local witnesses and the cost of a fixed branch

These checks accompany §§3.5, 7.3 and 10.2 and Appendix A.7.3 of the article and companion §§S9.2, S9.4 and S9.7.
Run either command from the repository root with Python 3.10 or later.

```sh
python checks/local-witnesses/verify.py
python checks/local-witnesses/verify.py --show
```

The first command compares the calculations with [expected.txt](expected.txt) and prints two
`PASS` lines on success. The second prints the calculated rows in place of the final comparison.
Both commands check all intermediate results and repeat the [checks on realizability](../realizability/README.md)
against their original output, including the two constructions under H2 and the recorded ZTES Minimal
settlement (X30). A mismatch gives a nonzero exit code. Both use only the standard library and local
files. For a fresh execution on ZTES Minimal, follow the [X30 instructions](../../experiments/settlement-on-ztes/README.md).

In X30 the comparison counts refer to the verifier’s extract of the ZTES record.
The full-cut case a = b = 3 has two shortest messages with totals 3 and 5.
These are evidence costs in the reduct, not the work of executing or replaying a payment.
The open problem at equal costs is stated in §10.5.

## Seven events and two goals

In companion §S9.4 each of A, B, C, T, X, Y and Z belongs to a separate stream. All precede the decision D
in the actual history. The activation is constant, the known order is empty and all comparisons are
available. A string such as ABC denotes a set of positive signs. A message S leaves exactly the
realizable cuts containing S. The program enumerates all 128 messages, since a set of confirmed signs need not itself be
a realizable cut. It computes the least numbers of signs certifying the decision Q,
its basis B and the basis given Q, respectively a, b and d. K(S) is the minimum total cost of
certifying B while retaining S. Each profile counts shortest Q-messages by excess K(S) − b,
starting at zero.

| Rule and cut family | Cuts | (a, b, d) | Shortest messages | Profile |
|---|---:|---|---|---|
| F₁, restricted | 121 | (3, 4, 4) | ABC, XYZ | (1, 0, 0, 1) |
| F₂, restricted | 121 | (3, 4, 4) | XYZ | (0, 0, 0, 1) |
| F₁, unrestricted | 128 | (3, 7, 7) | ABC, XYZ | (2,) |
| F₂, unrestricted | 128 | (3, 7, 4) | XYZ | (1,) |
| Three of four, local witnesses | 117 | (3, 4, 4) | ABC, ABT, ACT, BCT, XYZ | (4, 0, 0, 1) |

## Same disclosure for XYZ, different families of messages

F₁ accepts ABC or XYZ. F₂ accepts XYZ. Both use all seven streams for the audit. For the restricted
rows, remove the seven proper cuts containing ABCT. This removes the single-event witnesses for X, Y
and Z. ABCT now forces the full cut. For every S the program checks K(S) = |S ∪ ABCT|.

In the unit-cost, defeater-free instance of [Li, Definition 2](https://arxiv.org/pdf/2606.19401#page=4),
the excluded worlds list the signs on which each alternative changing B agrees with the actual cut.
The program includes alternatives preserving Q and checks equality of feasible sets for each shortest
branch. For XYZ both rules give the same 120 excluded worlds. The only feasible disclosure is ABCTXYZ,
so the total is seven and the supplement costs four. F₁ also admits ABC at total cost four. The two
atlases differ in their branches. One fixed branch therefore leaves the set of excesses undetermined.

## H2′(V) at the actual cut and the projection in A.7.3

For the last row only ABCT is required. Acceptance needs at least three of these four events.
Exclude exactly the cuts containing XYZ and fewer than three required events. This leaves 117 cuts,
40 of them approving. Removing any required event alone from the actual cut preserves acceptance
and changes the basis, which verifies H2′(V) there. Exactly the messages containing ABCT certify B.

The empty cut is allowed. Adding XYZ while leaving its required part empty would give an excluded cut.
Thus local witnesses for B do not justify the projection used for Q in Appendix A.7.3. The profile
matches the thirteen-event H2 construction even though this example uses only seven events.
Theorem 7′(i) gives b + U + 2λ = 13 under its hypotheses. The checks verify finite examples.
Appendix A.7.3 supplies the lower-bound proof.

## Two further scope checks

* **Lemma 7.** Two governance events G₁ < G₂ precede D in the actual history. There are no data
  events. The governance prefix determines Q and B, and only G₂ is needed. Fixing the activation
  reduces the cost of the shortest message by one. Starting with the redundant G₁ instead gives
  K({G₁}) = 2, compared with zero after deleting the governance stream. The shift applies to the
  correspondence between shortest messages.
* **Appendix A.4.** The orders Dxy, xDy, yDx and xyD realize all four cuts. The order yDx lacks a
  neighbor obtained by moving D one place. For the verdict accepting only the cut {x}, both available
  adjacent swaps of D change Q. Yet the sign D < x fixes Q and leaves two possible bases. The missing
  order Dyx would supply a third swap. This distinguishes coverage of cuts from the realizability
  of adjacent swaps within the chosen family.
