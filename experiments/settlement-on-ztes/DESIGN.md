# X30. A settlement whose audit costs three or five comparisons: design and expected values

*Study X30 in the team's shared numbering. This design is committed before the system and the program of
the study. Later changes are listed under [Changes](#changes).*

## 1. Question

Theorem 7″(b) of the article gives the least number of data events for two shortest certificates whose audits differ by
two comparisons with nothing in between. The smallest case has eight data events, and so far it was an abstract
2 × 2 array. Is there an ordinary settlement between machines with this structure, and does ZTES Minimal,
executing it with a change of the rule in the same record, give the costs of the article?

## 2. The settlement

Two metering devices serve one account. For the billing period each device records a **reading** and a signed
**consent** to the charge: four records, each on its own stream and independent of the others. Two kinds of record
summarize them:

* the **receipt** of a device lists the reading and the consent of that device, so it follows both;
* the **closing** of a kind is entered by the register once both devices have delivered that kind, so it follows both.

D is one judgment of the settlement order. The rule in force first is d₁: a signed order with cover. A governing event G
puts d₂ in force: d₁, and both kinds complete. A kind is complete when its closing is recorded or the records of both
devices are. d₂ therefore reads the four records and the two closings. It does not read the receipts.

The relations known in advance are: each receipt and each closing follows its two records. G and D are not
related to anything.

## 3. Executions

The eight data events have 47 possible cuts. With G before or after D this gives 94 cuts of the nine events. For each cut one
execution on a new record: the events of the cut, D, the remaining events, each part in a fixed order that keeps the known
relations. Each record is replayed by R2.

## 4. What is read from the record

The activation is the version of `settlement/criterion` in force at D and the governing event that carried it; the
outcome is the result of the invocation; the cut is the set of events before D; the required streams are `governor` and the
inputs that the active criterion declares. Q is the activation and the outcome, B the activation and the cut on the
required streams. Nothing is taken from the formulas of the article.

From these values alone the program computes, by search over all sets of comparisons, the shortest certificates for Q, the
costs a, b and d, and the total cost of each shortest certificate, for each of the 94 actual cuts. It does so with all nine
signs, with G < D known in advance, and with the signs of the required streams only.

## 5. Expected values

They follow from the article. This study is a repetition by execution, not a test of an open prediction.

* **W1.** In all 94 executions the data events and G are admitted with the same payloads, the cut read from the record is the
  chosen one, and R2 replays the record.
* **W2.** With G after D the activation is d₁ and the order is admitted. With G before D it is d₂, and the order is admitted
  exactly when the four records precede D.
* **W3.** When all nine events precede D, a = b = 3 and d = 2. There are two shortest certificates for Q: G with the two
  closings, which is also an audit certificate, and G with the two receipts. Their totals are 3 and 5.
* **W4.** With G < D known the same cut gives a = b = d = 2 and totals 2 and 4 (Lemma 7 with γ = 1). The eight data events are
  the least possible number, b + 3U with b = U = 2 (Theorem 7″(b)).
* **W5.** With the signs of the required streams only, the closings with G are the only shortest certificate and its total
  is 3 (Proposition 6(b)): the receipts, which the rule does not read, create the gap.

## 6. Procedure

`run.py` writes `results.json` and `runs.csv`; `run.py --check` executes everything again and compares.
`tests/test_settlement_on_ztes.py` runs the check. ZTES Minimal 0.1.5 is the version of `requirements.txt`.

## Changes

None.
