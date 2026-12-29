"""Finite stress tests for event counts, auxiliary signs and fixed-q equality.
Requires Python >=3.10. The standard library is sufficient. Use assertions."""
from itertools import combinations, permutations
from collections import Counter
from math import comb
import json
if not __debug__:
    raise RuntimeError("Use standard Python without -O")
def elems(v):
    return (1<<v)-1
def masks(M):
    x=0
    while True:
        yield x
        if x==M: break
        x=(x-M)&M
def units(M):
    while M:
        yield M&-M
        M &= M-1
def lam(E):
    l=max(E)
    while l-1 in E:l-=1
    return l
def lower(a,b,d,E):
    u=max(E);l=lam(E);m=a+d-b
    z=b+u+2*l
    if b==a+1 and 0 not in E:z=b+m+2*l
    if a==b:
        z=b+d+2*l
        if 1 not in E:z=max(z,b+2*d+l)
    return z
def cutsets(n):
    # D=n; assign all n+1 items a possible linear labelling. Every order
    # can be relabelled this way. Make all forward relation choices then
    # deduplicate their families of linear extensions.
    orders=set()
    for dslot in range(n+1):
        line=list(range(n));line.insert(dslot,n)
        alts=list(permutations(line))
        cut=[sum(1<<v for v in h[:h.index(n)]) for h in alts]
        pairs=list(combinations(line,2))
        for pattern in range(1<<len(pairs)):
            edges=[e for i,e in enumerate(pairs) if pattern>>i&1]
            ext=tuple(sorted(h for h in alts if all(h.index(x)<h.index(y) for x,y in edges)))
            if ext in orders:continue
            orders.add(ext)
            yield {sum(1<<v for v in h[:h.index(n)]) for h in ext}
def diagrams():
    c=Counter()
    for n in range(4):
        V=elems(n)
        for H in cutsets(n):
            c['orders']+=1
            for actual in H:
                for R in masks(V):
                    diffs={h^actual for h in H}
                    # Exact minimal generators for B computed directly from all cuts.
                    B={s for s in masks(V) if not any(delta&R and not delta&s for delta in diffs)}
                    boundary=sum(e for e in units(R) if any(delta&R==e for delta in diffs))
                    hit={s:sum(e for e in units(boundary) if not any(delta&e and not delta&s for delta in diffs))
                         for s in masks(V)}
                    for G in [0,*units(R)]: # one governance event, or none
                        if G and not any(t&G for t in diffs):continue
                        # Opposite activation changes Q and B unconditionally.
                        projections=sorted({t&R for t in diffs if not t&G and t&R})
                        for Z in B:
                            A=Z&~R
                            valid=[s for s in masks(Z) if s in B]
                            b=min(map(int.bit_count,valid))
                            Ts=[s for s in valid if s.bit_count()==b]
                            families={}
                            for C in masks(A):
                                t=C|(boundary&~hit[C])
                                exact=[s for s in valid if s&A==C]
                                assert (not t&~Z)==bool(exact)
                                if exact:
                                    assert t in exact and all(t&s==t for s in exact)
                                    families[C]=t
                            S=list(masks(Z))
                            cost={s:min((s|t).bit_count() for t in valid) for s in S}
                            for badbits in range(1<<len(projections)):
                                badp={e for i,e in enumerate(projections) if badbits>>i&1}
                                bad=[delta for delta in diffs if delta&G or delta&R in badp]
                                first={s for s in S if all(s&t for t in bad)}
                                a=min(map(int.bit_count,first))
                                opt=[s for s in first if s.bit_count()==a]
                                k=min(cost[s] for s in opt)
                                assert min(t.bit_count() for C,t in families.items()
                                           if any(not s&A&~C for s in opt))==k
                                q=A.bit_count()
                                for T in Ts:
                                    W=T|A
                                    assert k<=W.bit_count()
                                    assert k>=b
                                    tests=[s for s in masks(W) if s.bit_count()==b-1]
                                    if b:assert len(tests)==comb(W.bit_count(),b-1)
                                    assert (a==b)==all(s not in first for s in tests)
                                if q==1:
                                    assert (k==b+1)==(not hit[A] and all(s&A for s in opt))
                                # Independent weighted two-stage minimization, with disjoint purchases.
                                nsigns=Z.bit_count()
                                joint=min((nsigns+2)*s.bit_count()+(t&~s).bit_count()
                                          for s in first for t in valid)
                                assert joint==(nsigns+1)*a+k
                                E={cost[s]-b for s in opt}
                                l=lam(E)
                                assert all(l<=(A&~T).bit_count() for T in Ts)
                                c['cases']+=1
                                c['opposite_activation_possible']+=int(bool(G))
                                c['missing_direct']+=int(bool(R&~Z))
                                c['q'+str(q)]+=1
                                if G or Z!=V:continue
                                assert n>=b+max(E)+2*l
                                c['arbitrary_rule']+=1
                                good=[h for h in H if h^actual not in bad]
                                rej=H-set(good)
                                d=min(s.bit_count() for s in S if all(not (g^actual)&R or (g^actual)&s for g in good))
                                if a+1==b and 0 not in E and d==b:
                                    assert n>=b+(a+d-b)+2*l
                                # Rule can be chosen nondecreasing with the observed
                                # verdict either true or false.
                                if all(r&g!=g for g in good for r in rej) or all(r&g!=r for g in good for r in rej):
                                    assert n>=lower(a,b,d,E)
                                    c['monotone_rule']+=1
    return c

