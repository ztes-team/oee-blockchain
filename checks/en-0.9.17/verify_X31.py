"""Independent audit of X31, commit 63d2f3f5db02e14e1c9b3733129e5bdcae649f03.
Run with Python 3.10+ without -O. An optional positional argument overrides the repository X31 table.
The input is the public table. The study program and ZTES are not imported.
"""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError('Run without -O')
events = 'G r1 o H r2 g3 r3 n'.split()
same = [('G','H'), ('g3','r3')]
cites = [('G','r1'), ('o','H'), ('H','r2')]

def parse(x):
    return frozenset() if x in ('∅', '') else frozenset(x.split())

def subsets(v):
    return [frozenset(c) for k in range(len(v)+1) for c in combinations(v,k)]

def ask(v, cut, terms=True):
    version = 1 + len(cut & {'G','H'})
    verdict = 'g3' in cut and (version < 3 or 'r2' in cut)
    q = (version,verdict) if terms else verdict
    required = cut if v == 'T' or version > 1 else cut & {'g3','r3'}
    b = (version,required) if v != 'T' else required
    return q, b, required

def calc(v,cuts,universe,terms=True):
    # Group histories by the restriction to each possible message.
    # Test constancy inside each class for Q, B and B conditional on Q.
    values={j:ask(v,j,terms)[:2] for j in cuts}
    qs={j:[] for j in cuts}
    bs={j:[] for j in cuts}
    ds={j:[] for j in cuts}
    for msg in universe:
        Q,B,D={},{},{}
        for j,(q,b) in values.items():
            key=j & msg
            Q.setdefault(key,set()).add(q)
            B.setdefault(key,set()).add(b)
            D.setdefault((key,q),set()).add(b)
        for j,(q,b) in values.items():
            key=j & msg
            if len(Q[key])==1: qs[j].append(msg)
            if len(B[key])==1: bs[j].append(msg)
            if len(D[key,q])==1: ds[j].append(msg)
    out={}
    for j in cuts:
        a,b,d=[len(all_sets[j][0]) for all_sets in (qs,bs,ds)]
        totals=Counter(next(len(t) for t in bs[j] if m <= t) for m in qs[j] if len(m)==a)
        out[j]=(a,b,d,tuple(sorted(totals.items())))
    return out

def profile(row):
    return (int(row['a']),int(row['b']),int(row['d']),
            tuple(tuple(map(int,y.split(':'))) for y in row['totals'].split()))

def main(file):
    with Path(file).open(encoding='utf-8-sig', newline='') as source:
        table=list(csv.DictReader(source))
    assert len(table)==396 and all(x['replayed']=='True' for x in table)
    full={}
    for v in 'CNTS':
        ev=[x for x in events if v!='S' or x!='r2']
        universe=subsets(ev)
        streams={j for j in universe if all(y not in j or x in j for x,y in same)}
        cuts={j for j in streams if v=='N' or all(y not in j or x in j for x,y in cites)}
        rows=[r for r in table if r['variant']==v]
        asked=streams if v in 'CN' else cuts
        assert len(rows)==len(asked) and {parse(r['cut']) for r in rows}==asked
        full[v]=calc(v,cuts,universe)
        for r in rows:
            j=parse(r['cut'])
            assert r['occurs']==str(j in cuts)
            if j not in cuts:
                assert v=='C' and r['refused'] and not any(r[t] for t in ('a','b','d','totals'))
                continue
            (verdict,_,required)=ask(v,j)
            assert r['admitted'] in ('True', 'False')
            assert not r['refused'] and verdict==(int(r['terms']),r['admitted']=='True')
            assert required==parse(r['required_before_D'])
            assert full[v][j]==profile(r), (r,full[v][j])
        print(v,len(asked),'attempts,',len(cuts),'realized cuts, all profiles verified')
        if v=='T':
            fixed=calc(v,cuts,universe,False)
    C,N,T,S=[full[v] for v in 'CNTS']
    common=set(C)
    after={j for j in common if 'G' in j}
    assert len(after)==48 and all(C[j]==T[j] for j in after)
    savings=Counter(N[j][1]-C[j][1] for j in after)
    assert savings=={1:18,2:24,3:6} and all(C[j][1]==N[j][1] for j in common-after)
    assert all(C[j][3][-1][0]<=N[j][3][0][0] for j in after)
    print('Matched savings after G',sorted(savings.items()),'and none before G')
    mid=parse('G r1 g3 r3 n')
    target=(3,4,4,((4,1),(5,3),(6,3),(7,1)))
    assert C[mid]==S[mid]==target and N[mid]==(3,7,5,((7,1),(8,1)))
    top=frozenset(events)
    assert C[top]==(2,4,3,((4,1),(5,1))) and N[top]==(3,6,4,((6,1),(7,1)))
    for v in 'CNS':
        pos=[j for j in full[v] if 'G' in j and 'H' not in j]
        yes=[j for j in pos if full[v][j]==full[v][mid]]
        print(v,'profile at selected cut occurs in',len(yes),'of',len(pos),'intermediate cuts')
        assert (len(yes),len(pos))==((16,48) if v=='N' else (2,24))
        if v!='N': assert set(yes)=={mid,mid-{'n'}}
    assert S[frozenset({'G'})]==(3,5,3,((5,1),(6,1)))
    print('T at selected cut, Q*:',T[mid],', Q:',fixed[mid])
    assert fixed[mid]==(2,4,4,((4,1),(5,2),(6,1)))
    lower={j for j in T if fixed[j][0]<T[j][0]}
    assert (len(lower),len(lower & after))==(36,32)
    changes={j for j in T if fixed[j]!=T[j]}
    assert (len(changes),len(changes & after))==(52,40)
    print('T profile differs at 52/60 cuts, including 40/48 after G')
    for v,expected in [('C','r1 r2 r3 n'),('N','H r1 o r2 r3 n')]:
        audits=[m for m in subsets(events) if len(m)==full[v][top][1]
                and all(not m<=j or ask(v,j)[1]==ask(v,top)[1] for j in full[v])]
        assert audits==[parse(expected)]
        print(v,'full-cut minimum audit:',expected)
    print('T costs less for the verdict alone in 36/60 cuts, including 32/48 after G')
    print('PASS. All 312 cost profiles agree with the stated goals.')
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'experiments' / 'citations-on-ztes' / 'runs.csv')
