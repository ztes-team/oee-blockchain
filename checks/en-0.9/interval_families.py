"""Census on canonical orders. Only Python 3.10+ standard library.
A bit of a comparison mask identifies one event. A bit of a family
mask, indexed by a comparison mask, identifies one set of signs.
"""
from collections import defaultdict,Counter
from itertools import combinations,product
from functools import cache
from math import comb
from csv import writer
import sys
if not __debug__:raise SystemExit("Assertions required")

def sub(mask):
    x=mask
    while True:
        yield x
        if not x:break
        x=(x-1)&mask

def bits(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m-=b

@cache
def ideals(pool):
    # All downsets (including the empty family) on a labelled pool of <=3 elements.
    subsets=list(sub(pool))
    return list({sum(1<<s for s in c) for r in range(len(subsets)+1)
                 for c in combinations(subsets,r)
                 if all(set(sub(k))<=set(c) for k in c)})

def predicted(b,u,delta,d):
    # First b coordinates are y, followed by x. A y_i entails x_i for i<u.
    T=(1<<b)-1
    X=(1<<u)-1
    result=set()
    for h in range(u+delta,d+1):
        if d==b and h<d:continue
        for extension in combinations(range(u,b),h-u):
            I=X+sum(1<<i for i in extension)
            blocks=[]
            for omissions in combinations(bits(I),delta):
                R=sum(1<<i for i in omissions)
                choices=[]
                for fam in ideals(X&~R):
                    if delta==1 and not R&X and not fam:continue
                    # Record whether a message containing every x exists.
                    choices.append((sum(1<<((H<<b)|(T&~(R|H))) for H in bits(fam)),fam>>X))
                blocks.append(choices)
            for selection in product(*blocks):
                if any(full for _,full in selection):
                    result.add((I,sum(col for col,_ in selection)))
    return result

def census(b,u,out):
    V=(1<<(b+u))-1
    T=(1<<b)-1
    X=(1<<u)-1
    cuts=sorted((o for o in range(V+1) if not (o>>b)&~o),key=int.bit_count)
    assert len(cuts)==3**u*2**(b-u)
    # o denotes omitted events. A comparison mask survives iff it hits
    # every counterexample encountered so far. Keep the two goals separate.
    free=(1<<(V+1))-1
    survive={o:free^sum(1<<s for s in sub(V^o)) for o in cuts[1:]}
    audit=free
    for mask in survive.values():audit&=mask
    least=lambda f:min(s.bit_count() for s in bits(f))
    assert least(audit)==b
    extra=[min((s|a).bit_count() for a in bits(audit))-b for s in range(V+1)]
    # Values count all normalized truth tables and, separately, nondecreasing ones.
    states={(free,free):(1,1)}
    for o in cuts[1:]:
        reach=survive[o]
        nxt={}
        for (q,c),(alln,mono) in states.items():
            k=(q&reach,c)
            x,y=nxt.get(k,(0,0))
            nxt[k]=(x+alln,y+mono)
            k=(q,c&reach)
            x,y=nxt.get(k,(0,0))
            # Accepting this cut is monotone iff no previously rejected
            # superset exists. The cuts are processed from large to small.
            nxt[k]=(x+alln,y+(mono if (q>>(V^o))&1 else 0))
        states=nxt
        if len(states)>900000:raise RuntimeError('state limit')
    assert sum(v for v,_ in states.values())==2**(len(cuts)-1)
    groups=defaultdict(dict)
    sizes=[sum(1<<s for s in range(V+1) if s.bit_count()==i) for i in range(b+1)]
    for (q,c),(an,mn) in states.items():
        a=least(q)
        if a>=b:continue
        G=q&sizes[a]
        if max(extra[s] for s in bits(G))!=u:continue
        d=least(c)
        I=sum(1<<i for i in range(b) if not c>>(V^(1<<i))&1)
        assert (u+b-a<=I.bit_count()<=d)
        if mn or d==b:assert I.bit_count()==d
        cell=groups[a,d]
        na,nm=cell.get((I,G),(0,0))
        cell[I,G]=na+an,nm+mn
    checks=0
    for delta in range(1,b-u+1):
        a=b-delta
        for d in range(delta+u,b+1):
            cell=groups[a,d]
            expected=predicted(b,u,delta,d)
            actual=set(cell)
            assert actual==expected,(b,u,delta,d,len(actual),len(expected))
            expmon={k for k in expected if k[0].bit_count()==d}
            assert {k for k,(_,mn) in cell.items() if mn}==expmon
            for label,fams,idx in [('mon',expmon,1),('any',actual,0)]:
                profiles=Counter()
                for I,G in fams:
                    profile=tuple(sum(extra[s]==j for s in bits(G)) for j in range(u+1))
                    profiles[profile]+=cell[I,G][idx]
                low=2**u+(d-u-1 if delta==1 and (label=='mon' or b==d) else 0)
                top=tuple(comb(u,j)*comb(d-j,delta) for j in range(u+1))
                assert top in profiles
                for p in profiles:
                    assert p[u]>=1 and p[0]>=low-2**u+1
                    for j in range(u+1):
                        assert p[u]*comb(u,j)<=p[j]<=top[j]
                        if j:assert j*p[j]<=(u-j+1)*p[j-1]
                assert {sum(p) for p in profiles}==set(range(low,sum(top)+1))
                if (a,b,d,u)==(3,4,4,2):
                    assert set(profiles)=={(l,x,r) for l in range(2,5) for r in (1,2)
                                             for x in range(2*r,l+3)}
                    print('Six events:',label,'families',len(fams),'tables',sum(profiles.values()),
                          'profiles',len(profiles))
                out.writerow([a,b,d,u,label,len(fams),len({g for _,g in fams}),sum(profiles.values()),
                              len(profiles),low,sum(top)])
                checks+=1
    print('b',b,'U',u,'cuts',len(cuts),'merged states',len(states),'class tests',checks,flush=True)
    return checks,2**(len(cuts)-1)

if __name__=='__main__':
    with open("family_counts.csv","w",encoding="utf8",newline="") as f:
        out=writer(f)
        out.writerow(["a","b","d","U","class","distinct_I_Gamma","distinct_Gamma",
                      "normalized_tables","profiles","g_min","g_max"])
        rows=[census(b,u,out) for b in range(1,6) for u in range(2 if b==5 else b)]
    print('All class tests',sum(a for a,b in rows),'normalized tables across orders',sum(b for a,b in rows))
    print('PASS')
