"""Check witnesses for every total between the two extremes, b<=6.
Use brute force over ALL comparison sets, independently of the proof.
Python 3.10+, no dependencies. Run without optimization.
"""
from itertools import combinations
from math import comb
from collections import Counter
from functools import cache
if not __debug__: raise SystemExit("Enable assertions")

@cache
def order(b,u):
    n=b+u
    x=(1<<u)-1
    sets=sorted(range(1<<n),key=int.bit_count)
    cuts=[s for s in sets if not s&x&~(s>>u)]
    compatible=[sum(1<<i for i,r in enumerate(cuts) if not s&r) for s in sets]
    # A cut is its set of omitted events; 0 is the actual one.
    audits=[s for s,c in zip(sets,compatible) if c==1]
    assert audits[0].bit_count()==b
    extras={s:min((s|t).bit_count() for t in audits)-b for s in sets}
    return cuts,sets,compatible,extras

def measure(a,b,d,u,k,terms):
    cuts,sets,compatible,extra=order(b,u)
    r=d-k+1 if k else d
    parity=((1<<k)-1)<<(u+r)
    fixed=((1<<(b+u))-1)^((1<<(u+r+k))-1)
    ok=sum(1<<i for i,z in enumerate(cuts) if not z&fixed and
           (z&parity).bit_count()%2==0 and any(not z&t for t in terms))
    assert ok&1
    good=[s for s,c in zip(sets,compatible) if not c&~ok]
    assert good[0].bit_count()==a
    assert next(s.bit_count() for s,c in zip(sets,compatible) if c&ok==1)==d
    prof=Counter(extra[s] for s in good if s.bit_count()==a)
    assert set(prof)==set(range(u+1))
    delta=b-a
    assert prof[0]>=1+(d-u-1 if delta==1 and k==0 else 0)
    for j in range(u+1):
        assert prof[u]*comb(u,j)<=prof[j]<=comb(u,j)*comb(d-j,delta)
        if j:assert j*prof[j]<=(u-j+1)*prof[j-1]
    return tuple(prof[j] for j in range(u+1))

def check(a,b,d,u,cls):
    delta=b-a
    m=d-delta
    X=(1<<u)-1
    def basis(r):
        y=[1<<(u+i) for i in range(r)]
        main=X|sum(y[u+1:r-delta+1])
        return {main}|{sum(y)^z for i,z in enumerate(y) if delta>=2 or i>=u+1}
    diff=delta==1 and d<b and cls=='any'
    totals=[]
    if diff:
        for r in range(u+1,d):
            prof=measure(a,b,d,u,d-r+1,basis(r))
            totals.append(sum(prof))
    y=[1<<(u+i) for i in range(d)]
    terms=basis(d)
    low=measure(a,b,d,u,0,terms)
    assert low==tuple(comb(u,j)+(d-u-1 if j==0 and delta==1 else 0) for j in range(u+1))
    totals.append(sum(low))
    full=set()
    for chosen in combinations(range(d),m):
        paired=[i for i in chosen if i<u]
        for z in range(1<<len(paired)):
            lower={i for h,i in enumerate(paired) if z>>h&1}
            full.add(sum(1<<i if i in lower else y[i] for i in chosen))
    covered={s for s in full if any(not t&~(s|((s>>u)&X)) for t in terms)}
    assert len(covered)==sum(low)
    for t in sorted(full-covered,key=lambda t:((t&X).bit_count(),t)):
        terms.add(t)
        totals.append(sum(measure(a,b,d,u,0,terms)))
    high=measure(a,b,d,u,0,terms)
    assert high==tuple(comb(u,j)*comb(d-j,delta) for j in range(u+1))
    gmin=(1<<u)+(d-u-1 if delta==1 and not diff else 0)
    assert totals==list(range(gmin,sum(high)+1)),(a,b,d,u,cls,totals)
    return len(totals)

total=0
for b in range(1,7):
    counts=[check(a,b,d,u,cls) for a in range(b) for d in range(b-a,b+1)
            for u in range(d-b+a+1) for cls in ('mon','any')]
    print('b',b,'class-parameter tuples',len(counts),'verified totals',sum(counts))
    total+=sum(counts)
print('Verified totals including endpoints:',total)
print('PASS')
