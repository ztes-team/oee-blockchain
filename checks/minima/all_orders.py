"""Exhaustive checks on labelled orders, including D and arbitrary required sets.
Python >=3.10, standard library only. No structural reductions used to find costs.
We quotient by complement of the output (the actual output is normalized to 1).
"""
from itertools import combinations, product
from collections import Counter
from math import comb

def orders(n):
    pairs = list(combinations(range(n+1),2))
    for symbols in product(range(3), repeat=len(pairs)):
        below = [0]*(n+1)
        for (i,j),s in zip(pairs,symbols):
            if s==1: below[j] |= 1<<i
            if s==2: below[i] |= 1<<j
        if any(below[i]&~below[j] for j,row in enumerate(below)
               for i in range(n+1) if row>>i&1):
            continue
        # D has index n; select exactly all feasible predecessor sets.
        yield [J for J in range(1<<n) if not below[n]&~J and
               all(not (J>>i&1) or not (below[i]&~J) for i in range(n))]

def check(n):
    count=Counter()
    m=1<<n
    masks=sorted(range(m),key=int.bit_count)
    k=[s.bit_count() for s in range(m)]
    seen=set()
    for cuts in orders(n):
        count['orders']+=1
        for R in range(m):
            proj=sorted(set(J&R for J in cuts))
            r=len(proj)
            if r==1: # necessarily a=b=0; still count every actual cut
                count['normalized']+=len(cuts)
                continue
            index={v:1<<i for i,v in enumerate(proj)}
            # bit i in up[j] means the ith projection contains the jth
            up=[sum(index[w] for w in proj if not v&~w) for v in proj]
            down=[sum(index[w] for w in proj if not w&~v) for v in proj]
            for J in cuts:
                target=index[J&R]
                alternatives=((1<<r)-1)^target
                # potential[s] is the mask of all *different* projections consistent with s.
                potential=[0]*m
                for L in cuts:
                    v=index[L&R]
                    if v==target: continue
                    dif=J^L
                    for s in range(m):
                        if not dif&s: potential[s]|=v
                audits=[s for s in masks if not potential[s]]
                b=k[audits[0]]
                # all B-certificates, without imposing the presence of a least one
                excess=[min(k[t] for t in audits if s&t==s)-b for s in range(m)]
                bad=alternatives
                while True:
                    count['normalized']+=1
                    a=None
                    Gamma=[]
                    for s in masks:
                        if a is not None and k[s]>a: break
                        if not bad&potential[s]:
                            a=k[s]
                            Gamma.append(s)
                    if a<b:
                        count['a<b']+=1
                        U=max(excess[s] for s in Gamma)
                        assert n>=b+U
                        if n==b+U:
                            assert R==m-1
                            T=audits[0]
                            assert all(t&T==T for t in audits)
                            same=alternatives^bad
                            d=next(k[s] for s in masks if not same&potential[s])
                            inc=all(not (same|target)>>i&1 or not bad&up[i] for i in range(r))
                            dec=all(not (same|target)>>i&1 or not bad&down[i] for i in range(r))
                            delta=b-a
                            assert delta+U<=d<=b
                            profile=Counter(excess[s] for s in Gamma)
                            assert set(profile)==set(range(U+1))
                            D=sum(1 for v in proj if k[v^J]==1 and index[v]&same)
                            assert U+delta<=D<=d
                            if inc or dec or d==b: assert d==D
                            for j in range(U+1):
                                assert profile[U]*comb(U,j)<=profile[j]<=comb(U,j)*comb(d-j,delta)
                                if j:assert j*profile[j]<=(U-j+1)*profile[j-1]
                            for cls in (('all','mon') if inc or dec else ('all',)):
                                count[cls]+=1
                                if J not in (0,m-1):count[cls+'_mixed']+=1
                                e=(d-U-1 if delta==1 and (cls=='mon' or d==b) else 0)
                                assert profile[0]>=1+e
                                seen.add((cls,b,d,delta,U,len(Gamma)))
                                if len(Gamma)==(1<<U)+e:
                                    count[cls+'_optimal']+=1
                                    assert profile[0]==1+e
                                    for x in range(n):
                                        if not T>>x&1:
                                            parents=[i for i in range(n) if T>>i&1 and
                                              all((L^J)>>i&1 or not (L^J)>>x&1 for L in cuts)]
                                            assert len(parents)==1
                    if not bad: break
                    bad=(bad-1)&alternatives
    assert count['orders']==(0,3,19,219,4231)[n]
    # Compare the EXACT spectrum over all instances at the event minimum.
    expected=set()
    for b in range(1,n+1):
        U=n-b
        for delta in range(1,b+1):
            for d in range(delta+U,b+1):
                for cls in ('all','mon'):
                    e=d-U-1 if delta==1 and (cls=='mon' or d==b) else 0
                    upper=sum(comb(U,j)*comb(d-j,delta) for j in range(U+1))
                    for g in range(2**U+e,upper+1): expected.add((cls,b,d,delta,U,g))
    assert seen==expected,(seen-expected,expected-seen)
    count['distinct_class_parameters_g']=len(seen)
    print(n,dict(count),flush=True)
    return count

if __name__=='__main__':
    if not __debug__: raise SystemExit('Enable assertions')
    total=sum((check(n) for n in range(1,5)),Counter())
    print('TOTAL',dict(total))
    print('PASS')
