"""Finite model check from definitions: enumerate data orders, actual cuts, required events and Boolean tables.
Normal form: no event is forced by D. Complement Q so it is true at the actual cut.
The monotone subtest checks increasing and decreasing tables (to undo complementation)."""
from itertools import permutations
from collections import Counter,defaultdict
import json
if not __debug__:raise SystemExit("Assertions must be enabled")
def bits(m):
    while m:
        t=m&-m
        yield t
        m^=t
def ideals(p):
    return [m for m in range(1<<len(p)) if all(not (m>>i&1) or not (d&~m) for i,d in enumerate(p))]
def posets(n):
    if n==0:return [()]
    perms=[]
    for ind in permutations(range(n)):
        tr=[sum(1<<k for k,j in enumerate(ind) if m>>j&1) for m in range(1<<n)]
        perms.append((ind,tr))
    result=[]
    seen=set()
    for prev in posets(n-1):
        for mask in ideals(prev):
            p=prev+(mask,)
            if p in seen:continue
            result.append(p)
            for order,tr in perms:seen.add(tuple(tr[p[j]] for j in order))
    return result
def run(n):
    orders=posets(n)
    assert len(orders)=={4:16,5:63,6:318}[n]
    V=(1<<n)-1
    sets=list(range(1<<n))
    sizes=[[s for s in sets if s.bit_count()==k] for k in range(n+1)]
    stats=Counter()
    dist=Counter()
    for p in orders:
        cuts=ideals(p)
        for J in cuts:
            diff=[J^K for K in cuts]
            # all signs true at J. Histories differing in an event agree with S iff disjoint.
            obs=[[delta for delta in diff if not delta&s] for s in sets]
            for R in range(1,V+1):
                stats['models']+=1
                # a=b and excess >=2 imply 2<=b<=N-2
                B=[not any(x&R for x in O) for O in obs]
                b=min(t.bit_count() for t in sets if B[t])
                if b<2 or b>n-2:continue
                ext=[t for t in sets if B[t]]
                K={s:min((s|t).bit_count() for t in ext) for s in sizes[b]}
                high=[s for s,k in K.items() if k>=b+2]
                if not high:continue
                # For every message S, P[S] is the set of reachable nonactual R projections.
                labels=sorted(set(x&R for x in diff)-{0})
                ident={x:1<<k for k,x in enumerate(labels)}
                P=[sum(ident[x] for x in set(d&R for d in O)-{0}) for O in obs]
                low=set(P[s] for s in sizes[b-1])
                # Q true on P[s] must not already certify a shorter message
                viable=sorted({P[s] for s in high if not any(not z&~P[s] for z in low)})
                if not viable:continue
                stats['structures_after_filter']+=1
                within=(1<<len(labels))-1
                stats['largest_projection_count']=max(stats['largest_projection_count'],len(labels)+1)
                # Traverse all Boolean tables containing at least one viable mask, once each.
                for i,M in enumerate(viable):
                    free=within^M
                    sub=free
                    while True:
                        truth=M|sub
                        if not any(not v&~truth for v in viable[:i]) and all(z&~truth for z in low):
                            stats['tables_a_eq_b_max_ge_2']+=1
                            G=Counter(K[s]-b for s in sizes[b] if not P[s]&~truth)
                            d=min(t.bit_count() for t in sets if not P[t]&truth)
                            U=max(G)
                            assert U<=d
                            if len(G)==3:
                                j=sorted(G)[1]
                                assert min(G)==0
                                points=[J&R]+[(J&R)^x for x in labels]
                                vals=[1]+[int(bool(truth&ident[v])) for v in labels]
                                def ok(direction):
                                    return all(x&~y or vals[i1]*direction<=vals[i2]*direction
                                        for i1,x in enumerate(points) for i2,y in enumerate(points))
                                mono=ok(1) or ok(-1)
                                stats['triples']+=1
                                if mono:stats['monotone_triples']+=1
                                hist=tuple(G[z] for z in (0,j,U))
                                dist[(b,d,j,U,hist,mono)]+=1
                                # Check after classifying: no other triple can fit in <=6 events.
                                assert (j,U)==(1,2)
                                assert n>=b+2+(d-2 if d==b else 0)
                                if n==b+2+(d-2 if d==b else 0):assert G[1]>=2
                                if mono:
                                    assert n>=b+d
                                    if n==b+d:assert G[1]>=d
                        if not sub:break
                        sub=(sub-1)&free
    return dict(N=n,posets=len(orders),stats=stats,hist={str(k):v for k,v in sorted(dist.items())})
if __name__=='__main__':
    print(json.dumps([run(n) for n in range(4,6)],indent=1))
