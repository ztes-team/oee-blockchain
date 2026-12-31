# X34. Two horizons, one for a partner and one for an auditor: design and expected values

*Study X34 in the team's shared numbering. This design is committed before the system and the program of the study.
Later changes are listed under [Changes](#changes).*

## 1. Question

A decision over a blockchain is judged on a history. The calculus of execution keeps this history and lets every admission
be judged again on it. A business partner and an auditor usually see less. What each of them may see is a rule of the
system, set by its purpose and by data protection. Two designs follow from that rule.

> What is the least that a **partner** must see to accept the decision, and what must an **auditor** see in addition to
> reconstruct the basis of the decision, all of it or a part?

The article answers this for a full audit, when both may receive comparisons from the same set. This study adds two cases.
The partner may be permitted less than the auditor, and the audit may ask for a part of the basis only.

## 2. The scenario

An agent orders a payment of 30. The rule changes once. The payee's register holds a grant of consent and a renewal, and
the payer's account receives two credits. A periodic statement closes the period.

| Event | Stream | Content | Order known to both recipients |
|---|---|---|---|
| G | `governor` | rule d₂ replaces rule d₁ | before S, which cites it |
| A, C | `consent` | the grant, the renewal | A before C; C before S, which cites it |
| K₁, K₂ | `account` | credits of 40 and 20 | K₁ before K₂; K₂ before S, which cites it |
| S | `statement` | cites G, C and K₂ | |
| D | `payment` | one judgment of the order | nothing |

* **d₁** needs an order with a free number, cover and the owner's signature. It reads `account`.
* **d₂** also needs a consent in force, that is, a last act that is a grant. It reads `account` and `consent`.

No rule reads the statement. It is an auxiliary source: the comparison S < D settles all other positions at once.

**The horizons.** Partner and auditors are abstractions of the same system. All of them know the contents of the four
streams, the order within each stream and the citations of the statement. They do not read `payment`. The order of an event
and D reaches them only as an admitted comparison.

| Abstraction | Receives | Decides when |
|---|---|---|
| `partner` | the comparisons of `message` | every history compatible with them has one value of Q, the rule in force and the verdict |
| `consent_auditor` | those of `message` and `supplement` | the same holds for Q with the prefix of `consent`, if the rule in force reads it |
| `auditor` | those of `message` and `supplement` | the same holds for the whole basis, Q with the prefixes of `consent`, if read, and of `account` |

Until then each has no candidate, and its invocation is Pending. The consent audit is the one that a data protection officer
may need. It leaves open which credits covered the payment.

**The permissions.** The criterion of `message` admits a comparison only if it is true and its stream is permitted for the
partner. The criterion of `supplement` does the same for the auditors. A wider permission is a change of the criterion, and
the authority `privacy` puts it in force by an event (R1).

## 3. Executions

* **Part A, the decision.** One execution for every order of the seven events that keeps the known order, 210 in all.
* **Part B, the messages.** Three regimes of permission, for the partner and for the auditors: every stream for both;
  every stream but `statement` for both; every stream but `statement` for the partner and every stream for the auditors.
  In each regime, for each cut at which the payment is admitted, for each shortest certificate for Q and for each of the
  two audits, one execution. It records the events, sends the certificate one comparison at a time and then a least
  supplement, and invokes the three recipients after every comparison.
* **Part C, a permission that is too narrow.** The partner may see the order of `governor` and `consent` only. For each
  such cut the issuer sends all permitted comparisons and tries one on `account`. Then `privacy` widens the permission to
  `account`, and the issuer sends the first credit that suffices.

R2 replays every record.

## 4. What is read from the record

The rule in force at D is the active version of `payment/criterion`, the verdict the result of its invocation, and the cut
the events before D. The required streams are the inputs that the active criterion declares, without `payment` itself, and
`governor`. Q and the basis follow from these. The findings of the recipients are the payloads of their events.

From the values of Q and the basis at the cuts the program computes, by exhaustive search over the 64 sets of comparisons,
the least costs for every pair of permissions Z₁ ⊆ Z₂ of single events, 729 pairs.

## 5. Notation

a is the least size of a certificate for Q within Z₁. For an audit T, b is the least size of a certificate for T within Z₂.
For a shortest certificate S for Q within Z₁, K(S) is the least size of a certificate for T within Z₂ that contains S.

## 6. Expected values

The statement tested in W2 has a proof (Proposition 8″ of the article). The numbers of W3 to W5 were computed from the model of
the article, by enumeration of all cuts, before any execution. The study repeats them by execution.

* **W1. The scenario.** The 210 executions give 19 cuts. The payment is admitted at 11 of them. Q and the basis depend on the
  cut only.
* **W2. The bounds.** For all 729 pairs of permissions, all 19 cuts and both audits: a certificate for Q exists within Z₁
  exactly when Z₁ is one, and the same holds for T and Z₂. Whenever both exist, max(a, b) ≤ K(S) ≤ a + b. If Z₁ = Z₂, then
  a ≤ b and K(S) ≤ 2b. The consent audit never costs more than the full audit.
* **W3. With different permissions the bound 2b fails.** It fails in 25 of the 1,683 cases of the consent audit in which both
  certificates exist, and in 25 of the 1,382 cases of the full audit.
* **W4. All events before D.** The shortest certificates for Q and the totals K(S):

| Regime | a | shortest certificates for Q | consent audit: b, totals | full audit: b, totals |
|---|---|---|---|---|
| every stream for both | 1 | S | 1, total 1 | 1, total 1 |
| no comparison with S | 3 | G with A or C and with K₁ or K₂ | 3, totals 3, 3, 4, 4 | 3, totals 3, 4, 4, 5 |
| S for the auditors only | 3 | the same four | 1, totals 3, 3, 4, 4 | 1, totals 3, 4, 4, 4 |

* **W5. Part B has 126 executions**, for 19, 22 and 22 pairs of a cut and a shortest certificate in the three regimes.
* **W6. A recipient decides exactly when its horizon suffices.** In Part B `partner` is Pending after every comparison of the
  message but the last and is admitted after the last. The auditor to whom the supplement is addressed is Pending until its
  last comparison and is admitted then. Every finding equals the value read from the record of the decision.
* **W7. A permission that is too narrow.** In Part C the comparison on `account` is refused and leaves no event, and `partner`
  stays Pending at all 11 cuts. After the event of `privacy` one more comparison lets it decide.

## 7. What the study can and cannot show

* It shows that the two recipients can be specified as abstractions whose horizons are set by criteria, and that they
  wait and decide as the article says.
* The numbers belong to one scenario. The general bounds rest on the proof.
* The study takes the events that the recipients know as given and counts comparisons. Which events to show at all is a second
  part of the design of a horizon and is not measured.
* A comparison on `consent` discloses more or less according to its content. The study does not weigh this, and it does not
  assess legal compliance.
* All three recipients read one record here, and their declared horizons keep them apart. Protecting the rest of the record
  from them is a matter of access control outside the study.

## 8. Files

`systems/two-horizons` with its own `DESIGN.md`; `experiments/two-horizons` with `run.py`, `results.json` and `runs.csv`;
`run.py --check` executes everything again and compares; `tests/test_two_horizons.py` runs the check. ZTES Minimal 0.1.5 is the
version of `requirements.txt`.

## Changes

None.
