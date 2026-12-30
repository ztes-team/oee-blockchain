# Elaboration 6. Minimum evidence and comparison of goals

*Sections 4, 5 and 6.1 of the article state and prove the results; this page says on which finite cases each was checked, by
which procedure, and what the counts are. [All elaborations](README.md).*

*Programs: `audit.py`, `criteria.py`, `evidence.py`, `extensions.py`, `bounds.py`. Data: the file
`<program>-results.json` of each.*

## Theorem 3 and Lemma 3

`audit.py` generates the orders by a procedure of its own. For each of the ten pairs of five labeled elements
one direction or no relation is chosen. Of the 59,049 relations, a direct test of transitivity leaves 4,231
strict partial orders. One element is D; the other four have no roles in advance. After all 120 permutations
of each order are checked there are 13,618 pairs of an order and a cut. For each, all 16 subsets R are
considered, the empty one included.

For each of the 217,888 triples (P, J, R) the sets S that distinguish the actual cut on R from every other are
found directly. 3,486,208 sets S were examined, and as many permitted sets Z. Covering gave the same answer as
the direct check every time. The unique direct minimum and the sum of two minima in Theorem 3(c) were checked
too, with the cases in which no certificate exists: in 1,391,730 a set from Z does not suffice even with all of Z. In
92,272 there is more than one optimal set.

For Lemma 3, 219 orders on three events and D are considered, with every nonempty subfamily of the possible
cuts. Orders with the same cut can be grouped, because the goal and the available comparisons are functions of
the cut. For each family the actual J, the required R and the permitted Z vary. In 197,930 of the 284,160
instances covering was exact for every S inside Z, and in all 284,160 condition (2) recognized correctly
whether that equivalence holds.

For the payment model the results of single cuts of [Elaborations 1–3](README.md) are compared independently.
For the 475 accepted pairs all sufficient sets by (1) are compared, after filtering, with all sets that cover
the boundaries; for P and P⁺ separately, the two families agree exactly when (2) holds.

## Propositions 1–3 and Theorem 2

`criteria.py` compares all sufficient sets for B and Q on 127,616 combinations of a function, an order, a cut and
a set of confirmations. Separately it tries every permitted swap of D with its right neighbor, and a third
procedure checks that the parity sum of Proposition 2 is constant at each activation. A further control keeps
the activation fixed and takes R = V for three events and D: on 219 orders and every Boolean function of the
possible cuts, 2,048 pairs and 71,040 tests, the three tests always agree. In 438 pairs all sufficient sets
coincide, in 12 more only the minima.

`evidence.py` builds orders as intersections of complete rows. For 219 orders on G, x, y and D, before and after
the change G any subset of the two data streams may be declared; G is always required. That gives 16
declarations for each order, 3,504 configurations.

* For an observation Y that depends on the basis, all partitions of the realizable bases by equality of
  answers are tried: 18,000, of which 9,354 have more than two values of Y. Both conditions of Proposition 1
  hold in 5,375, and neither in the others.
* For Q, 17,292 Boolean functions F on the realizable bases. Adjacent swaps, parity and the comparison of
  all sufficient sets, for all sources and for direct ones, always give the same verdict, positive in 9,792. In
  a configuration with k realizable activations exactly 2^k functions satisfy the condition.

## Proposition 4: families that are not all of L(P)

All 255 nonempty families of cuts of G, x and y are tried with the 16 declarations. Edges are determined by
looking for a third cut in each interval. On 59,990 partitions by Y the test of Proposition 4 always agrees with
the exhaustive check; the families of certificates are equal in 12,475. For 44,084 Boolean functions each of the two
projection tests of companion §S9.2 gives the answer of the enumeration in its regime of sources.

With a constant activation and three required events, 255 families and all 6,560 Boolean functions on them were
checked again. In 209 families two functions preserve every certificate for the basis, in 46 none.

## Corollary 2, Lemma 4 and Propositions 5 and 6

**Corollary 2.** All 1,420 pairs with a nondecreasing triple of [Elaboration 5](05-change-of-rule.md). Separately,
for 219 orders on three events and D with a constant activation and each of the eight sets of required events,
every nondecreasing function on the realizable projections: 4,743 cases, in all of which the condition on
varying positions agrees with all certificates in both regimes of sources; the families coincide in 2,479. With the
declarations that change at G, 12,700 of the 17,292 functions are nondecreasing at each activation; in 7,480 of
them all three statements of the corollary hold, in the others none.

**Lemma 4.** Three events and all choices of Z. Relative to the actual cut each of the seven nonempty differences
may be missing, keep B, change only B, or change B and Y: 8 · 4⁷ = 131,072 configurations. Test (3) and the
direct comparison of the families always agree. The families are equal in 75,645; in 54,901 of those both are
empty, in 20,744 a sufficient set exists.

**Propositions 5 and 6.** The same configurations, with Y in the role of Q; only the relation that B determines Q
is used. In 83,840 no certificate for B from Z exists. For the 47,232 with a finite cost, 56,952 minimum certificates for Q
were examined, and for each every set of new confirmations, independently of the minimum over T in (4). Both
bounds hold, and so does the condition for equality with δ. In 4,434 configurations the supplement depends on
the message chosen; in 72 none reaches δ.

**Direct sources.** For three required events, a constant activation and Z = R = V, all 8,880 choices of an order,
an actual cut and a Boolean verdict under H2. There is always a minimum certificate for Q inside the least certificate for
the basis; in 744 there is also one outside it. For all 4,440 choices of an order, a nonempty subfamily and an
actual cut, H2′(R) holds in 1,168, in 642 of them after at least one cut was excluded. On those 1,168 the
existence of the required choice and the formula for r(S) were checked for 24,472 functions. With declarations
that change at G, 30,312 of 62,624 choices satisfy H2′(R), and 250,928 combinations with a verdict function
were checked.

### The example with seven events

The order of the example after Proposition 6, x, y < z, x, u < a and y, v < b with everything before D, has 34
realizable cuts. The only minimum certificate for Q is {z}, the only minimum certificate for B is {e₁, e₂}, and after {z} two
more comparisons are needed: a = 1, b = 2, d = 2, r = 2. The minima a and b alone do not show that the
total cost is 3.

## Check it

```bash
python checks/run.py --only audit criteria evidence extensions bounds
```
