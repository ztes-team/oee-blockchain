"""Admission Semantics M2M, v1.25. Independent finite checks for sections 4.2, 4.3.6, 4.7 and B.5.
Python 3.10 or newer. Standard library only. No network.
Optional --compare reads the companion CSV tables. Optional --csv creates a fresh directory.
"""
from itertools import permutations,combinations,product
from collections import Counter,defaultdict
from pathlib import Path
import argparse, csv, json, sys

def all_orders(symbols,forced=()):
    # Every finite poset is the intersection of its linear extensions.
    # Generate the meet-closure of chains, not arbitrary oriented pairs.
    chains={}
    for p in permutations(symbols+'D'):
        rel=frozenset(''.join(x) for x in combinations(p,2))
        if set(forced)<=rel:
            chains[''.join(p)]=rel
    orders=set()
    for chain in chains.values():
        orders |= {chain} | {p & chain for p in orders}
    for p in sorted(orders,key=lambda v:sorted(v)):
        rows={h for h,r in chains.items() if p<=r}
        assert frozenset.intersection(*(chains[h] for h in rows))==p
        yield p,rows

def cut(h,v):
    return sum(1<<k for k,x in enumerate(v) if h.index(x)<h.index('D'))
def tag(j,v):
    return ''.join(sorted(x for k,x in enumerate(v) if (j>>k)&1))
def swap_edges(rows,v):
    # Compare pairs of complete permutations via inversion masks.
    # Exactly one reversed pair in two linear orders means an adjacent swap.
    s={h:frozenset(combinations(h,2)) for h in rows}
    def single(t):return len(t)==1 and 'D' in next(iter(t))
    return {tuple(sorted((cut(h,v),cut(k,v)))) for h,k in combinations(rows,2)
            if single(s[h]-s[k])}

def cells(fam,n):
    # A certificate S partitions the cuts into cells by their revealed bits.
    # Bits of cert[j] encode sets S for which j's cell has one target value.
    c=[]
    for s in range(1<<n):
        partition=defaultdict(list)
        for j in fam:partition[j&s].append(j)
        c.extend((s,tuple(block)) for block in partition.values())
    return c

def proofs(fam,c,val):
    z={j:0 for j in fam}
    for s,block in c:
        if len({val[j] for j in block})==1:
            for j in block:z[j]|=1<<s
    return z

def masks(z):
    return sum(1<<s for s in range(z+1) if (s&z)==s)
def price(p):
    assert p
    return min(s.bit_count() for s in range(p.bit_length()) if (p>>s)&1)

def intervals(fam):
    # For j,k, this cell retains exactly those varying only on j XOR k.
    return [(j,k) for j,k in combinations(fam,2)
            if sum(((m^j)&~(j^k))==0 for m in fam)==2]

def offsets(fam,b,f):
    seen=defaultdict(set)
    for j in fam:
        g,part=b[j]
        seen[g].add((f[j]+part.bit_count())%2)
    return all(len(x)==1 for x in seen.values())

def review_ledger():
    v='ABGH'
    summary=Counter()
    groups={x:Counter() for x in ('accepted','refused')}
    by_m=Counter()
    policies=Counter()
    records=[]
    poset_rows=[]
    for p,rows in all_orders(v,('AB','GH')):
        fam=sorted(set(cut(h,v) for h in rows))
        c=cells(fam,4)
        edges=swap_edges(rows,v)
        assert set(intervals(fam))==edges
        g={j:(j>>2).bit_count() for j in fam}
        u={j:(j&3).bit_count() for j in fam}
        b={j:(g[j],j if g[j]==1 else j&12) for j in fam}
        pb,pg=(proofs(fam,c,val) for val in (b,g))
        levels=sorted({u[j] for j in fam if g[j]==1})
        if levels:assert levels==list(range(levels[0],levels[-1]+1))
        m=len(levels)
        by_m[str(m)]+=1
        good=0
        for i in range(8):
            key=format(i,'03b')
            f={j:int(key[u[j]]) if g[j]==1 else int(g[j]==0) for j in fam}
            q={j:(g[j],f[j]) for j in fam}
            pq=proofs(fam,c,q)
            equal=pb==pq
            adjacent=all(b[j]==b[k] or q[j]!=q[k] for j,k in edges)
            direct=all(((pb[j]^pq[j]) & masks(15 if g[j]==1 else 12))==0 for j in fam)
            assert equal==adjacent==offsets(fam,b,f)==direct
            assert all(not (pb[j]&~pq[j]) for j in fam)
            same_cost=all(price(pb[j])==price(pq[j]) for j in fam)
            good+=int(equal)
            policies['equal_sets' if equal else 'cost_only' if same_cost else 'gap']+=1
            summary['tests']+=len(fam)*16
            poset_rows.append((' '.join(sorted(p)),key,m,int(equal),int(same_cost)))
            if key!='010':continue
            assert equal
            pf=proofs(fam,c,f)
            acc=[j for j in fam if f[j]]
            ca=cells(acc,4)
            cond=proofs(acc,ca,b)
            assert cond==proofs(acc,ca,g)
            for j in fam:
                cost=[price(t[j]) for t in (pf,pg,pq,pb)]
                f0,g0,q0,b0=cost
                groups['accepted' if f[j] else 'refused'].update(
                    n=1,B_gt_F=int(b0>f0),B_gt_g=int(b0>g0),
                    B_gt_Q=int(b0>q0),Fzero_Bpos=int(f0==0<b0))
                records.append((' '.join(sorted(p)),tag(j,v),*cost,
                                price(cond[j]) if f[j] else None))
        # Of eight truth tables on 0,1,2 only the reachable consecutive entries matter.
        assert good==(8 if m<=1 else 2**(4-m))
    assert len(records)==997 and sum(by_m.values())==355
    assert sum(policies.values())==2840 and summary['tests']==127616
    return dict(groups=groups,reachable_lengths=by_m,policies=policies,**summary),records,poset_rows

