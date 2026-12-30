# Full intervals at the minimum number of data events

This note extends [Elaboration 8](08-sets-of-costs.md). It follows §7 and
Appendix A.7 of [EN 0.9](../PAPER.md). The six-event example below distinguishes
the number of messages from the distribution of those messages across costs.

## Theorem 7C

Assume H1–H5, constant activation and all signs available. An initial message
certifies Q, the activation and verdict, in the actual history. An audit must
identify B, the required stream prefixes. Write a and b for the minimum costs
of Q and B, and d for the minimum cost of B when only the answer Q is supplied.
For each shortest initial message S, the auditor keeps S. The smallest total
cost of identifying B subject to that requirement is K(S).

Fix a < b, δ = b − a, δ ≤ d ≤ b and 0 ≤ U ≤ d − δ. Prescribe the set of excesses
K(S) − b to be exactly {0, …, U}. Theorem 7′(i) gives a minimum of **b + U data
events**. All counts below are conditional on attaining that minimum. Neither
the decision D nor a governance event is a data event.

Let Γ be the family of shortest initial messages, n its size and nⱼ the number
at excess j. Messages are distinct sets of actual signs. Use C for binomial
coefficients. The two verdict classes share the same maximum.

```text
n₀ ≥ 1 + e
nᵤ C(U,j) ≤ nⱼ ≤ C(U,j) C(d − j,δ)       for 0 ≤ j ≤ U
n_min = 2^U + e
n_max = sum of C(U,j) C(d − j,δ) over 0 ≤ j ≤ U
```

Here nᵤ denotes the number of messages of maximum excess U.

| Table 5 | e for nondecreasing verdicts | e for arbitrary Boolean verdicts |
|---|---:|---:|
| δ ≥ 2 | 0 | 0 |
| δ = 1, d < b | d − U − 1 | 0 |
| δ = 1, d = b | d − U − 1 | d − U − 1 |

At the lower endpoint n₀ = 1 + e and nⱼ = C(U,j) for j > 0. A single
nondecreasing rule attains every upper bound at once. Each class admits
a sequence of rules on one order, with a fixed actual cut and required
streams, realizing every integer from its minimum to its maximum.

## Where the bounds come from

At the event minimum, a message of excess U and a cheapest supplement exhaust
the data signs. Indeed, H3 fixes the governance prefix under constant activation.
By H2, the event order already fixes every governance position relative to D.
An auxiliary sign in the supplement would be redundant. One in
the initial message must force a private required position by the projection
argument of Theorem 7′. The corresponding direct sign cannot occur in that message,
where it would be redundant. It must therefore occur in the supplement, where
it would again be redundant. Consequently all signs are direct. Nor can the order already
fix a sign.

Write T for the b boundary signs and X for the U others. A message has excess
|S ∩ X|. A maximum-excess message contains all of X. Apply Lemma 5 once to
obtain an injection φ from X into T, pairing each sign with a sign that implies
it. Let I be the signs in T whose individual reversal preserves Q. We have
φ(X) ⊆ I and U + δ ≤ k = |I| ≤ d. For nondecreasing verdicts a path of
single changes within the verdict class gives k = d. Also k = d when d = b,
because removing one unpaired sign from T leaves only that sign undetermined.

Once φ is fixed, the following two sets recover each shortest message uniquely. The legal choice of φ itself need not be unique.

```text
H = S ∩ X
O = (T ∖ S) ∖ φ(H)
S = H ∪ (T ∖ (φ(H) ∪ O))
```

O has δ elements in I outside φ(H). For each fixed O the allowed H form a
family closed under subsets of X ∖ φ⁻¹(O), since replacing a lower sign by
its partner preserves sufficiency. At least one such family contains X.
When δ = 1 every unpaired i in I forces the pair ({i}, ∅).
These are all the restrictions, up to relabeling, by the converse of Lemma 6.

Each full family contributes C(U,j) messages in layer j, and distinct O give
disjoint messages. For the upper bound choose H in C(U,j) ways and then O
in at most C(d − j,δ) ways. For the minimum, take one full family and only
the other mandatory pairs. When δ = 1 the extra k − U − 1 pairs can be
avoided by choosing k = U + 1 exactly when the class permits that choice.

