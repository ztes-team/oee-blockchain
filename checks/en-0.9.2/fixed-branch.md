# What changes when the certificate is chosen?

This note accompanies §§1.3, 2.3–2.6, 5.3 and 7 of *Event Order and the Cost
of Auditing Decisions under Evolving Rules* (EN 0.9.2). The [finite checks](README.md)
test two implications of the article. All general arguments are in the article.

## Three tasks with different inputs

Fix a true history, the permitted alternatives, and the available comparisons
with the decision D. Each sign states the actual position of one event relative
to D. The verifier learns nothing from how the issuer chose the signs (H5).
The goal Q is the pair consisting of the activation and the verdict. The
historical basis B determines Q.

1. **A given certificate.** Keep the specified certificate S of Q. Minimize
   the number of distinct signs that establish B while retaining S. The
   optimum K(S) includes S. The number of new signs is K(S) − |S|.
2. **A given instance.** Keep the order, history, sources and rule fixed.
   Vary S over the family Γ of minimum-cardinality certificates of Q.
   Which values of K(S) occur? With a circuit as input, Γ may be implicit
   and exponentially large.
3. **A prescribed set of costs.** Fix the separate minima a for Q and b
   for B, the minimum d for B given only the value of Q, and the desired
   set E of excesses K(S) − b. Seek a single instance realizing all and only
   those excesses. Minimize the number of data events in the stated class
   and then ask which families Γ can occur at that minimum.

## The fixed certificate in Li’s model

[Li (2026), §2](https://arxiv.org/pdf/2606.19401#page=2) considers a disclosure
classifier on sets of fields. Here let the fields be the true available signs Z.
Label T positive exactly when every history agreeing with T gives the actual Q.
This predicate is increasing in T, even when the verdict is nonmonotone as a
function of the event cut. Suppose 0 < a ≤ b < ∞. Use all inclusion-minimal
positive T as entry branches and no defeaters. This atlas represents the
predicate. A set is a robust core at Z exactly when it certifies Q, since
the interval of disclosures above that set includes the set itself.
The smallest cores are Γ. Inclusion-minimal entries need not all have size a.

For [Li’s Definition 2](https://arxiv.org/pdf/2606.19401#page=4), choose any
S in Γ as the specified branch and charge one per field. For each realizable
history h with a different B, let W(h) be the subset of Z whose signs agree
with the actual history. A disclosure T containing S excludes W(h) exactly
when T includes a sign that separates the two histories. Thus the two
formulations have identical feasible disclosures and identical objective
values. La Malfa et al. (2021, [equation (4)](https://www.ijcai.org/proceedings/2021/0366.pdf#page=3))
give the related mandatory-feature formulation. Here alternatives must respect
the order and the admissible domain of cuts.

A single explicit atlas and the same list of worlds suffice for every
choice of S. If only the queries for shortest branches are needed, Γ itself
suffices as an entry list, but that shorter list need not recognize every
sufficient disclosure for Q. For a = 0, K(∅) = b. The test code represents the
empty branch by adding a mandatory zero-cost field also present in every world.

Under H2 or H2′(Z), let C(x) contain all available signs covering boundary
event x. By Theorem 3(a) and Lemma 3, a disclosure establishes B exactly
when it intersects each C(x). The bad worlds may therefore be replaced by
Z ∖ C(x), one per boundary event. These sets of signs need not be realizable
histories. Without the witness condition this replacement may be invalid.
The direct history representation still works.

Li’s Theorem 3 concerns the budget problem with explicit branches and
worlds. The encoding above is a semantic correspondence. It gives no
polynomial bound on listing all shortest branches from a circuit. Theorems
9(C) and 9′ in the article concern that implicit input model.

## A three-event distinction

Take x < y and an isolated z. The decision is incomparable with all three.
Each event has its own required stream. The activation is fixed, all signs
are available, and all six legal cuts are realizable. In the actual history
all three events precede D. In the table an event name denotes its positive sign.

| Rule | Shortest messages in the order shown | Corresponding totals | Excesses |
|---|---|---|---|
| y or z | {y}, {z} | 2, 2 | {0} |
| x | {y}, {x} | 2, 3 | {0, 1} |

Both rules have (a, b, d) = (1, 2, 2). Removing y alone or z alone from
the full cut preserves either verdict. Hence y and z are both mandatory
for the audit even given Q, and together they imply x. For S = {y} both
rows give the same single-branch query and the same answer. Yet only the
second row allows cost variation. The program reports messages in numeric
mask order, so the second row appears in reverse order in the JSON file.

## What the inverse problem adds

For fixed activation, full availability, H1–H5 and (a, b, d) = (3, 4, 4),
Theorem 7′(i) gives the following exact minima. The parameter λ is the
first excess in the final consecutive block of E.

| Prescribed E | U | λ | Minimum data events |
|---|---:|---:|---:|
| {0, 1, 2, 3} | 3 | 0 | 7 |
| {0, 3} | 3 | 3 | 13 |

The two endpoints alone miss this difference. Both cases have δ = 1
and contain zero, so the applicable expression is b + U + 2λ. Requiring
a gap rules out some sequences of single-sign replacements. The lower
bound counts the private required positions that the remaining signs
must force. The constructions attain the bound.

The [six-event census](expected/families.csv) uses a different target,
E = {0, 1, 2}. Here the event minimum is six. Theorem 7C addresses
the possible number of shortest messages at this minimum. The file
exhibits a nested chain from five through twelve. It does not follow that
every profile with such a sum is feasible. For example, (2, 5, 1) violates
the incidence bound n₁ ≤ 2n₀. The [profile note](../../supplement/profiles.md)
treats the separate question of joint multiplicities.
