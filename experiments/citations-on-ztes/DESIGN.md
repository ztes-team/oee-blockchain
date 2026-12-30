# X31. What a citation of the rule is worth to an auditor: design and expected values

*Study X31 in the team's shared numbering. This design is committed before the systems and the program of the study.
Later changes are listed under [Changes](#changes).*

## 1. Question

A consent can state which version of the terms it accepts. A change of the rule can state which objection it answers.
Such a **citation** fixes an order between a change of the rule and a data event: the cited entry was admitted first.

> How many comparisons does an auditor save when consents cite the rule they accept and changes of the rule cite the
> objections they answer?

The article measures the cost of an audit for a given set of known relations. Lemma 7 covers changes of the rule
without known relations to the data, and X30 executed such a change. X29 went through all relations that a verifier
might know between two changes and two acts, but as assumptions, since its system enforced none of them. Here the
relations between rules and data are part of the protocol, are checked at admission, and run in both directions: data
that follow a change of the rule, and a change that follows data.

It also asks a second question. Does it matter to the auditor whether the rule is changed by a governing event, or
whether a fixed criterion reads the terms in force as one more input?

## 2. Why this needs ZTES

* **R1.** A change of the rule and a consent are admitted by the same law into the same record. A citation between
  them can therefore be checked at admission, in either direction. If rules changed through a separate channel, the
  record would hold no event against which to check it.
* **R2.** Every record is replayed, so the citation that the verifier relies on was in fact checked.
* The known relations P are not a schedule chosen by us. They follow from the criteria, and an entry that would
  violate them is refused.

## 3. The scenario

An agent pays an operator for metered data of three parties. The terms change twice in one billing period.

| Event | Stream | Content | Citation |
|---|---|---|---|
| G | `governor` | terms 2 put in force | |
| r₁ | `consent_1` | the first party accepts terms 2 | G |
| o | `objection` | the second party objects to a use of its readings | |
| H | `governor` | terms 3 put in force, in answer to the objection | o |
| r₂ | `consent_2` | the second party accepts terms 3 | H |
| g₃ | `consent_3` | the third party grants its consent | |
| r₃ | `consent_3` | the third party renews it | |
| n | `notice` | the notice of the period | |

D is one judgment of the payment order. The order on each stream is always known: G < H and g₃ < r₃. The loop o < H <
r₂ is the case of interest: an objection leads to a change of the rule, and the change to a new consent.

The criteria of the payment:

* **d₁** (initially): a signed order with cover, and the grant of the third party. It reads `consent_3`.
* **d₂** (after G): the same condition. It reads all five data streams and checks the signature of every entry in
  them.
* **d₃** (after H): d₂, and the consent r₂ of the second party is recorded. In variant C this entry names terms 3.

All signatures are valid, so under d₂ the verdict depends on g₃ alone, although an audit must cover everything that d₂
read.

## 4. Three variants

* **C, with citations.** Consents name the terms they accept, and H names the objection. The criteria admit such an
  entry only if the cited one is in the record. Known relations: G < r₁, o < H, H < r₂. These leave 60 cuts of the
  eight events.
* **N, without citations.** The same events without the references, and criteria that do not look for them. 144 cuts.
* **T, terms as data.** As C, but the payment has one fixed criterion. It reads the terms in force from an ordinary
  stream and applies d₁, d₂ or d₃ accordingly. G and H are then entries of that stream, and no governing event occurs.

## 5. Executions

For C and N, one execution for each of the 144 orders "events of the cut, D, the remaining events", each on a new
record. Under C, 84 of these orders ask for an entry before the one it cites. For T, one execution for each of the 60
cuts of C. A short scenario without r₂ is executed under C for each of its 48 cuts. Together 396 executions, each
replayed by R2.

## 6. What is read from the record

As in X30: the activation in force at D, the outcome, the cut, and the required streams, which are `governor` and the
inputs that the active criterion declares. The stream of the payment itself is left out, since no payment precedes D.
Q is the activation with the outcome, and B the activation with the cut on the required streams. In T, the terms read
at D take the place of the activation. The relations of C are read from the citations in the entries, not from the
program.

From these values alone the program finds by exhaustive search the shortest certificates for Q, the costs a, b and d,
and the total cost of each shortest certificate, for every actual cut and with all signs available.

## 7. Expected values

They were computed from the model of the article, by enumeration of all cuts, before any execution. The study repeats
them by execution. It is not a test of an open prediction, except that W1 and W2 can fail on a running system.

* **W1. The citations are enforced.** Under C exactly 60 of the 144 orders give the chosen cut. In the other 84 the
  entry without its source is refused and leaves no event. Under N all 144 occur.
* **W2. Same data.** Within a variant, whenever the chosen cut occurs, all events are admitted and their payloads do
  not depend on the position of D. R2 replays every record.
* **W3. Three positions of D**, with total costs and the number of shortest messages that lead to them:

| Position of D | | a | b | d | total costs |
|---|---|---|---|---|---|
| before both changes (g₃, r₃, n before D) | C | 2 | 2 | 1 | 2, 3 |
| | N | 2 | 2 | 1 | 2, 3 |
| between them (G, r₁, g₃, r₃, n before D) | C | 3 | 4 | 4 | 4, 5 (three), 6 (three), 7 |
| | N | 3 | 7 | 5 | 7, 8 |
| after all events | C | 2 | 4 | 3 | 4, 5 |
| | N | 3 | 6 | 4 | 6, 7 |

* **W4. The value of the citations over all 60 cuts of C.** The least audit is cheaper by 0, 1, 2 and 3 comparisons in
  12, 18, 24 and 6 cuts. The 12 cuts without a saving are those before G, where d₁ reads only `consent_3`, a stream
  without citations. Once the first change is in force, every cut saves at least one. The decision itself is cheaper by
  one in 8 cuts and never dearer.
* **W5. A wider choice, but never a dearer one.** In 22 of the 60 cuts the shortest messages have more different total
  costs under C than under N, and in none fewer. Still, in each of the 48 cuts after G even the dearest shortest
  message under C costs no more in total than the cheapest one under N.
* **W6. Terms as data.** In the 48 cuts after G, T has the same a, b, d and total costs as C. In the 12 cuts before G
  it needs two more comparisons for the least audit, since a fixed criterion must declare every input that any of the
  terms may need.
* **W7. The short scenario.** Without r₂ and with D between the changes the costs are (3, 4, 4) with totals 4 to 7, on
  five data events. With a constant rule these costs need seven (Theorem 7′). By Lemma 7 they are impossible when the
  changes have no known relation to the data.

## 8. What the study can and cannot show

* It shows that the relations can be enforced at admission by a running system, and what they are worth in one
  scenario.
* A true relation never raises a or b, since it only removes histories. The numbers in W4 are particular to this
  scenario.
* The largest total can rise in other scenarios when a relation is added, because it can create new shortest messages.
  W5 is therefore reported for this scenario and is not a general claim.
* A citation is itself a disclosure. The study counts comparisons and does not weigh what the reference reveals.
* The cost of checking a citation at admission is not measured.

## 9. Files

`systems/terms` (variants C and N) and `systems/terms-as-data` (variant T), each with its own `DESIGN.md`;
`experiments/citations-on-ztes` with `run.py`, `results.json` and `runs.csv`; `run.py --check` executes everything
again and compares; `tests/test_citations_on_ztes.py` runs the check. ZTES Minimal 0.1.5 is the version of
`requirements.txt`.

## Changes

None.
