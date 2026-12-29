# Elaboration 1. Payment model

*Companion §S2.1 gives the model, the number of partial orders and the statement that every order is
realizable. This page adds the argument for that statement, the procedure of the enumeration and what
varies from order to order. [All elaborations](README.md).*

*Programs: `verify.py` and `audit.py` in [`checks/supplement-v1.25`](../checks/supplement-v1.25/README.md).
Data: `results.json`, `audit-results.json`, `preseci.csv`, `svedoci.csv`.
The data write B for Ā.*

## The model

An instruction for 30, an initial balance of 40, an unused number and a valid signature of the payer are fixed.
G replaces rule d1 with d2 and H replaces d2 with d3. A records the payee's consent to this instruction and
Ā revokes it. D is the attempt. Let p and s be the numbers of events of the governance stream and of the
consent stream before D. The verdict is

    F(p, s) = (p = 0) or (p = 1 and s = 1).

Rule d1 does not ask for consent, d2 does, and d3 stops the debit. Activation d2 requires both streams. The
activations d1 and d3 require only the governance stream, so the variable part of the basis B is (p, s) for
p = 1 and (p, ⊥) otherwise.

## Why every order is realizable

H2 asks that every order of L(P) can happen and gives the same extract. In this model it can.

On a common valid prefix the authorizations, the initial values of the registries and the input bound to
the call are already fixed. All three versions of the rule use the same realization, which returns the
same candidate whether or not consent is present. G and H have a separate authorization for governance,
A and Ā for changing the registry, and revocation is possible after a debit too. None of the four
external changes reads the balance or the verdict of D.

Take any order that keeps G before H and A before Ā, and read it from left to right. Each external change
finds the local prefix it needs and can be admitted. At D the candidate is evaluated on the record as it
then stands. If it is accepted, the balance falls and the key is used. If it is rejected, no debit is written. Either
way the remaining external steps stay possible. By induction on the length of the part already read, the
order is an execution.

The extract of that execution publishes the local names and contents of G, H, A and Ā, a mark of the
attempt with the same instruction, and chosen true relations of P. It does not disclose the full address, the
verdict, the last balance or the duration. All completions in L(P) therefore give the same extract, and
H2 holds for the basic experiment. This is a construction in the semantic model: for a concrete report
format, visibility has to be checked again.

## The enumeration

The local orders G < H and A < Ā leave 5!/4 = 30 complete orders. For each of the other eight pairs of
events one of two directions or no relation is chosen: 3⁸ = 6,561 combinations. Discarding cycles and
merging equal transitive closures leaves 355 partial orders. They give 997 pairs of an order and a
realized cut; with the 16 subsets of {G, H, A, Ā} as sets of confirmations, 15,952 choices.

| Step | Enumeration | Compared with |
|---|---|---|
| 1 | Generate the permutations of G, H, A, Ā and D with G < H and A < Ā; read the changes up to D. | Version, consent, verdict, basis and cut are stored. |
| 2 | For each acyclic order keep the permutations that agree with it. | The test of the conjunction (Lemma 1); for every observation that varies, an adjacent swap that changes it. |
| 3 | Group permutations with the same cut only after their observations are found equal. | For every actual cut, equality of bases against equality of the cuts on R (Theorem 1). |
| 4 | For each set S keep the cuts that agree with the actual one on S; when admission is known, drop the rejections. | Constancy of B against the covering of M and N (Theorem 3); for S inside R, the necessity of each boundary event. |
| 5 | By increasing size find all minimum certificates for B and the minimum size for F. | The inequality of costs; the same for the additional events X and Y of the control stream. |

`verify.py` reads the changes in their order; `audit.py` builds the orders by a different procedure and
reaches the same numbers without importing it.

## What the extract already decides

Companion Table S5: of the 355 partial orders, how many give the same answer in every completion.

<!-- table: answers -->
| Question | Always yes | Always no | Depends on the order |
|---|---|---|---|
| Are d2 and consent both in force at D? | 9 | 166 | 180 |
| Is the instruction for 30 accepted under the governing rule? | 74 | 81 | 200 |

In 15 of the 74 partial orders that guarantee acceptance the activation stays undetermined.
[`svedoci.csv`](../checks/supplement-v1.25/svedoci.csv) lists for each a pair of completions that differ
only in the order of D and G; in all 15 the first is accepted under d1 and the second under d2.

## What varies

For each observation, the number of orders in which it is not the same in every completion:

<!-- table: varies -->
| Observation | Orders in which it varies |
|---|---|
| the cut | 280 |
| the basis B | 234 |
| the version of the rule | 205 |
| the verdict F | 200 |
| d2 and consent in force | 180 |

Whenever an observation varies, some swap of D with a neighboring event changes it. The numbers answer
different questions and are not to be added.

## Check it

```bash
python checks/run.py --only verify audit
```