def partitions(labels):
    # Canonical partitions of reachable bases, allowing non-Boolean projections.
    if not labels:
        yield {}
        return
    x=labels[-1]
    for partial in partitions(labels[:-1]):
        for name in range(max(partial.values(),default=-1)+2):
            yield {**partial,x:name}

def switching():
    # G, x, y, D. Either activation may require neither, either, or both data streams.
    # Compare arbitrary functions of B up to relabelling of their values.
    t=Counter()
    for p,rows in all_orders('Gxy'):
        fam=sorted({cut(r,'Gxy') for r in rows})
        c=cells(fam,3)
        edges=swap_edges(rows,'Gxy')
        assert set(intervals(fam))==edges
        t['posets']+=1
        for R in product((1,3,5,7),repeat=2):
            b={j:(j&1,j&R[j&1]) for j in fam}
            pb=proofs(fam,c,b)
            be=[(j,k) for j,k in edges if b[j]!=b[k]]
            vals=sorted(set(b.values()))
            t['P_R']+=1
            for psi in partitions(vals):
                y={j:psi[b[j]] for j in fam}
                py=proofs(fam,c,y)
                ok=all(y[j]!=y[k] for j,k in be)
                assert (py==pb)==ok
                assert all(not (pb[j]&~py[j]) for j in fam)
                t.update(partitions=1,multiclass=int(len(set(y.values()))>2),T1_true=int(ok),
                         T1_tests=8*len(fam))
            yes=0
            for bits in product((0,1),repeat=len(vals)):
                f0=dict(zip(vals,bits))
                f={j:f0[b[j]] for j in fam}
                q={j:(j&1,f[j]) for j in fam}
                pq=proofs(fam,c,q)
                ok=all(q[j]!=q[k] for j,k in be)
                direct=all(not ((pb[j]^pq[j])&masks(R[j&1])) for j in fam)
                assert (pq==pb)==ok==offsets(fam,b,f)==direct
                yes+=int(ok)
                t.update(boolean_maps=1,T2_true=int(ok),T2_tests=len(fam)*8)
            assert yes==2**len({j&1 for j in fam})
    assert t['posets']==219 and t['P_R']==3504
    return t

def projected(fam,b):
    # The coordinate set used here is fixed separately for each actual activation.
    groups=defaultdict(set)
    for j in fam:
        g,k=b[j]
        groups[g].add(k)
    return [((g,j),(g,k)) for g,sets in groups.items() for j,k in intervals(sorted(sets))]

