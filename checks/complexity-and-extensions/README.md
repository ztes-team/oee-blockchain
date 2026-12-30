# Complexity and extensions of the model

*Elaboration 10: Theorems 8 and 9, Proposition 7′ and companion Propositions 12–15 and 12′.
[All elaborations](../../elaborations/README.md).*

Four programs test these statements on small cases, straight from the definitions of §3.4. None found a
violation. The proofs are in Appendix A of the article and in companion §§S5.2–S5.4.

A history is reduced to its cut, the set of events before the decision D. A set of comparisons certifies a goal
when every possible cut that agrees with the actual one on that set gives the goal the same value. Every cost is
a minimum over all sets. The programs import nothing from each other or from the other checks. Their code and
messages use the older words *proof* for certificate and *outcome* for verdict.

## Run it

From the repository root, with Python 3.10 or later:

```bash
python checks/complexity-and-extensions/audit_formal.py --check                     # about 10 s
python checks/complexity-and-extensions/audit_first_proof.py --check                # about 2 s
python checks/complexity-and-extensions/audit_names_and_branches.py --check         # about 2 s
python checks/complexity-and-extensions/audit_supplement_and_existence.py --check   # about 4 s
```

With `--check` a program computes everything again and compares it with the JSON file of the same name. Without it
the program writes that file. `audit_formal.py --only "Theorem 9"` prints one part. Random instances use fixed seeds.

## Theorems 8 and 9 and Propositions 12–15: [`audit_formal.py`](audit_formal.py)

| Part | Statement | Cases |
|---|---|---|
| Theorem 8(a) | with auxiliary sources, a minimum direct certificate for B is a minimum set cover | 119 families of sets over three events |
| Theorem 8(b) | for a nondecreasing rule, a minimum certificate for Q is a minimum hitting set; the test by the least and greatest agreeing cut | 3,134 rules on up to four events |
| Theorem 8(c) | the reduction from ∃x∀y Ψ(x, y), for Q and, after an independent confirmation of admission, for B | 828 formulas, 415 of them true |
| Theorem 8(d) | the dynamic program for additive rules on streams without cross-stream relations equals the exhaustive minimum | 4,000 random instances, 866 of them without a certificate |
| Theorem 9 | the reduction from τ(E₁) ≤ τ(E₂): a, b, d and the least total cost | 68 pairs of labelled graphs with two or three vertices, 54 of them true |
| Proposition 12 | bounds, monotonicity and the value d for a certificate that reveals nothing about B beyond Q | every family of cuts of three events, 417,401 certificates for Q |
| Proposition 13 | weighted costs: the direct certificate, the bounds and the condition for the least total cost to equal b | 3,384 cases with random weights |
| Proposition 14 | partially ordered histories have exactly the cuts of the linear extensions | 241 orders, 3,305 histories |
| Proposition 15 | the minimum joint certificate for two decisions | 18,150 cases |

Two counts show that a condition is needed. Without the condition of Proposition 12(b) monotonicity fails in 512
cases, and [`audit_formal.json`](audit_formal.json) keeps the first counterexample. Without the condition of
Proposition 13(c) the least total cost exceeds b in 55 cases.

A separate program checks Theorem 8(d) with a governance contribution:
[`supplement/governance_dp.py`](../../supplement/governance_dp.py).

## Longer initial messages: [`audit_first_proof.py`](audit_first_proof.py)

The excess of Theorems 4–7 concerns a shortest message. Proposition 7′ asks what remains when the message may be
longer. A partial allowance can change nothing: the whole excess can persist until the message may be as long as a
minimum audit certificate.

| Part | Statement | Cases |
|---|---|---|
| Proposition 7′ | with a message up to t comparisons longer than the shortest, the least total cost does not grow with t, and it is b once t = b − a | 20,000 random families of cuts of up to five events |
| | in construction (ii) of Theorem 7 it stays at b plus the least excess for every t < b − a | all 120 choices of (a, b, d, E) up to b = 4 |
| | in construction (i) with E = {m}, so under H2, it stays at a + d for every t < b − a | all 84 triples with a < b and m > 0 up to b = 8, 33 of them also by search over every set of comparisons |
| Theorem 9 | the reduction from τ(E₁) ≤ τ(E₂) with H2 and a rule that asks for a set of events before D | 20 pairs of graphs with two or three vertices, 14 of them true |
| Theorem 8(a) | a minimum certificate for B is a minimum cover also when the covered events themselves may be confirmed | 80 families over three events |
| Proposition 12 | a certificate that discloses less about B can have an equally long supplement | one chain of four events |

