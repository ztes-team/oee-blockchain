# The paper and this repository

This page maps the current manuscript to the code. It is the one place to update when the manuscript
gets a new version; the other pages describe the code and refer to sections by number.

**Current manuscript:** version 1.30 (25 December 2026), *Minimal Evidence of Event Order for
Deterministic Agents under Evolving Rules*, in preparation, in Serbian. Versions 1.29 and 1.30 keep
every section and table number of version 1.28; version 1.30 adds §4.3.16 (Theorem 8, computational
complexity), Proposition 11 and Corollary 4 in §5.5, and Table 26 in Appendix D. Versions up to 1.27 were titled
*Deterministic Admission and Minimal Evidence of Event Order for M2M Payments on Blockchains with
Evolving Rules*. The base paper is cited by version 8 (all versions:
https://doi.org/10.5281/zenodo.20474341).

## Scope

The paper asks how much evidence of event order a verifier needs to establish on which history a
decision was made. The results do not depend on the kind of decision. They hold for any system in
which a deterministic criterion admits proposals into a shared record, rules change only by admitted
governing events, events belong to named local streams, a contract names the prefixes a decision
rests on, and the verifier knows only part of the order between streams (manuscript §1.4). Machine-to-
machine payment on a blockchain is the worked domain; Table 18 (§5.5) maps the elements of the model
to access control and to tool-using agents. The least cost of a goal measures how much order
information its purpose requires, which gives a technical measure of the data minimisation principle
of the GDPR, Art. 5(1)(c); the paper does not claim legal compliance.

## Sections and tables

| Manuscript 1.28–1.30 | What it states | Where in this repository |
|---|---|---|
| §1.1 | One order, two grounds with the same outcome | Fabric case C1: [`fabric/cases/C1.json`](fabric/cases/C1.json), chaincode `consent` |
| §§3.3, 4.8, Table 14 | The debit contract and a change of rule carried by an event | [`systems/debit-rule-change`](systems/debit-rule-change/DESIGN.md); Fabric case C6, chaincode `debit` |
| §§4.2–4.3 | Sufficiency of an extract, least costs, the two-step cost | [`checks/`](checks/README.md): `evidence.py`, `extensions.py`, `audit.py`, `bounds.py`, `sharpness.py`, `joint_prices.py`, `cost_sets.py`, `audit7.py`, `audit9.py` |
| §4.5 | Forming and checking the extract; the same block and a late change of rule | Fabric case C5 |
| §§4.7.1–4.7.9 | Exhaustive check of the payment model (355 orders) | `checks/`: `verify.py`, `criteria.py`, `evidence.py` |
| §4.7.7 | Renewal of consent for the same order | `criteria.py`; Fabric case C2 |
| Table 13 | Cost of supplementing the shortest proofs of Q, 170 pairs with d = 1 | the supplement's README, section *Kako ponoviti Tabelu 13*; Fabric case C3 |
| §§4.9.1–4.9.4, Tables 15, 16, 23 | The two experiments on ZTES Minimal and which families of cuts force an excess | [`experiments/order-evidence`](experiments/order-evidence/README.md) (study X4); `checks/`: `ztes_m2m.py`, `ztes_order.py`, `cut_families.py`, `audit10.py`; Fabric case C4 (Table 15) |
| §4.10, Table 17 | Verification on Hyperledger Fabric | [`fabric/`](fabric/README.md) (study X23), [`fabric/REVIEWING.md`](fabric/REVIEWING.md) |
| Appendix B, Table 19 | Reproducibility of the finite checks | [`checks/README.md`](checks/README.md), `verify.py` |
| Table 20 | Four orders that attain the upper bounds at b = 4 | `sharpness.py` (`trojke.csv`) |
| Table 21 | The six pairs of extreme costs for a = 3, b = 5, d = 4 (Theorem 5) | `joint_prices.py` |
| Table 22 | Realisable sets of costs for b from 0 to 5 (Theorem 7) | `cost_sets.py` (`brojevi.csv`), `audit7.py` |
| §5.5, Table 18 | Transfer to other domains | text only; the [cold-chain probe](experiments/cold-chain/README.md) is a small example outside payments, not part of the paper |
| §4.3.16, Theorem 8 | Finding a least proof is NP-hard when the histories are given as a list | text only (a reduction from minimum hitting set) |
| §5.5, Proposition 11, Table 26 | Transfer to any system with the properties of §1.4; the assumptions of each result | text only |
| §5.5, Corollary 4 | Purpose limitation and readiness for audit | [`experiments/purpose-limitation`](experiments/purpose-limitation/README.md) (study X24) |
| §§4.10, 5.4 | What a verifier receives from a Fabric ledger | [`experiments/fabric-disclosure`](experiments/fabric-disclosure/README.md) (study X25) |
| Data statement | Where the archive, the Fabric recordings and the reviewer's guide are | this repository |

## Table numbers in earlier versions

Frozen material keeps the numbers of the version it was written for: the supplement and its review
(`checks/supplement-v1.25`, `checks/review-v1.25`), and the registered designs
(`experiments/order-evidence/DESIGN.md`, `fabric/DESIGN.md`).

| Versions 1.25 and 1.26 | Version 1.27 | Versions 1.28–1.30 | Table |
|---|---|---|---|
| 1–16 | 1–16 | 1–16 | unchanged |
| — | 17 | 17 | Cases executed on Hyperledger Fabric |
| — | — | 18 | Elements of the model in three domains |
| 17 | 18 | 19 | Procedure of the exhaustive check for the basic model |
| 18 | 19 | 20 | Four orders that attain the upper bounds at b = 4 |
| 19 | 20 | 21 | The six pairs of extreme costs (Theorem 5) |
| 20 | 21 | 22 | Realisable sets of costs (Theorem 7) |
| 21 | 22 | 23 | Cost of checking the second transfer by the number of admitted cuts |
| 22 | 23 | 24 | From the conditions of execution to the check of one debit (Appendix C) |
| — | — | 25 | Notation (Appendix D) |
| — | — | 26 (from 1.30) | The assumptions of the main results (Appendix D) |

Version 1.28 also added §1.4 (scope and domain independence), so §§1.4 and 1.5 of earlier versions
are now §§1.5 and 1.6; every other section keeps its number.
