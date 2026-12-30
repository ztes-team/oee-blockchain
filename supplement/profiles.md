# Which multiplicities of shortest certificates can occur together?

*Supplement to Event Order and the Cost of Auditing Decisions under Evolving Rules. No proof in the article uses this result.*

Theorem 7C determines the possible **total numbers** of shortest certificates at the minimum event count. This note gives a test for an entire vector of counts, one for each audit cost. The distinction matters even on six events. Both $(3,6,1)$ and $(4,5,1)$ have total ten and satisfy the coordinate bounds of the theorem, yet only the second profile can occur for the parameters in Section 4 below.

## 1. The realization problem

Fix a decision event $D$. A sign records whether an event lies before or after $D$ in the actual history. A certificate specifies signs on which all compatible histories must agree. We use the assumptions of Theorem 7C. The activation is constant, every linear extension of the known partial order is realizable, every sign is available at unit cost, and the choice of signs conveys no additional evidence. The verdict depends on the prefixes of the required streams.

Let $Q$ be the activation and verdict, and let $B$ include the activation and the exact required prefixes. The minimum numbers of signs needed to establish $Q$ and $B$ separately are $a$ and $b$. Given $Q$ alone, establishing $B$ costs $d$. For each minimum-cardinality certificate $S$ for $Q$, let $K(S)$ be the least size of a certificate for $B$ containing $S$. Distinct sets of signs count as distinct messages.

Fix integers

$$
0\le a<b,\qquad \delta=b-a,\qquad \delta\le d\le b,\qquad 0\le U\le d-\delta.
$$

The prescribed excesses $K(S)-b$ are exactly the integers from $0$ through $U$. We consider realizations with the minimum of $b+U$ data events. Write $n_j$ for the number of shortest messages with $K(S)=b+j$. We ask whether **some** realization in the chosen class, either nondecreasing or unrestricted Boolean verdicts, has profile $(n_0,\ldots,n_U)$. A prescribed partial order could impose further restrictions. The criterion below concerns intervals starting at zero.

### The representation used in this note

By Lemma 6, the data signs split into a boundary $T$ of size $b$ and a set $X$ of size $U$. The boundary signs together establish $B$, and every certificate for $B$ contains them. Let $I\subseteq T$ consist of those boundary signs whose individual reversal preserves $Q$. Its size $k$ satisfies

$$
U+\delta\le k\le d,\qquad
k=d\ \text{if the verdict is nondecreasing or } d=b .
$$

Fix an injection $\varphi:X\to I$ such that the actual sign $\varphi(x)$ implies the actual sign $x$ on every realizable cut. A single such injection works for all the shortest messages of the realization. For each $\delta$-element subset $O$ of $I$, set

$$
Y_O=X\setminus\varphi^{-1}(O).
$$

There is a family $\mathcal F_O\subseteq 2^{Y_O}$ for each $O$. Each shortest message has a unique description for this choice of $\varphi$,

$$
S(O,H)=H\cup\bigl(T\setminus(\varphi(H)\cup O)\bigr),
\qquad H\in\mathcal F_O,\qquad K(S(O,H))=b+|H|.
$$

The representation has three conditions.

1. Each family is closed under taking subsets. The family itself may be empty.
2. At least one family contains $X$.
3. If $\delta=1$, then $\varnothing\in\mathcal F_{\{i\}}$ for every $i\in I\setminus\varphi(X)$.

The converse of Lemma 6 realizes every collection satisfying these conditions for an admissible $k$. This converse is essential for the sufficiency argument below.

## 2. The profile criterion

Regard each $2^{Y_O}$ as a separate block. Its elements carry the label $O$, so even the empty sets of different blocks are distinct. The dimension of a block is $|Y_O|$, and the rank of $(O,H)$ is $|H|$. For fixed $k$ let $B_m$ count blocks of dimension $m$ and let $A_j$ count all available elements of rank $j$. Then

$$
B_m=\binom{U}{m}\binom{k-U}{\delta-U+m},
\qquad
A_j=\binom{U}{j}\binom{k-j}{\delta}
    =\sum_{m=0}^{U}B_m\binom{m}{j}.
$$

We take a binomial coefficient to be zero when its lower index is negative or exceeds the upper index. A block of dimension $m$ omits $U-m$ paired signs and $\delta-U+m$ unpaired signs. Alternatively, choosing $H$ first excludes the $j$ partners of its elements from $O$. These two counts give the formulas.

Order the blocks by decreasing dimension, breaking ties in the same way at every rank. Fix a linear order of the elements of each $Y_O$. Within each rank of each block use colexicographic order, in which the later of two sets contains the greatest element of their symmetric difference. At a given rank read the blocks in order, skipping any block that has no element of that rank.

The **lower shadow** of a collection of pairs $(O,H)$ of rank $j\ge1$ consists of all distinct pairs obtained by deleting one element of $H$ and retaining $O$. Let $D_j(t)$ be the size of the lower shadow of the first $t$ elements of rank $j$ in the order just defined. In particular, $D_j(0)=0$. Both $A_j$ and $D_j$ depend on $k$.

