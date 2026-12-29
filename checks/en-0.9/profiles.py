"""Finite cross-check of the proposed joint-profile criterion. Python 3.10+.
The two methods share dimensions but use different definitions of a profile.
The first enumerates downsets, the second tests the aggregate inequalities.
"""
from functools import lru_cache
from itertools import combinations
from math import comb
import json

@lru_cache(None)
def local(m):
    # Enumerate downsets without using any numerical shadow theorem.
    output=set()
    for bits in range(1 << (1 << m)):
        sets=[h for h in range(1<<m) if bits>>h&1]
        if all(bits>>(h^(1<<i))&1 for h in sets for i in range(m) if h>>i&1):
            output.add(tuple(sum(s.bit_count()==j for s in sets) for j in range(m+1)))
    return output

def brute(u,k,delta):
    prof={(0,)*(u+1)}
    for o in combinations(range(k),delta):
        m=u-sum(i<u for i in o)
        options=[p+(0,)*(u-m) for p in local(m) if not(delta==1 and m==u and p[0]==0)]
        prof={tuple(l+r for l,r in zip(p,q)) for p in prof for q in options}
    return {p for p in prof if p[u]}

def dims(u,k,delta):
    return tuple(m for m in range(u,-1,-1) if delta>=u-m
                 for _ in range(comb(u,m)*comb(k-u,delta-u+m)))

@lru_cache(None)
def kk(j,t):
    # cardinality of the lower shadow of a colex initial segment
    if not t:return 0
    ans=0
    while t:
        assert j>0
        s=j
        while comb(s+1,j)<=t:s+=1
        ans+=comb(s,j-1)
        t-=comb(s,j)
        j-=1
    return ans

def cost(sizes,j,t):
    v=0
    for m in sizes:
        if not t:break
        used=min(t,comb(m,j))
        v+=kk(j,used)
        t-=used
    assert t==0
    return v

def direct(u,k,delta):
    sizes=dims(u,k,delta)
    cap=[comb(u,j)*comb(k-j,delta) for j in range(u+1)]
    assert cap==[sum(comb(m,j) for m in sizes) for j in range(u+1)]
    rows={()}
    for j in range(u,-1,-1):
        cand=set()
        for tail in rows:
            lo=1 if j==u else cost(sizes,j+1,tail[0])
            if j==0 and delta==1:lo=max(lo,k-u)
            for x in range(lo,cap[j]+1):cand.add((x,)+tail)
        rows=cand
    return rows

def check():
    tp=0
    counts=0
    small=None
    sets={}
    for k in range(1,7):
        for u in range(min(k,5)):
            for delta in range(1,k-u+1):
                p=brute(u,k,delta)
                assert p==direct(u,k,delta),(u,k,delta)
                sets[u,k,delta]=p
                tp+=1
                counts+=len(p)
                if (u,k,delta)==(2,4,1):
                    small=sorted(p)
                    assert len(p)==18 and (2,5,1) not in p and (2,2,2) not in p
    aggregated=0
    for (u,d,delta),profiles in sets.items():
        # Also verify the single-k shortcut when arbitrary verdicts and d<b.
        union=set().union(*(sets[u,k,delta] for k in range(u+delta,d+1)))
        compressed=profiles if delta!=1 else {p for k in range(u+1,d+1)
            for p in sets[u,k,delta] if k==min(d,u+p[0])}
        assert union==compressed
        aggregated+=len(union)
    pairs=0
    for m in range(1,12):
        for j in range(1,m+1):
            N=comb(m,j)
            v=[kk(j,t) for t in range(N+1)]
            for x in range(N+1):
                for y in range(N+1):
                    assert v[x]+v[y]>=v[min(x+y,N)]+v[max(x+y-N,0)]
                    pairs+=1
    return dict(triples=tp,profiles_summed_over_triples=counts,
                varying_k_total=aggregated,compression_cases=pairs,
                six_event_profiles=small)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    print(json.dumps(check(),indent=2))