def filtered():
    # All nonempty families on G,x,y. Arbitrary feasible cuts with and without projections.
    t=Counter()
    for subset in range(1,256):
        fam=[j for j in range(8) if subset>>j&1]
        c=cells(fam,3)
        edges=intervals(fam)
        for R in product((1,3,5,7),repeat=2):
            b={j:(j&1,j&R[j&1]) for j in fam}
            labels=sorted(set(b.values()))
            pb=proofs(fam,c,b)
            diff=[(j,k) for j,k in edges if b[j]!=b[k]]
            for psi in partitions(labels):
                y={j:psi[b[j]] for j in fam}
                same=proofs(fam,c,y)==pb
                assert same==all(y[j]!=y[k] for j,k in diff)
                t.update(partitions=1, Y_pass=int(same), Y_tests=8*len(fam))
            be=[(j,k) for j,k in diff if (j&1)==(k&1)]
            pe=projected(fam,b)
            count=0
            for bits in product((0,1),repeat=len(labels)):
                f0=dict(zip(labels,bits))
                f={j:f0[b[j]] for j in fam}
                q={j:(j&1,f[j]) for j in fam}
                test=all(f[j]!=f[k] for j,k in be)
                pq=proofs(fam,c,q)
                assert (pb==pq)==test
                direct=all(not ((pb[j]^pq[j])&masks(R[j&1])) for j in fam)
                assert direct==all(f0[j]!=f0[k] for j,k in pe)
                assert not test or direct
                count+=int(test)
                t.update(maps=1,sets_equal=int(test),direct=int(direct),tests=len(fam)*8)
            assert count in (0,2**len({j&1 for j in fam}))
            t.update(family_R=1,impossible=int(count==0))
    # One activation with data x,y and an optional source u. Cuts are empty, xu, xy.
    fam=[0,5,3]
    c=cells(fam,3)
    b={j:(0,j&3) for j in fam}
    f={j:int(j==5) for j in fam}
    pb,pq=proofs(fam,c,b),proofs(fam,c,f)
    assert pb!=pq and pq[0]&(1<<4) and not pb[0]&(1<<4)
    assert all(not ((pb[j]^pq[j])&masks(3)) for j in fam)
    assert set(intervals(fam))=={(0,3),(0,5),(5,3)}
    assert set(projected(fam,b))=={((0,0),(0,1)),((0,1),(0,3))}
    return t

def consents():
    ret={}
    records=[]
    for key,v,idx in [('obnova','ac',(1,2)),('opoziv','abc',(1,2,3)),
                      ('potvrda','abc',(1,3)),('jednake_cene','ace',(0,1,2,3))]:
        fam=[(1<<k)-1 for k in idx]
        c=cells(fam,len(v))
        b={j:v[:j.bit_count()] for j in fam}
        q={j:int(b[j][-1:] in ('a','c')) for j in fam}
        pb=proofs(fam,c,b)
        pq=proofs(fam,c,q)
        ret[key]=[]
        for j in fam:
            h=b[j]+'D'+v[j.bit_count():]
            best=[tag(s,v) for s in range(1<<len(v)) if (pb[j]>>s)&1 and s.bit_count()==price(pb[j])]
            ret[key].append([h,q[j],price(pq[j]),price(pb[j]),best])
            for s in range(1<<len(v)):
                records.append((key,h,tag(s,v) or '∅',q[j],(pq[j]>>s)&1,(pb[j]>>s)&1,
                                price(pq[j]),price(pb[j])))
    return ret,records

def limits():
    f={0:0,1:1,2:0,3:0}
    rows={'Dxy','xDy','yDx','xyD'}
    fam=sorted(set(cut(h,'xy') for h in rows))
    assert fam==[0,1,2,3]
    b={j:(0,j) for j in fam}
    assert all(f[j]!=f[k] for j,k in swap_edges(rows,'xy'))
    assert proofs(fam,cells(fam,2),b)!=proofs(fam,cells(fam,2),f)
    assert not offsets(fam,b,f)
    assert all((j^s) in fam for j in fam for s in (1,2))
    chain=[0,1,3]
    t={0:0,1:0,3:1}
    cb=proofs(chain,cells(chain,2),b)
    ct=proofs(chain,cells(chain,2),t)
    assert cb!=ct and all(not ((cb[j]^ct[j])&masks(1)) for j in chain)
    for answer in (0,1):
        f={0:0,3:answer}
        c=cells([0,3],2)
        assert (proofs([0,3],c,b)==proofs([0,3],c,f))==bool(answer)
        assert offsets([0,3],b,f)!=bool(answer)
    # The direct version need not be necessary when Y omits the activation.
    fam=list(range(8))
    available={j:(5 if j&1 else 3) for j in fam}
    bb={j:(j&1,j&available[j]) for j in fam}
    yy={j:int(bool(j&available[j]&6)) for j in fam}
    c=cells(fam,3)
    pb,py=proofs(fam,c,bb),proofs(fam,c,yy)
    assert bb[0]!=bb[1] and yy[0]==yy[1] and pb!=py
    assert all((pb[j]&masks(available[j]))==(py[j]&masks(available[j]))==(1<<available[j]) for j in fam)
    return dict(disconnected=sorted(rows),restricted_source=['Dxy','xDy','xyD'],
                missing_intermediate=['Dxy','Dyx','xyD','yxD'])