**Profile criterion.** An integer vector $(n_0,\ldots,n_U)$ occurs if and only if, for some admissible $k$,

$$
0\le n_j\le A_j\quad (0\le j\le U),\qquad
n_U\ge1,\qquad
n_0\ge k-U\ \text{if }\delta=1,
$$

and

$$
n_{j-1}\ge D_j(n_j)\qquad (1\le j\le U).
$$

It suffices to test one value of $k$,

$$
k_*=
\begin{cases}
\min(d,U+n_0), & \text{unrestricted verdicts with }d<b\text{ and }\delta=1,\\
d, & \text{otherwise}.
\end{cases}
$$

Reject the vector if $k_*<U+\delta$ or any coordinate is negative. When $U=0$ there are no shadow inequalities. In this case the requirement $n_U\ge1$ says precisely that at least one message occurs.

## 3. Proof

### Minimal shadows across unequal blocks

Write $f_j(t)$ for the minimum size of the lower shadow of $t$ distinct $j$-sets in a single Boolean lattice with enough vertices, with $f_j(0)=0$. By the [Kruskal–Katona theorem, as stated by Serra and Vena, Theorem 1](https://arxiv.org/pdf/2304.05145#page=2), a colexicographic initial segment attains this minimum. Its shadow is itself an initial segment. For $j=1$ a nonempty collection has the single empty set as its shadow.

Consider two blocks of dimensions $m\ge \ell\ge j$. Let $C=\binom mj$ and suppose they contain $x$ and $y$ selected $j$-sets, respectively. Replace the two counts by

$$
x'=\min(C,x+y),\qquad y'=\max(0,x+y-C).
$$

Since $y'\le y$, the second count still fits in the smaller block. We claim

$$
f_j(x')+f_j(y')\le f_j(x)+f_j(y).
\tag{1}
$$

**Case $x+y\le C$.** Place optimal families of sizes $x$ and $y$ on disjoint ground sets. Their union has shadow of size at most $f_j(x)+f_j(y)$. The colexicographic initial segment of length $x+y$ has at most this shadow size and fits on $m$ vertices.

**Case $x+y>C$.** If $m=j$ then $x=y=1$ and neither count changes. Otherwise put $r=m-j\ge1$, $p=C-x$ and $q=C-y$. Thus $p+q<C=\binom mr$. For $0\le s\le C$ define

$$
L(s)=\binom{m}{j-1}-f_j(C-s).
$$

On $m$ vertices, $L(s)$ is the largest possible number of $(r+1)$-sets all of whose $r$-subsets belong to a specified family of $s$ distinct $r$-sets, maximized over that family. Indeed, complement the $s$ omitted $j$-sets within the $m$ vertices. A $(j-1)$-set lies outside the shadow of the retained $j$-sets precisely when every $r$-subset of its complement belongs to the family of complements.

Take maximizing families for $p$ and $q$ on disjoint ground sets and combine the corresponding collections of $(r+1)$-sets. There are $L(p)+L(q)$ such sets and their lower shadow has size at most $p+q$. By Kruskal–Katona the colexicographic initial segment of that length has shadow of size at most $p+q$. This segment fits on $m$ vertices. Otherwise it would contain all $(r+1)$-sets on the first $m$ vertices, whose shadow already has size $\binom mr>p+q$.

Enlarge the shadow on these $m$ vertices to a family of exactly $p+q$ distinct $r$-sets. Every $(r+1)$-set in the segment still has all its $r$-subsets in that family. Hence $L(p+q)\ge L(p)+L(q)$. Substituting the definition of $L$ gives

$$
f_j(x)+f_j(y)\ge f_j(C)+f_j(x+y-C),
$$

which proves (1).

At a fixed rank, replace the selection in each block by a colexicographic initial segment of the same size. The shadows in distinct blocks have different labels, so their sizes add. Whenever an earlier block has room and a later block is occupied, apply (1) and take colexicographic initial segments at the new sizes. Each transfer strictly decreases the sum of the selected elements' block indices. The resulting selection is the first $t$ elements of the entire rank. Thus $D_j(t)$ is the least possible shadow size.

Moreover, the shadow of this selection consists of the **first** $D_j(t)$ elements of rank $j-1$. Every full block at rank $j$ supplies its whole preceding rank. The single partially occupied block, if there is one, supplies an initial segment. All blocks of dimension below $j$ come last, which prevents a gap at rank $j-1$.

### Necessity, sufficiency and the choice of $k$

For a realization, downward closure requires every selected rank to contain the shadow of the next rank. Minimality of $D_j$ proves all shadow inequalities. The presence of $X$ forces $n_U\ge1$. The mandatory empty sets give $n_0\ge k-U$ for $\delta=1$.

Conversely, take the first $n_j$ elements at each rank. The initial-segment property of the shadows and the inequalities imply downward closure in every block. Since $n_U\ge1$, some family contains $X$. If $\delta=1$, the first $k-U$ blocks are exactly the blocks of dimension $U$ indexed by unpaired singletons. Their empty sets all occur among the first $n_0$ elements of rank zero. The converse of Lemma 6 now supplies a realization with the prescribed costs.

For the unrestricted class with $d<b$, increasing $k$ adds unpaired indices. All old blocks embed with their labels unchanged. Consequently each capacity is nondecreasing in $k$, and the minimum possible shadow for a fixed feasible count cannot increase. For $\delta=1$, the mandatory empty sets impose $k\le U+n_0$. The largest permitted $k$ is therefore $k_*$ above. Any vector feasible at a smaller $k$ satisfies the inequalities at $k_*$, irrespective of where the mandatory empty sets occurred in the old selection. The construction by initial segments enforces the new requirements. In the other classes $k=d$ is compulsory. This proves the criterion.

### Evaluating the shadow sizes

Process dimensions from $U$ down to $j$. Among the $B_m$ blocks of dimension $m$, each full block uses $\binom mj$ elements and contributes $\binom m{j-1}$ to the shadow. Group these contributions by dimension. For a final partial block containing $t>0$ elements, write the greedy binomial expansion

$$
t=\binom{c_j}{j}+\binom{c_{j-1}}{j-1}+\cdots+\binom{c_s}{s},
\qquad c_j>c_{j-1}>\cdots>c_s\ge s\ge1.
$$

The remaining contribution is $f_j(t)=\sum_{i=s}^j\binom{c_i}{i-1}$. This calculation avoids enumerating the blocks or the sets in a block.

## 4. A six-event example

Take $(a,b,d,U)=(3,4,4,2)$. Here $\delta=1$, $k=4$, and the block dimensions are $2,2,1,1$. The first two blocks have mandatory empty sets. Each selected pair contributes two distinct singletons in its block, so $D_2(n_2)=2n_2$. With $n_0$ occupied blocks, at most $2+2+(n_0-2)=n_0+2$ singletons fit. The exact conditions reduce to

$$
2\le n_0\le4,\qquad 1\le n_2\le2,\qquad 2n_2\le n_1\le n_0+2.
$$

They give 18 profiles. The vector $(3,6,1)$ satisfies the coordinate bounds of Theorem 7C and even the incidence inequalities

$$
(j+1)n_{j+1}\le (U-j)n_j\qquad (0\le j<U),
$$

obtained by counting inclusions between successive ranks. Yet six singletons need four occupied blocks, so the vector is impossible. The same total of ten is attainable with $(4,5,1)$. One can take the first block in full, the second through rank one, the third in full and only the empty set in the fourth.

## 5. Finite checks

Run the following command from the repository root with Python 3.10 or later and assertions enabled.

~~~sh
python checks/minima/verify.py profiles criterion profile_realizations
~~~

- [profiles.py](../checks/minima/profiles.py) enumerates downward-closed families directly in dimensions through four. For the 55 triples $(U,k,\delta)$ with $k\le6$, $U\le4$ and $1\le\delta\le k-U$, direct enumeration and the shadow inequalities yield identical sets of profiles. Their cardinalities sum to 25,733 across the triples. The program also checks (1) for 964,605 choices of $(m,j,x,y)$ through $m=11$.
- [criterion.py](../checks/minima/criterion.py) implements the single-value test and compares it with enumeration over all admissible values of $k$. Across both verdict classes, $d\le5$ and $b\in\{d,d+1\}$, the comparison covers 367,572 queries in 140 parameter domains. Each coordinate ranges from zero to one above its capacity at $k=d$.
- [profile_realizations.py](../checks/minima/profile_realizations.py) constructs the verdict for each of 8,528 admissible block selections across eight specified parameter domains. It evaluates every realizable cut on the canonical orders, enumerates certificates and their audit completions, and verifies the entire family of shortest messages. The six-event case gives 81 families and the 18 profiles above.

The first two checks test numerical feasibility against the block representation. The third checks its realization by actual verdict rules on finite orders. The proof in Section 3 applies without these size limits.

## 6. Relation to shadow theory

The single-block minimization and binomial expansion are classical consequences of the Kruskal–Katona theorem. The argument for (1) is an additivity argument for shadow sizes. Clements treated disjoint copies of an additive Macaulay poset, as presented in [Beall et al., Proposition 4.9](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v33i2p52/pdf#page=18). Their statement uses isomorphic copies and the upper-shadow convention. Here the omission sets give Boolean lattices of different dimensions. The proof uses the same single-block shadow function at every feasible size and checks explicitly that the transfer fits the smaller block. The application to certificates depends on the block multiplicities, the mandatory rank-zero elements, and the realization theorem for the three prescribed costs.

- O. Serra and L. Vena, [*Extremal families for the Kruskal–Katona theorem*](https://arxiv.org/abs/2304.05145), arXiv:2304.05145, 2023, Theorem 1 and the discussion of colexicographic order.
- G. F. Clements, *Characterizing profiles of k-families in additive Macaulay posets*, Journal of Combinatorial Theory, Series A **80** (1997), 309–319, Theorem 1, cited and proved in the following reference.
- P. Beall et al., [*Constructions of Macaulay Posets and Macaulay Rings*](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v33i2p52/pdf), Electronic Journal of Combinatorics **33**(2) (2026), P2.52, Proposition 4.9.