def constructed(a,b,d,E,kind):
    # Two-level instances. Direct clause search enumerates all inclusion-minimal
    # covers by branching on an unforced event (also covering it directly).
    delta=b-a;m=d-delta;u=max(E);l=lam(E)
    W={f'w{i}' for i in range(b-d)}
    Y=[None]+[f'y{i}' for i in range(1,d+1)]
    T=W|set(Y[1:]);R=T.copy();pred={i:{i} for i in R}
    def low(i,*tops):
        R.add(i);pred[i]={i}
        for t in tops:pred.setdefault(t,{t}).add(i)
        return i
    clauses=[];P=[set()]
    if kind=='path':
        for i in range(1,l+1):
            x=f'z{i}'
            P.append(P[-1]|{low(f'l{i}',x,Y[i]),low(f'r{i}',x,Y[i+1])})
        chain={low(f'x{i}',Y[i+1]) for i in range(l+1,u+1)}
        clauses.append(P[l]|chain|set(Y[u+2:m+2]))
        clauses.extend(P[j]|set(Y[j+2:m+2]) for j in E if j<l)
        if delta>=2 or 0 in E:
            clauses.extend(set(Y[1:])-{t} for t in Y[1:])
        elif u<m:
            for i in range(u+1,m+1):
                clauses.append((set(Y[1:])-{Y[i+1]})|{low(f'x{i}',Y[i+1])})
    elif kind=='chains':
        X=[None]+[low(f'x{i}',Y[i]) for i in range(1,d+1)]
        clauses.append(set(X[1:u+1]+Y[u+1:]))
        clauses.extend((set(Y[1:])-{Y[i]})|{X[i]} for i in range(u+1,d+1))
    elif kind=='cycle':
        for i in range(1,l+1):
            low(f'l{i}',f'z{i}',Y[i])
            low(f'r{i}',f'z{i}',Y[i%l+1])
        for i in range(l+1,d+1):
            low(f'l{i}',Y[i])
            other=[Y[i]] if i>u else [Y[i],'z1']
            low(f'r{i}',*other)
        clauses.append(R-T)
    clauses=[W|s for s in clauses]
    assert all(s<=R for s in clauses)
    # T consists of mandatory maximal positions. W fixed by every clause.
    # Moving any single y after D preserves Q.
    assert all(sum(t in image for image in pred.values())==1 for t in T)
    assert R<=set().union(*(pred[t] for t in T))
    assert all(any(y not in clause for clause in clauses) for y in Y[1:])
    assert len(T)==b and len(T-W)==d and len(pred)==lower(a,b,d,E)
    # Search all candidates of size at most a that could be minimal.
    minima=set()
    def walk(need,chosen):
        if not need:
            assert len(chosen)==a
            minima.add(chosen)
            return
        if len(chosen)==a:return
        bit=min(need)
        for t in sorted(pred):
            if bit in pred[t]:walk(need-pred[t],chosen|{t})
    for clause in clauses:walk(clause,frozenset())
    assert {len(s-T) for s in minima}==E
    return len(minima)
def build_all():
    c=Counter()
    for b in range(7):
        for a in range(b+1):
            for d in range(b-a,b+1):
                m=a+d-b
                for mask in range(1,1<<(m+1)):
                    E={i for i in range(m+1) if mask>>i&1}
                    if a==b and 0 not in E:continue
                    c['admissible']+=1
                    if a<b:
                        kind='path'
                        group='extra_path' if b-a==1 and 0 not in E and max(E)<m else 'original_path'
                    elif 1 in E and lam(E)==0:
                        group=kind='chains'
                    elif 1 not in E and E==({0}|set(range(lam(E),max(E)+1))):
                        group=kind='cycle'
                    else:
                        c['outside_construction_tests']+=1
                        continue
                    c[group]+=1
                    c['checked']+=1
                    c['minimum_sets']+=constructed(a,b,d,E,kind)
                    c['stronger']+=int(lower(a,b,d,E)>b+max(E)+2*lam(E))
    return c
