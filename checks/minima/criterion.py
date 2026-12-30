"""Companion result on joint profiles. See supplement/profiles.md.
Check one profile without enumerating any actual realizations or block copies.
Requires Python >= 3.10. No third-party modules.
"""
from math import comb

def shadow(j,t):
    """Lower shadow size of t sets of size j in initial colex order."""
    ans=0
    while t:
        assert j>=1
        lo,hi=j,2*j
        while comb(hi,j)<=t:
            lo,hi=hi,2*hi
        while hi-lo>1:
            mid=(lo+hi)//2
            if comb(mid,j)<=t:lo=mid
            else:hi=mid
        ans+=comb(lo,j-1)
        t-=comb(lo,j)
        j-=1
    return ans

def minimum_shadow(u,k,delta,j,t):
    """Shadow of the first t members in decreasing block dimension, then colex."""
    ans=0
    for m in range(u,max(j,u-delta)-1,-1):
        if not t:return ans
        multiplicity=comb(u,m)*comb(k-u,delta-u+m)
        size=comb(m,j)
        full=min(multiplicity,t//size)
        ans+=full*comb(m,j-1)
        t-=full*size
        if full<multiplicity:return ans+shadow(j,t)
    assert t==0
    return ans

def test_profile(a,b,d,u,profile,verdict="any"):
    """Existential question over all permitted orders at the event minimum."""
    if verdict not in ("mon","any"):raise ValueError("use mon or any")
    if any(type(i) is not int for i in (a,b,d,u,*profile)):raise TypeError("integers required")
    delta=b-a
    if not (0<=a<b and delta<=d<=b and 0<=u<=d-delta):
        raise ValueError("parameters outside Theorem 7C")
    if len(profile)!=u+1:raise ValueError("use n_0 through n_U")
    if min(profile)<0 or profile[-1]<1:return False
    k=d
    if verdict=="any" and d<b and delta==1:
        k=min(d,u+profile[0])
    if k<u+delta or (delta==1 and profile[0]<k-u):return False
    for j,n in enumerate(profile):
        if n>comb(u,j)*comb(k-j,delta):return False
        if j and profile[j-1]<minimum_shadow(u,k,delta,j,n):return False
    return True

def check():
    from itertools import product
    from profiles import brute,kk
    import json
    for j in range(1,12):
        for t in range(comb(11,j)+1):
            assert shadow(j,t)==kk(j,t)
    tests=cases=accepted=0
    # Compare with downset enumeration on a complete box of profiles for small d.
    # This includes both verdict classes, d=b and d<b, plus improper profiles.
    for d in range(1,6):
        for u in range(d):
            for delta in range(1,d-u+1):
                cap=[comb(u,j)*comb(d-j,delta) for j in range(u+1)]
                for b in (d,d+1):
                    for cls in ("any","mon"):
                        allowed=(d,) if cls=="mon" or d==b else range(u+delta,d+1)
                        truth=set().union(*(brute(u,k,delta) for k in allowed))
                        cases+=1
                        for p in product(*(range(c+2) for c in cap)):
                            answer=test_profile(b-delta,b,d,u,p,cls)
                            assert answer==(p in truth),(b,d,u,delta,cls,p)
                            tests+=1
                            accepted+=answer
    # Same total, opposite outcomes despite all one-rank and incidence bounds.
    for cls in ('mon','any'):
        assert not test_profile(3,4,4,2,(3,6,1),cls)
        assert test_profile(3,4,4,2,(4,5,1),cls)
    ex=[dict(p=p,possible=test_profile(3,4,4,2,p)) for p in [(2,2,1),(2,5,1),(2,4,2),(4,6,2)]]
    print(json.dumps(dict(domains=cases,queries=tests,accepted=accepted,examples=ex),indent=2))
if __name__=="__main__":
    if not __debug__:raise SystemExit("Run without -O")
    check()
