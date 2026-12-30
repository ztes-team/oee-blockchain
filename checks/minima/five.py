"""Independent five-event census for Theorem 7C. No repository modules. Python 3.10+."""
from itertools import combinations, product
from functools import lru_cache
from collections import Counter
import json

# Events are bits. D is incomparable. All five events are required.
atoms = [1 << i for i in range(5)]
pairs = [i|j for i,j in combinations(atoms,2)]
edges = list(combinations(range(5),2))

def orders():
    for spec in product((0,1,-1), repeat=10):
        below=[1 << i for i in range(5)]
        for (i,j),s in zip(edges,spec):
            if s==1: below[j] |= 1<<i
            if s==-1: below[i] |= 1<<j
        if all(not (row>>i&1) or row|below[i]==row for row in below for i in range(5)):
            yield below

def ideals(P):
    return [J for J in range(32) if all(not J>>i&1 or row|J==J for i,row in enumerate(P))]

@lru_cache(None)
def census(diff):
    # diff lists all nonzero symmetric differences from an actual cut.
    choices=[S for S in range(32) if all(S&v for v in diff)]
    b=min(s.bit_count() for s in choices)
    if b!=3:return ()
    excess={s:min(t.bit_count() for t in choices if s&t==s)-b for s in pairs}
    target=[s for s in pairs if excess[s]==2]
    assert len(target)==1
    x=target[0]
    # To attain U=2 the one feasible pair at that excess has to certify Q.
    # Its agreeing cuts are forced positive. Every other truth value is free.
    free=[v for v in diff if x&v]
    n=1<<len(free)
    universe=(1<<n)-1
    good={v:universe for v in diff}
    for i,v in enumerate(free):
        # Each bit of the following integer stands for a different truth table.
        B=1<<i
        good[v]=universe//((1<<B)+1)
    def cert(s,goal):
        val=universe
        for v in diff:
            if not v&s:
                val &= good[v] if goal=='Q' else universe^good[v]
        return val
    ok=universe
    for i in atoms:ok &= ~cert(i,'Q') # no certificate shorter than two
    for s in pairs:ok &= ~cert(s,'conditional') # d > 2, and d <= b
    if not ok:return (n,0,{})
    # Split the surviving tables by their sets of shortest certificates.
    partition={():ok}
    for s in pairs:
        C=cert(s,'Q')
        nxt={}
        for g,mask in partition.items():
            take=mask&C
            if take:nxt[g+(s,)]=take
            if mask^take:nxt[g]=mask^take
        partition=nxt
    # Derive every possible implication pairing, independently of Lemma 6.
    T=31^x
    xs=[i for i in atoms if i&x]
    ys=[i for i in atoms if i&T]
    assert all((universe^good[i])&ok==0 for i in ys)
    partners=[[y for y in ys if all(v&y or not v&u for v in diff)] for u in xs]
    assert all(partners)
    stats=Counter()
    for G,mask in partition.items():
        p=tuple(sum(excess[s]==j for s in G) for j in range(3))
        for y,z in product(*partners):
            assert y!=z
            phi=dict(zip(xs,(y,z)))
            layers={}
            for s in G:
                h=s&x
                ph=sum(phi[v] for v in xs if h&v)
                assert not s&ph
                o=T & ~(s|ph)
                assert o.bit_count()==1 and s==h|(T&~(o|ph))
                layers.setdefault(o,set()).add(h)
            assert 0 in layers[T^(y|z)]
            assert any(x in layer for layer in layers.values())
            for layer in layers.values():
                for h in layer:
                    for v in xs:assert h&~v in layer
        assert 1<=p[0]<=3 and p[2]==1 and 2<=p[1]<=p[0]+1
        stats[str(p)]+=mask.bit_count()
    assert sum(stats.values())==ok.bit_count()
    return n,ok.bit_count(),dict(stats)

def main():
    c=Counter()
    profiles=Counter()
    mixed=Counter()
    for P in orders():
        c['labelled_posets']+=1
        direct_matching=sum(m.bit_count()-1 for m in P)==2 and len({i for i,v in enumerate(P) if v.bit_count()>1})==2 and len({v^(1<<i) for i,v in enumerate(P) if v.bit_count()>1})==2
        cuts=ideals(P)
        for J in cuts:
            c['order_cut_pairs']+=1
            row=census(tuple(sorted(v^J for v in cuts if v!=J)))
            if not row:continue
            c['pairs_b3']+=1
            n,q,freq=row
            c['candidate_tables_after_forcing_top']+=n
            if not q:continue
            c['pairs_with_witness']+=1
            c['selected_tables']+=q
            profiles.update(freq)
            if not direct_matching:c['selected_outside_two_disjoint_chains']+=q
            if J not in [0,31]:
                mixed.update(freq)
                c['selected_mixed_cut']+=q
    assert c['labelled_posets']==4231 and c['order_cut_pairs']>0
    assert len(profiles)==6 and {sum(map(int,p[1:-1].split(','))) for p in profiles}==set(range(4,9))
    return dict(counts=dict(c),profiles=dict(sorted(profiles.items())),mixed=dict(sorted(mixed.items())))
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    print(json.dumps(main(),indent=2))
