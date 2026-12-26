# Checks of the statements changed in manuscripts 1.38 and 1.39

*Part of Elaboration 10 of the paper. [All elaborations](../../elaborations/README.md).*

**`audit_supplement_and_existence.py` tests three points that the co-authors raised on manuscript 1.37: a known
lower bound inside Theorem 8(c), the comparison of supplements in Proposition 12(b), and the existence of the proofs
in Theorem 9. No theorem changed; the claim of novelty, the wording and the assumptions did.** Nothing is imported
from the other checks.

```bash
python checks/review-v1.38/audit_supplement_and_existence.py --check     # everything again, compared with results.json (about 4 s)
```

It needs only Python 3.10 or later.

| Part | Statement | Cases |
|---|---|---|
| Theorem 8(c) for B | with no relations in P, one activation and every event on its own required stream, the least proof of B after a confirmed admission is the least defining set of the actual cut among the satisfying assignments | 1,196 solutions of 400 formulas with clauses of three literals |
| Theorem 8(c) for Q | the same number is the least proof of Q for the rule that accepts the actual cut and every cut that does not satisfy the formula | the same solutions |
| Proposition 12(b) | fewer possible bases, in the sense of inclusion, never make the supplement more expensive; a proof that excludes no basis beyond Q needs exactly d | 73,987 pairs of proofs and 5,161 purpose-limited proofs in 1,500 random systems |
| | the number of possible bases does not decide the cost | in 3 of the 1,500 systems a proof that leaves fewer bases has a more expensive supplement |
| Theorem 9 | b is finite exactly when all allowed comparisons together prove B; then a ≤ b, b − a ≤ d ≤ b and every supplement exists | 6,000 random systems, with b infinite in 3,057, and in 1,326 of these a is finite |

**The two examples of §5.3.**

* *Inclusion and number.* The verdict is constant; x₁ < x₂ < x₃ < x₄ is one stream, y and z are on streams of their own, and
  all of them precede D. The proof {y, z} leaves five possible bases and needs one more comparison. The proof {x₄} leaves
  four and needs two. Neither set of bases contains the other.
* *The condition of part (b).* The possible cuts are {x}, {y} and {z}, the contract requires x, and only y and z may be
  confirmed. After D < z both values of the basis are still possible, as before it, and yet the supplement costs one
  comparison and not two.

**The known lower bound.** H. Hatami and H. Maserrat, *On the computational complexity of defining sets*, Discrete Applied
Mathematics 149(1–3), 2005, 101–110, [doi:10.1016/j.dam.2005.03.004](https://doi.org/10.1016/j.dam.2005.03.004), prove in
Theorem 4 that it is Σ₂ᵖ-complete to decide whether a given satisfying assignment of a 3CNF formula has a defining set of at
most k literals. By the first two rows both lower bounds of Theorem 8(c) follow from it, so neither is new. What Theorem 8(c)
adds is the translation to comparisons with a decision and the membership in Σ₂ᵖ for an arbitrary partial order P, several
activations and restricted sources. The proof of hardness in Appendix A.8 of the paper is given for completeness; like
theirs, it assigns a pair to every variable.