## Constructing the rules

Take U disjoint chains x < φ(x) and b − U isolated members of T. Put one
event on each required stream. D is incomparable with the data and comes
last in the actual history. The rule on I ∪ X is a disjunction of conjunctions.
For each allowed pair use the signs in H ∪ (I ∖ (φ(H) ∪ O)). For δ ≥ 2 add
the conjunction on I ∖ {i} for every i in I. These longer terms preserve
acceptance after one boundary change without adding shortest messages.
An empty conjunction is true.

If k = d, also require all b − k remaining signs. If k < d, require even
parity of absences on d − k + 1 of the remaining signs and require all
others. This contributes b − k to each separate cost and d − k to the
conditional cost. It appends the same signs to all shortest messages.

Start at the lower endpoint. If k < d, raise it one at a time by moving an
isolated sign i into I and adjusting the parity rule. The new pair ({i}, ∅)
adds precisely T ∖ {i}. At k = d add missing pairs in increasing order of
|H|. This preserves closure and adds one message per step. At the upper
endpoint one can equivalently require all of T ∖ I and at least d − δ of
the d signs in X ∪ (I ∖ φ(X)). The nesting concerns Γ. The accepting cuts
need not be nested, and the construction does not assert that every fixed
order realizes the whole range.

## Counting the six-event families directly

For (a,b,d,U) = (3,4,4,2), use chains x₁ < y₁ and x₂ < y₂, with y₃ and y₄
isolated. Thus I = T consists of the four y signs. The lower and upper
profiles are (2,2,1) and (4,6,2). At the lower endpoint one rule is

```text
(x₁ AND x₂ AND y₃) OR (y₁ AND y₂ AND y₄).
```

At the upper endpoint require any three of x₁, x₂, y₃, y₄. The total count
can be any integer from five to twelve. Here is a separate check of the
joint constraints on the three multiplicities.

- Omitting y₁ or y₂ leaves one possible lower sign. Each of these two
  families has three choices, including the empty family.
- Omitting y₃ or y₄ leaves two lower signs. Each family must contain the
  empty subset, so it has five choices. At least one must be full.

There are 3²(5² − 4²) = 81 labeled families. Every profile satisfies

```text
2 ≤ n₀ ≤ 4,     1 ≤ n₂ ≤ 2,     2 n₂ ≤ n₁ ≤ n₀ + 2.
```

To see sufficiency, choose which n₂ of the two unpaired families are full
and which n₀ − 2 paired families are nonempty. The unpaired families that
are not full each allow zero, one or two singletons. The nonempty paired
families allow zero or one. This supplies each integer from 2 n₂ to
2 n₂ + 2(2 − n₂) + (n₀ − 2) = n₀ + 2. The three inequalities give exactly
18 profiles. In particular (2,2,2) is impossible even though six is an
attainable total.

The [joint-profile note](../supplement/profiles.md) extends this example by giving a criterion for full vectors. Theorem 7C in the article concerns all attainable totals and extremal profiles.

## Reproducing the finite checks

Run from the repository root with Python 3.10 or later and assertions enabled.

```sh
python checks/en-0.9/verify.py --interval
```

| Evidence | Program | Domain or result |
|---|---|---|
| Lower endpoint | `interval_edge.py`, `verify_interval_transversals.py` | 420 direct constructions and 1,430 checks by minimal hitting sets |
| All small labeled orders | `all_orders.py` | D plus one to four data events, including relations to D |
| Five required events, D incomparable | `five.py` | 399,360 normalized cases for (2,3,3,2), six profiles |
| Six events | `six_events.py` | 59,588,608 normalized truth tables with the specified parameters |
| Representation | `interval_families.py` | 120 choices on 12 orders, including the 81 families above |
| Every intermediate total | `spectrum.py` | 2,597 realizations through b = 6 |
| Nested Γ | `nested.py` | 24,100 class-labeled realizations and 23,440 steps through b = 8 |

The [verification guide](../checks/en-0.9/README.md) gives the filters, controls
and reference files. These finite tests check the constructions and their
implementations. Appendix A.7 proves the unrestricted statements.