def mixed():
    # Interpretation of 011 with the same four positions: C now renews A.
    v='ACGH'
    cnt=Counter()
    table=Counter()
    detail=[]
    cert=[]
    for p,rows in all_orders(v,('AC','GH')):
        fam=sorted({cut(h,v) for h in rows})
        c=cells(fam,4)
        g={j:(j&12).bit_count() for j in fam}
        b={j:(g[j],j if g[j]==1 else j&12) for j in fam}
        f={j:int(g[j]==0 or (g[j]==1 and j&1)) for j in fam}
        q={j:(g[j],f[j]) for j in fam}
        pb=proofs(fam,c,b)
        pq=proofs(fam,c,q)
        mixed_g=len(set(g.values()))>=2
        if pb!=pq:
            cnt['order_diff']+=1
            cnt['order_diff_g_unknown']+=int(mixed_g)
        for j in fam:
            cq=price(pq[j]);cb=price(pb[j])
            cond=[k for k in fam if q[k]==q[j]]
            fee=price(proofs(cond,cells(cond,4),b)[j])
            gap=cb-cq
            assert 0<=gap<=fee<=1
            assert fee==int(g[j]==1 and f[j] and {5,7}<=set(fam))
            if fee:
                assert pb[j]!=pq[j] and (j in (5,7))
                # C is the only sign on which the two possible positive prefixes differ.
                bestq=[s for s in range(16) if (pq[j]>>s)&1 and s.bit_count()==cq]
                bestb=[s for s in range(16) if (pb[j]>>s)&1 and s.bit_count()==cb]
                assert bool(gap==0)==any(s&2 for s in bestq)
                assert all(bool((pb[j]>>s)&1)==bool(s&2) for s in range(16) if (pq[j]>>s)&1)
                assert all(s&2 for s in bestb)
                def describe(s):
                    return ' '.join((x+'D' if j&(1<<i) else 'D'+x) for i,x in enumerate(v) if s&(1<<i)) or '∅'
                cert.append((' '.join(sorted(p)),tag(j,v),cq,cb,gap,
                             ' / '.join(map(describe,bestq)), ' / '.join(map(describe,bestb)),
                             int(any(s&2 for s in bestq)), int(all(s&2 for s in bestq))))
                cnt['known_Q_needs_C']+=1
                cnt['known_Q_g_unknown_initially']+=int(mixed_g)
                table['A' if j==5 else 'AC',str(gap)]+=1
            else: assert pb[j]==pq[j]
            cnt['n']+=1
            cnt['price_gap']+=gap
            cnt['gap_initial_Q_known']+=int(gap and cq==0)
            cnt['gap_initial_g_unknown']+=int(gap and mixed_g)
            detail.append((' '.join(sorted(p)),tag(j,v),g[j],f[j],int(mixed_g),
                           cq,cb,gap,fee))
    assert len(detail)==997 and cnt['order_diff']==85 and cnt['known_Q_needs_C']==170
    assert cnt['price_gap']==104 and cnt['known_Q_g_unknown_initially']==132
    assert {r[1]:r[5:] for r in detail if r[0]=='AC GH' and r[1] in ('AG','ACG')}=={'AG':(3,4,1,1),'ACG':(3,3,0,1)}
    assert all(gap==cb-cq for _,_,_,_,_,cq,cb,gap,_ in detail)
    return {'counts':cnt,'grant_vs_gap':{'_'.join(k):v for k,v in table.items()}},detail,cert