def extra():
    # Direct enumerator of every subset and every ideal on small controls.
    def test(n,edges,R,rule,expected,A=None):
        H=[s for s in masks(elems(n)) if all(not (s>>t&1) or s>>i&1 for i,t in edges)]
        good=[s for s in H if rule(s)]
        assert elems(n) in good
        S=list(masks(elems(n)))
        def fixesB(s,orders):return all((h&R)==R or s&~h for h in orders)
        B=[s for s in S if fixesB(s,H)]
        b=min(map(int.bit_count,B))
        d=min(s.bit_count() for s in S if fixesB(s,good))
        first=[s for s in S if all(h in good or s&~h for h in H)]
        a=min(map(int.bit_count,first))
        E=sorted({min((s|t).bit_count() for t in B)-b for s in first if s.bit_count()==a})
        assert [a,b,d,E]==expected,(a,b,d,E)
        return expected
    c={}
    c["delta_one_missing_zero"]=test(7,[(4,3),(4,0),(5,3),(5,1),(6,2)],119,
                       lambda j: j&52==52 or j&67==67,[2,3,3,[1]])
    c["nonmonotone"]=test(7,[(4,3),(4,0),(5,3),(5,1)],119,
                        lambda j:j&48==48 and bool(j&4)==bool(j&64),[3,4,3,[1]])
    c["single_zero"]=test(3,[(0,2),(1,2)],7,lambda j:j&3==3,[1,1,1,[0]])
    c["one_aux"]=test(5,[(0,2),(1,3),(0,4),(1,4)],15,lambda j:j&3==3,[1,2,2,[1]])
    c["two_aux"]=test(10,[(0,2),(1,3),(0,4),(1,4),(5,7),(6,8),(5,9),(6,9)],
                       15|15<<5,lambda j:j&99==99,[2,4,4,[2]])
    c["cycle_with_tail"]=test(11,[(5,3),(5,0),(6,3),(6,1),(7,4),(7,1),(8,4),(8,0),
                            (9,2),(10,2)],elems(11)^24,lambda j:j>>5==63,[3,3,3,[0,2]])
    return c


def monotone():
    # On 4 data events, D independent and the actual cut full, generate all
    # naturally labelled posets. Enumerate each monotone verdict true on
    # the full cut exactly once via antichains of required projections.
    n=4;V=elems(n);pairs=list(combinations(range(n),2));seen=set();cnt=Counter()
    def antichains(vals,S):
        if S:yield S
        for i,v in enumerate(vals):
            yield from antichains([w for w in vals[i+1:] if w&v!=v and w&v!=w],S+[v])
    for k in range(1<<len(pairs)):
        edges=[e for j,e in enumerate(pairs) if k>>j&1]
        H=tuple(j for j in masks(V) if all(j>>x&1 or not j>>y&1 for x,y in edges))
        if H in seen: continue
        seen.add(H)
        S=list(masks(V))
        for R in S:
            B=[s for s in S if all(j&s!=s or j&R==R for j in H)]
            b=min(map(int.bit_count,B))
            excess={s:min((s|t).bit_count() for t in B)-b for s in S}
            for terms in antichains(sorted({j&R for j in H}),[]):
                yes=[j for j in H if any(j&v==v for v in terms)]
                certs=[s for s in S if all(j&s!=s or j in yes for j in H)]
                a=min(map(int.bit_count,certs))
                d=min(s.bit_count() for s in S if all(j&s!=s or j&R==R for j in yes))
                E={excess[s] for s in certs if s.bit_count()==a}
                assert n>=lower(a,b,d,E)
                cnt['cases']+=1
                cnt['equal']+=int(a==b)
                cnt['stronger']+=int(lower(a,b,d,E)>b+max(E)+2*lam(E))
    cnt['orders']=len(seen)
    return cnt

def sat():
    total=0
    for n in range(1,4):
        for truth in range(1<<(1<<n)):
            for q in range(4):
                Y=1<<n
                R=elems(n+1)
                V=elems(n+1+q)
                cuts=[j for j in masks(V) if not (j&Y) or j&R==R]
                def F(j):return bool(j&Y or not truth>>(j&elems(n))&1)
                assert F(V)
                assert any(j&R!=R for j in cuts) and all(not j&Y or j&R==R for j in cuts)
                assert any(not F(j) for j in cuts)==bool(truth)
                total+=1
    return total


def cycles():
    # Relabel the auxiliary vertices via one perfect matching of the
    # degree-2 bipartite graph. The other matching is a derangement.
    cnt=Counter()
    for n in range(2,7):
        for p in permutations(range(n)):
            if any(i==p[i] for i in range(n)):continue
            seen=set();sums={0}
            for i in range(n):
                if i in seen:continue
                l=0
                while i not in seen:
                    seen.add(i);l+=1;i=p[i]
                sums=sums|{j+l for j in sums}
            # Pick vertices on both sides, then purchase each uncovered cell
            # directly, including the possibility of mixed choices.
            costs=set()
            for s in masks(elems(2*n)):
                if s.bit_count()>n:continue
                h=sum((1-(s>>(n+i)&1))*((1-(s>>i&1))+(1-(s>>p[i]&1))) for i in range(n))
                size=h+s.bit_count()
                assert size>=n
                if size==n:
                    costs.add((s>>n).bit_count()+h)
                    assert h==0
            assert costs==sums
            cnt['instances']+=1
            cnt['with_interior_values']+=int(len(sums)>2)
    return cnt
if __name__=='__main__':
    print(json.dumps(dict(controls=extra(),sat_cases=sat(),cycles=cycles(),monotone=monotone(),constructions=build_all(),histories=diagrams()),indent=2,sort_keys=True))
