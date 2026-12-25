# Elaboration 1. The payment model and its 355 orders

*Paper: §4.7.1. The paper gives the model, the number of orders and the statement that every order is
realisable. This page adds the argument for that statement, the procedure of the enumeration and what
varies from order to order. [All elaborations](README.md).*

*Programs: `verify.py` and `audit.py` in [`checks/supplement-v1.25`](../checks/supplement-v1.25/README.md).
Data: `results.json`, `audit-results.json`, `preseci.csv`, `svedoci.csv`.*

## The model

An order of 30, an opening balance of 40, an unused number and a valid signature of the payer are fixed.
G activates rule d2 in place of d1, H activates d3 in place of d2; A gives the payee's consent to this
order and B revokes it. D is the attempt. Let p and s be the numbers of events of the governing stream
and of the consent stream before D. The outcome is

    F(p, s) = (p = 0) or (p = 1 and s = 1).

Rule d1 does not ask for consent, d2 does, d3 stops the debit. Activation d2 requires both streams, d1
and d3 only the governing one, so the variable part of the history B is (p, s) for p = 1 and (p, –)
otherwise.

## Why every order is realisable

H2 asks that every order of L(P) can happen and gives the same extract. In this model it can.

On a common valid prefix the authorisations, the initial values of the registers and the input bound to
the call are already fixed. All three versions of the rule use the same realisation, which returns the
same candidate whether or not consent is present. G and H have a separate authorisation for governing,
A and B for changing the register, and revocation is possible after a debit too. None of the four
external changes reads the balance or the outcome of D.

Take any order that keeps G before H and A before B, and read it from left to right. Each external change
finds the local prefix it needs and can be admitted. At D the candidate is judged on the record as it
then stands. On success the balance falls and the key is taken; on refusal no debit is written. Either
way the remaining external steps stay possible. By induction on the length of the part already read, the
order is an execution.

The extract of that execution publishes the local names and contents of G, H, A and B, a mark of the
attempt with the same order, and chosen true relations of P. It does not disclose the full address, the
outcome, the last balance or the duration. All completions in L(P) therefore give the same extract, and
H2 holds for the basic experiment. This is a construction in the semantic model: for a concrete report
format, visibility has to be checked again (paper, §3.5).

## The enumeration

The local orders G < H and A < B leave 5!/4 = 30 complete orders. For each of the other eight pairs of
events one of two directions or no relation is chosen: 3⁸ = 6,561 combinations. Discarding cycles and
merging equal transitive closures leaves 355 partial orders. They give 997 pairs of an order and a
realised cut; with the 16 subsets of {G, H, A, B} as sets of confirmations, 15,952 choices.

| Step | Enumeration | Compared with |
|---|---|---|
| 1 | Generate the permutations of G, H, A, B and D with G < H and A < B; read the changes up to D. | Version, consent, outcome, history and cut are stored. |
| 2 | For each acyclic order keep the permutations that agree with it. | The test of the conjunction (Lemma 1); for every observation that varies, an adjacent swap that changes it. |
| 3 | Group permutations with the same cut only after their observations are found equal. | For every actual cut, equality of histories against equality of the cuts on R (Theorem 1). |
| 4 | For each set S keep the cuts that agree with the actual one on S; when admission is known, drop the refusals. | Constancy of B against the covering of M and N (Theorem 3); for S inside R, the necessity of each boundary event. |
| 5 | By increasing size find all shortest proofs of B and the least size for F. | The inequality of costs; the same for the additional events X and Y of §4.6. |

`verify.py` reads the changes in their order; `audit.py` builds the orders by a different procedure and
reaches the same numbers without importing it.

## What the extract already decides

The paper's Table 5: of the 355 orders, how many give the same answer in every completion.

<!-- table: answers -->
| Question | Always yes | Always no | Depends on the order |
|---|---|---|---|
| Are d2 and consent in force at D? | 9 | 166 | 180 |
| Does the order of 30 pass under the rule in force? | 74 | 81 | 200 |

In 15 of the 74 orders with certain admission the version of the rule stays undetermined.
[`svedoci.csv`](../checks/supplement-v1.25/svedoci.csv) lists for each a pair of completions that differ
only in the order of D and G; in all 15 the first is admitted under d1 and the second under d2.

## What varies

For each observation, the number of orders in which it is not the same in every completion:

<!-- table: varies -->
| Observation | Orders in which it varies |
|---|---|
| the cut | 280 |
| the history B | 234 |
| the version of the rule | 205 |
| the outcome F | 200 |
| d2 and consent in force | 180 |

Whenever an observation varies, some swap of D with a neighbouring event changes it. The numbers answer
different questions and are not to be added.

## Check it

```bash
python checks/run.py --only verify audit
```