def full_row_check(detail):
    # Separate control on completed attempts. Use state variables rather than cut counts.
    # Compare three questions: choose a certificate for Q; for B; for B after Q is given.
    rows={}
    for t in permutations('GHDAC'):
        if t.index('G')>t.index('H') or t.index('A')>t.index('C'):
            continue
        version='d1'
        grant=''
        before=''
        for x in t:
            if x=='D':break
            if x=='G':version='d2'
            if x=='H':version='d3'
            if x in 'AC':grant=x
            before+=x
        result=(version=='d1' or (version=='d2' and bool(grant)))
        rows[t]=(''.join(sorted(before)),(version,result),(version,grant if version=='d2' else '-'))
    for p,j,g,f,multi,cq,cb,diff,residue in detail:
        L=[h for h in rows if all(h.index(a)<h.index(b) for a,b in p.split())]
        actual=next(r for r in L if rows[r][0]==j)
        q=rows[actual][1]
        assert q==('d'+str(g+1),bool(f))
        prices=[None]*3
        for n in range(5):
            for s in combinations('ACGH',n):
                T=[r for r in L if all((x in j)==(r.index(x)<r.index('D')) for x in s)]
                sets=[{rows[r][1] for r in T},{rows[r][2] for r in T},
                      {rows[r][2] for r in T if rows[r][1]==q}]
                for i,z in enumerate(sets):
                    if prices[i] is None and len(z)==1:prices[i]=n
        assert prices==[cq,cb,residue]
    return len(detail)

def beyond():
    # Full label projection, fixed activation, 3 data streams. Arbitrary feasible cuts.
    c0=Counter()
    for bits in range(1,256):
        fam=[x for x in range(8) if (bits>>x)&1]
        c=cells(fam,3)
        eg=intervals(fam)
        b={j:(0,j) for j in fam}
        pb=proofs(fam,c,b)
        n=0
        for seq in product((0,1),repeat=len(fam)):
            f=dict(zip(fam,seq))
            ok=all(f[j]!=f[k] for j,k in eg)
            assert ok==(pb==proofs(fam,c,f))
            n+=int(ok)
            c0['truth_tables']+=1
            c0['subset_tests']+=len(fam)*8
        assert n in (0,2)
        c0['families']+=1
        c0['nonbipartite']+=int(n==0)
        c0['bipartite']+=int(n==2)
    return c0

def compare(path,records,policies,cons):
    def read(n):
        with (path/n).open('r',encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    ref=read('ciljevi.csv')
    p1=[(r['poznate_veze'],r['presek'],int(r['c_F']),int(r['c_g']),int(r['c_Q']),
         int(r['c_B']),int(r['c_B_uz_prihvatanje']) if r['c_B_uz_prihvatanje'] else None) for r in ref]
    assert sorted(records)==sorted(p1)
    ref=read('zamene.csv')
    p2=[]
    for r in ref:
        assert r['uslov_zamene']==r['paritet']==r['isti_dovoljni']
        p2.append((r['poznate_veze'],r['F_d2'].replace(',',''),int(r['isti_dovoljni']),int(r['isti_minimumi'])))
    assert sorted((p,f,x,y) for p,f,_,x,y in policies)==sorted(p2)
    p3=[(r['ogled'],r['red'],r['S'],int(r['F']),int(r['dovoljno_Q']),int(r['dovoljno_B']),
         int(r['c_Q']),int(r['c_B'])) for r in read('obnova.csv')]
    assert sorted(cons)==sorted(p3)
    print('Verified 997 cost rows, 2840 policy rows and 80 renewal rows.',file=sys.stderr)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--csv',type=Path)
    opt=parser.parse_args()
    if not __debug__:
        raise SystemExit('Use Python without -O: assertions are part of this review.')
    ledger,records,policies=review_ledger()
    grants,cons=consents()
    obj,arr,cert=mixed()
    assert len(cert)==170 and sum(r[-2] for r in cert)==66
    checks={'full_row_check':full_row_check(arr),'mixed':obj,'three_fixed':beyond(),'ledger':ledger,'renewal':grants,'limits':limits(),
            'switching':switching(),'filtered':filtered()}
    if opt.compare:
        compare(opt.compare,records,policies,cons)
    if opt.csv:
        opt.csv.mkdir(exist_ok=False)
        with (opt.csv/'politike.csv').open('x',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f)
            wr.writerow(['poznate_veze','F_d2','broj_dostiznih_duzina','isti_dovoljni','isti_minimumi'])
            wr.writerows((p,','.join(k),m,x,y) for p,k,m,x,y in policies)
        with (opt.csv/'obnova_011.csv').open('x',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f)
            wr.writerow(['poznate_veze','presek','p','F','g_nepoznato','c_Q','c_B','razlika_cena','ostatak_posle_poznatog_Q'])
            wr.writerows(arr)
        with (opt.csv/'dokazi_011.csv').open('x',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f)
            wr.writerow(['poznate_veze','presek','c_Q','c_B','razlika_cena','najkraci_Q','najkraci_B','neki_najkraci_Q_sadrzi_C','svaki_najkraci_Q_sadrzi_C'])
            wr.writerows(cert)
    print(json.dumps(checks,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
