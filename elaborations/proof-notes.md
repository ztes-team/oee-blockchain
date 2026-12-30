# Notes to the proofs

These notes accompany Appendix A and §10.2 of [the article](../PAPER.md). They hold remarks, examples and one construction
that no proof in the article needs. Terms and letters are those of the article. The numbered examples are recomputed by
[`notes.py`](../checks/examples/notes.py), whose [table](../checks/examples/notes.txt) uses the same numbers.

| Note | Where it belongs | Subject |
|---|---|---|
| [1](#1-a-construction-of-linear-size-for-theorem-7) | Theorem 7, A.7.2 | a construction with a number of events linear in b |
| [2](#2-an-added-source-can-invalidate-h2) | §5.3, A.2 | an added source can invalidate H2′(Z) |
| [3](#3-local-witnesses-for-every-actual-order) | §5.3, S9.2 | H2′(R) for every actual order; transitive reduction |
| [4](#4-the-smallest-case-of-proposition-7) | Proposition 7, A.5 | the supplement falls from three signs to two |
| [5](#5-an-example-of-theorem-5) | Theorem 5, A.5 | (a, b, d) = (3, 5, 4) with totals 6 and 7 |
| [6](#6-the-parameter-λ-and-assumption-h2-in-theorem-7) | Theorem 7′, A.7.3 | why U alone gives too weak a bound; what fails without H2 |
| [7](#7-equal-costs) | Theorems 7″ and 7A, A.7.5 | 29 events for {0, 2, 4, 5, 7}; a relation between components |
| [8](#8-restoring-the-comparison-with-g) | Propositions 7′ and 8′, A.7.7 | construction (ii) with and without the sign of G |
| [9](#9-auxiliary-signs-that-contribute-to-verification) | Theorem 9(C), A.8.3 | hardness with auxiliary signs that verification can use |
| [10](#10-cost-variation-and-shortest-certificates) | Theorem 9′, A.8.4 | the converse encoding; unequal branches |
| [11](#11-both-stages-as-one-optimization-problem) | §10.2 | constrained unsatisfiable subsets after Gamba et al. |

## 1. A construction of linear size for Theorem 7

Construction (i) in Appendix A.7.2 introduces two lower events for every minimal transversal Λ of the family
{Y} ∪ {V_j | j ∈ E}. On each side an element with a smaller index covers everything that one with a larger index covers, so
Λ contains at most one element of X and one of Y. Let t = max E. There are m − t singletons, and in a pair the index from X
is at most t while the index from Y exceeds m − t. For m ≥ 1,

|{Λ}| ≤ m − t + t(d − m + t) ≤ md and N ≤ b + m + 2md.

For E = {m} with d > m all md pairs are needed, so the size is quadratic in the worst case.

A partial order of size linear in b realizes the same a, b, d and E, again with one message per cost. Use two lower events
per condition, as before. The selection from X ∪ Y must meet

* {x_i, y_i} for 1 ≤ i ≤ m,
* {x_i, y_(i+1)} for 1 ≤ i < m,
* {x_(i+1), y_i} for 1 ≤ i < m whenever i ∉ E,
* {y_m} if m ∉ E, and {x_1, y_(m+1)} if 0 ∉ E. In the last case a < b, so d > m and y_(m+1) exists.

At the minimum the first family forces exactly one element per pair. By the second, choosing x_(i+1) requires choosing x_i.
The third prevents the selected part of X from ending at an excluded index, and the last two conditions exclude the full and
the empty part of X whenever their lengths are absent from E. For each j in E the minimum choice takes the first j elements of
X and the elements of Y indexed from j + 1 through m. These exhaust the minima. Each condition meets Y, so the argument of
Appendix A.7.2 gives b, d and K. The event count is

N = b + m + 2(3m − |E|) ≤ b + 7m − 2.

For (a, b, d) = (5, 6, 6) and E = {5} this is 39 events instead of 71. The exact minimum is 21 (Theorem 7′).
For a < b the constructions of Theorem 7′ are linear and optimal. The one above also covers a = b.

## 2. An added source can invalidate H2′

By Lemma 3(i), H2′(Z) passes to every subset of Z. It need not pass to a larger set. Let P have no relations, let the
activation be fixed, let R = {x, u} and V = {x, u, y}, and let the realizable cuts be ∅, {x, y} and {u, y}. For the empty
actual cut, both witnesses required by H2′(R) exist, and D < x and D < u are needed. With the additional source y, the
single confirmation D < y excludes both alternatives. P does not relate y to x or u, so the covering test still asks for two
confirmations. H2′(R) holds and H2′(V) does not.

## 3. Local witnesses for every actual order

Fix R. For the goal J ∩ R and Z = R, the condition H2′(R) holds for every actual order in a nonempty family ℋ if and only if
ℋ realizes all cuts on R that P admits. The condition for every order means that the family of realized ideals is closed
under removing one maximal element and under adding one minimal outer element. The graph of ideals is connected, because
removals lead from every ideal to the empty one, so a nonempty family with this property contains every ideal. Conversely, the
family of all ideals contains every required neighbor. The table checks all families of cuts on three events.

**Transitive reduction.** Suppose a realizable set of comparisons W is given in advance and only its relations may be added to
P. In a finite partial order every relation x < y without an element strictly between x and y must be represented directly,
and these relations generate the whole order ([Aho, Garey and Ullman, 1972](https://doi.org/10.1137/0201008)). It therefore
suffices to add the cover relations of the closure of P ∪ W that do not already follow from P. Each belongs to W, and each is
necessary. This is the direct case of Theorem 3, where W consists of the positions of all required events relative to D. Part
(c) also allows relations outside that list, so different certificates can have different closures and still establish the
same B.

## 4. The smallest case of Proposition 7

In (A1) take k = 2. The only minimum certificates are S = {z₁, z₂} for Q and T = {a₁, a₂, a₃} for B. The supplement costs
three. With the additional relation u₂ < z₁, the larger certificate S ∪ {a₁, a₃} is also sufficient for B, and S needs only
two further comparisons. The total falls from five to four, while a, b, d, S and T stay the same. Once the family of
histories, the sources, the actual history and S are fixed, so is the cost of the supplement.
[Elaboration 7](07-two-step-cost.md) gives larger cases.

**A weaker assumption for Proposition 9.** It suffices that Z ⊆ R, that H2′(R) holds and that b is finite. The witnesses then
require M ∪ N ⊆ Z, and all replacements in Lemma 5 remain allowed.

## 5. An example of Theorem 5

For (a, b, d) = (3, 5, 4) and (L, U) = (1, 2), take one group each of types 1, 2, 4 and 5 from the proof. If the message
contains y from the chain, six comparisons are needed in total. If it contains x, seven are needed.

## 6. The parameter λ and assumption H2 in Theorem 7′

Take (a, b, d) = (5, 6, 6). Five independent chains x_i < y_i and one isolated y₆ give U = 5 on eleven data events. All events
are required and precede D, and the rule asks for all x. Either sign of each chain serves Q, and all six y are mandatory for B
even given Q. The 32 shortest messages have excesses from 0 through 5, one unit for each x selected. Here λ = 0. For E = {5}
the same U comes with λ = 5, and the minimum is 21 events. The bound therefore cannot depend on U alone.

Now keep the eleven events, the actual cut and the verdict, take P empty and admit only the full cut, the cuts omitting one y,
and the cuts omitting one x and one y. A set certifies Q exactly when it meets every pair in X × Y, so it contains all x or all
y. The unique shortest message is X, and single omissions force all y for B even given Q. This realizes E = {5} on eleven
events. H2 fails, and the modified cut used in the projection argument of Appendix A.7.3 may be unrealizable.

The [examples on realizability](../checks/realizability/README.md) keep (a, b, d) = (3, 4, 4)
and show how changing the permitted cuts affects both the gap and the unavoidable
excess. A restriction that removes orders but retains every cut preserves the costs
of cut-dependent goals. Indeed, for each message S the agreement test depends only
on the cut restricted to S. If each cut still has a representative, the possible
values of Q and B after S are unchanged. This argument does not preserve adjacency
between orders (companion §S9.2).

**Local witnesses at the actual cut.** In the [117-cut example](../checks/local-witnesses/README.md)
the required events are A, B, C and T. At least three must precede D for acceptance.
All seven events are incomparable with one another and with D. The only restriction
is that XYZ together before D require at least three of ABCT there. At the full cut
each required event can move past D alone, so H2′(V) holds there. By Lemma 3,
certifying the basis requires all four direct signs. Yet XYZ certifies the decision.
In the notation of Appendix A.7.3 take the message S = XYZ and the empty cut J.
Then C(S) is empty, since P gives no implications. The proposed cut J′ = XYZ is
excluded. This prevents the projection argument even though the boundary test works.

**Number of messages in the construction for a < b.** Each admissible j < λ has a unique shortest message, with one
exception. In the final block, choosing j − λ lower signs on the independent chains yields C(U − λ, j − λ) messages. The
exception is excess zero when δ = 1 and 0 ∈ E. There the d sets T ∖ {y} tie, and the message already counted at zero omits y₁,
so n₀ = d.

## 7. Equal costs

At a = b = d = 7 the set E = {0, 2, 4, 5, 7} needs at least 29 events, because the missing complement of 4 excludes equality
at 28. Combine the 21-event construction for {0, 2, 5} with a four-cycle on eight events that gives {0, 2}. The sums give
exactly E, with six messages, two of them at excess two. Thus 29 is the minimum in both verdict classes.

At equality the data order need not split into separate components. Take two four-cycles, require their edge events, and add
one equality chain e < w and the relation e < x₁ for one auxiliary vertex. Then a = b = d = 5 and N = 18. For B alone the four
y signs and w are mandatory. Given Q, each y can still be omitted alone. The four y signs do not suffice, since the cut with
every edge event, without x₁ and with neither e nor w keeps Q and changes B. One more sign, for example of w or e, suffices
given Q. A certificate for Q must contain w, because e without w would otherwise remain possible. With w fixed the
additional relation costs nothing, and the four choices of sides give excesses 0, 2, 2 and 4.

## 8. Restoring the comparison with G

In (13), d = b and restoring the comparison leaves b unchanged. In the general construction (ii), b must be computed anew. For
(a, b, d) = (3, 4, 2) and E = {1}, the only shortest message without the sign of G consists of two elements of W and one of X,
and with both elements of Y the total is five. With the sign of G available, G and both elements of Y establish B. The new
minimum for B and the new total are both three.

The argument for Proposition 7′ also works in construction (ii), for every E with least element L. A certificate for Q with
fewer than b elements contains some S_j, and its union with T has at least b + j elements. Hence K_t = b + L for t < b − a.

## 9. Auxiliary signs that contribute to verification

The lower bounds for a fixed number q₀ of auxiliary signs in Theorem 9(C) are proved with isolated events. They also hold when
the auxiliary signs can be used. For (i) put each additional vertex above y. Its sign then forces y, while a counterexample
with y absent extends by omitting all new vertices. For (ii) and (iii) replace z by q₀ ≥ 1 incomparable auxiliary vertices,
each above x and y. Each alone forces both positions, but neither x nor y is a boundary event, and none of these signs forces u
or v. No two of them occur together in a shortest message, and the least audit certificate is unchanged. The costs of the
branches and the extension test are therefore unchanged.

## 10. Cost variation and shortest certificates

Appendix A.8.4 turns membership of x in a shortest certificate into cost variation, by adding a required event u with x < u.
The converse also holds. Let all events be required, all signs available, x < u the only relation, and let the verdict F read
u as well. On independent bits z put G(z) = (u ∧ ¬x) ∨ [F(z) = F(1)]. The first disjunct accepts exactly the illegal
assignments, so a set of positive signs certifies G at the all-ones input exactly when it certifies the actual verdict on legal
cuts. The audit boundary consists of all signs except x. A shortest message has excess one exactly when it contains x. It
cannot also contain u, and replacing x by u yields a shortest message of excess zero. Membership of x in a shortest certificate
for G therefore detects variation on this larger family.

**Unequal branches.** Hardness in Theorem 9′ does not depend on ties. Conjoin two disjoint copies of each circuit and add one
independent positive literal to the second side. Then 2c₁ < 2c₂ + 1 exactly when c₁ ≤ c₂.

## 11. Both stages as one optimization problem

For finite b, the constrained optimal unsatisfiable subsets of Gamba, Bogaerts and Guns
([2021, Definition 6](https://doi.org/10.24963/ijcai.2021/191)) accommodate both stages. In a finite encoding of
histories, take independent copies h₁ and h₂ with hard constraints requiring at least one error, Q(h₁) ≠ Q(h₀) or
B(h₂) ≠ B(h₀). An initial choice imposes a true sign on both copies, a supplementary choice only on the second. The
selection constraint requires all hard clauses and every clause of each chosen group, and the two choices keep distinct labels even
when they impose a common clause. With A for the supplement, the formula is unsatisfiable exactly when S establishes Q and
S ∪ A establishes B, because a counterexample for one goal can be paired with the actual history for the other.

Put n = |Z|. Give each initial sign weight n + 2 and each supplementary sign weight one. An optimal solution never selects a
sign twice, and its objective is (n + 2)|S| + |A| = (n + 1)|S| + |S ∪ A|. The union has size at most n, so minimization first
fixes |S| = a and then yields (n + 1)a + K_min.

The optimum does not determine E. Section 7.2 of the article compares a 2 × 2 array with two chains. Both have
a = b = K_min = 2, but only the chains allow a total of three. Adding four isolated, unused auxiliary events to the chains gives
both systems eight signs and the weighted optimum 20. All shortest messages are preserved, because an unused event can keep
its actual position relative to D.