## Hidden contents and branches: [`audit_names_and_branches.py`](audit_names_and_branches.py)

B can be checked from the names, the order and the streams that each activation declares. The verdict cannot. A
certificate belongs to the branch in which the block of the decision is final (companion §S5.2).

| Part | Statement | Cases |
|---|---|---|
| Proposition 12′(a), (b) | under H2 the certificates for B are the same for every evaluation of the prefixes; the verdict follows from B and reads only its prefixes; b − a ≤ d | 3,000 random systems of up to six events, two evaluations each |
| | the certificates for Q do depend on the evaluation | they differ in 1,564 of the 3,000 |
| | once the verifier knows that the instruction was accepted, the certificates for B depend on it too | they differ in 1,237 of the 3,000 |
| Proposition 12′(c) | an injective renaming of the events keeps a, b, d and every total cost | 3,000 random systems |
| Branches | the same events on two branches have the same length and weight, and may differ in Q | 21,812 pairs of branches, 16,753 with another Q |
| | a certificate for B from direct sources holds on the other branch exactly when B is the same | 41,239 certificates |
| | a certificate for Q may fail although Q is the same | in 5,059 pairs some certificate does |
| Finality | the prefix that ends with D fixes the sign of every event | 872 orders of up to five events |

## Conditions and a known lower bound: [`audit_supplement_and_existence.py`](audit_supplement_and_existence.py)

| Part | Statement | Cases |
|---|---|---|
| Theorem 8(c) for B | with no relations in P, one activation and every event on its own required stream, a minimum certificate for B after a confirmed admission is a minimum defining set of the actual cut among the satisfying assignments | 1,196 solutions of 400 formulas with clauses of three literals |
| Theorem 8(c) for Q | the same number is the minimum for Q under the rule that accepts the actual cut and every cut that does not satisfy the formula | the same solutions |
| Proposition 12(b) | fewer possible bases, in the sense of inclusion, never make the supplement more expensive; a certificate that excludes no basis beyond Q needs exactly d | 73,987 pairs of certificates and 5,161 purpose-limited certificates in 1,500 random systems |
| | the number of possible bases does not decide the cost | in 3 of the 1,500 systems a certificate that leaves fewer bases has a more expensive supplement |
| Theorem 9 | b is finite exactly when all allowed comparisons together establish B; then a ≤ b, b − a ≤ d ≤ b and every supplement exists | 6,000 random systems, with b infinite in 3,057, and in 1,326 of these a is finite |

**Inclusion and number.** The verdict is constant; x₁ < x₂ < x₃ < x₄ is one stream, y and z are on streams of their
own, and all of them precede D. The certificate {y, z} leaves five possible bases and needs one more comparison. The
certificate {x₄} leaves four and needs two. Neither set of bases contains the other.

**The condition of Proposition 12(b).** The possible cuts are {x}, {y} and {z}, the contract requires x, and only y
and z may be confirmed. After D < z both values of the basis are still possible, as before it, and yet the supplement
costs one comparison and not two.

**The known lower bound.** Hatami and Maserrat (2005, Theorem 4,
[doi:10.1016/j.dam.2005.03.004](https://doi.org/10.1016/j.dam.2005.03.004)) prove that it is Σ₂ᵖ-complete to decide
whether a satisfying assignment of a 3CNF formula has a defining set of at most k literals. Both lower bounds of
Theorem 8(c) follow from it, so neither is new. Theorem 8(c) adds the translation to comparisons with a decision and
the membership in Σ₂ᵖ for an arbitrary partial order P, several activations and restricted sources.

**Limits.** The checks test statements and reductions on small cases. They say nothing about membership in a
complexity class.
