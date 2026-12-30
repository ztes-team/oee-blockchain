# A direct proof of the comparison step of Theorem 9(C)

This supplement gives an alternative to the counting theorem used in Appendix A.8. Both arguments produce two circuits on disjoint input sets that are true at the all-ones input. Write c₁ and c₂ for their minimum certificate sizes at this input. The final construction with one auxiliary sign in the paper applies without change.

## The largest feasible transcript

Take a deterministic polynomial-time computation with at most q = O(log n) adaptive queries to a fixed Σ₂ᵖ oracle, on an input of size n. Choose a computable bound q and pad with ignored queries so that every branch has this length. Encode a proposed sequence of answers by the integer t whose q bits are those answers, earliest first and most significant. Let A(t) be the terminal acceptance bit when the computation follows t.

Call t feasible if every answer 1 on this path is correct. No claim is imposed on an answer 0. Feasibility is a Σ₂ᵖ condition. Simulate the path to determine its queries, guess together the existential witnesses for the queries answered 1, and universally quantify the challenges to all these witnesses. All lengths can be padded to polynomial bounds. The number of queries and the verification time remain polynomial.

The true transcript t⋆ is feasible. Any larger t has a first differing bit where t gives 1 and t⋆ gives 0. The common prefix determines the same query, so this positive answer is false. Thus t⋆ is the largest feasible transcript.

## From thresholds to certificates

Use scores v₁(t) = 2t + A(t) and v₂(t) = 2t + 1 − A(t). Both increase strictly with t. For each side i and every k from 1 to `2^(q+1) − 1`, form a predicate asking whether some feasible t has vᵢ(t) ≥ k. Guessing t in the first block shows that each predicate has an existential–universal circuit representation of polynomial size. There are polynomially many thresholds since q is logarithmic. Exactly vᵢ(t⋆) of the predicates on side i are true.

For each k pad the two existential blocks to a common length nₖ ≥ 1. Apply the difference-of-one construction of Appendix A.8 to every predicate, using fresh inputs each time. The corresponding all-ones certificate costs nₖ for a true predicate and nₖ + 1 for a false predicate. Conjoin the factors on each side. Their costs add by disjointness, since any falsifying completion of a single factor extends to a falsifying completion of the conjunction.

With C the sum of nₖ + 1 over the thresholds, we obtain

    c₁ = C − v₁(t⋆)
    c₂ = C − v₂(t⋆)
    c₁ − c₂ = 1 − 2A(t⋆).

Consequently c₁ ≤ c₂ holds exactly when the computation accepts. This is a polynomial-time many-one reduction. Here the costs differ by one in both cases. The reduction in the paper also allows ties, which the final two-branch construction must handle.

## Finite checks

The checks under `transcript_trees_q_le_3` test the transcript and score identities on full answer trees. Those under `complete_depth_one_reductions` also construct the circuits and the event order for a single query. Neither test supplies the asymptotic argument.
