"""Checks for the adjacent-swap criterion, joint query Q and consent renewal.
Admission Semantics v1.25. Standard Python 3.10+, no network or dependencies.
Print a JSON report. Optionally compare with results.json and regenerate CSV files.
"""
from itertools import combinations, permutations, product
from collections import Counter
from pathlib import Path
import argparse, csv, json

def powers(v):
    return [frozenset(s) for n in range(len(v)+1) for s in combinations(sorted(v),n)]

def label(s):
    return ''.join(sorted(s))

def cut(row):
    return frozenset(row[:row.index('D')])

def all_posets(v, fixed=()):
    """Generate the transitive relations directly, skipping nontransitive choices."""
    pairs = [a+b for a,b in combinations(sorted(v+'D'),2)
             if a+b not in fixed and b+a not in fixed]
    for choice in product((0,1,-1),repeat=len(pairs)):
        p = frozenset(fixed) | {x[::s] for x,s in zip(pairs,choice) if s}
        if all(a+d in p for a,b in p for c,d in p if b==c):
            yield p

def linear(v):
    return {''.join(t):frozenset(a+b for a,b in combinations(t,2))
            for t in permutations(v+'D')}

def adjacent(rows):
    """Each legal exchange of D with its right neighbour, counted once."""
    for t in sorted(rows):
        i = t.index('D')
        if i+1<len(t):
            u=t[:i]+t[i+1]+'D'+t[i+2:]
            if u in rows:
                yield t,u,t[i+1]

def consistent(j,k,s):
    return j & s == k & s

def sufficient(family,j,subsets,values):
    # Direct universal test on every surviving alternative, never using adjacency.
    return {s for s in subsets if all(values[k]==values[j] or not consistent(j,k,s)
                                      for k in family)}
def cost(sets):
    return min(map(len,sets))

def shortest(sets):
    return sorted(label(s) for s in sets if len(s)==cost(sets))

def test_criterion(rows,v,b,q,good_b=None):
    fam=set(map(cut,rows))
    subs=powers(v)
    assert all(b[j]!=b[k] or q[j]==q[k] for j in fam for k in fam)
    if good_b is None:
        good_b={j:sufficient(fam,j,subs,b) for j in fam}
    good_q={j:sufficient(fam,j,subs,q) for j in fam}
    assert all(good_b[j]<=good_q[j] for j in fam)
    # Inspect the full order graph, independently of the sufficient sets.
    clash=[]
    for t,u,x in adjacent(rows):
        i,k=cut(t),cut(u)
        if b[i]!=b[k] and q[i]==q[k]:
            s=frozenset(v)-{x}
            assert s in good_q[i]-good_b[i] and s in good_q[k]-good_b[k]
            clash.append((t,u,x,label(s)))
    assert (not clash)==(good_b==good_q)
    return good_q,clash

def payments(data,targets,edges):
    v='ABGH'
    fixed=('GH','AB')
    posets=sorted(all_posets(v,fixed),key=lambda p:sorted(p))
    ids={p:k for k,p in enumerate(posets,1)}
    if data is not None:
        ids={frozenset(d['order']):k for k,d in enumerate(data['cases'],1)}
        assert ids.keys()==set(posets) and len(data['cases'])==355
    universe=linear(v)
    assert sum(set(fixed)<=r for r in universe.values())==30 and len(posets)==355
    sub=powers(v)
    counts={k:Counter() for k in ['total','accepted','refused']}
    freq={k:Counter() for k in 'gFQB'}
    variants={}
    for p in sorted(ids,key=ids.get):
        pid=ids[p]
        rows={t for t,r in universe.items() if p<=r}
        family=sorted(set(map(cut,rows)),key=label)
        g={j:len(j&set('GH')) for j in family}
        s={j:len(j&set('AB')) for j in family}
        b={j:(g[j],s[j] if g[j]==1 else None) for j in family}
        gb={j:sufficient(family,j,sub,b) for j in family}
        for table in product((0,1),repeat=3):
            key=''.join(map(str,table))
            f={j:table[s[j]] if g[j]==1 else int(g[j]==0) for j in family}
            q={j:(g[j],f[j]) for j in family}
            gq,clash=test_criterion(rows,v,b,q,gb)
            # Theorem on parity, without walking the order graph.
            offsets={(g[j], (f[j]+g[j]+(s[j] if g[j]==1 else 0))%2) for j in family}
            parity=(len(offsets)==len(set(g.values())))
            assert parity==(not clash)==(gq==gb)
            equal_cost=all(cost(gq[j])==cost(gb[j]) for j in family)
            vs=variants.setdefault(key,Counter())
            vs.update(pairs=1,equivalent=int(not clash),counterexample=int(bool(clash)),
                      same_minima=int(equal_cost))
            edges.append([pid,' '.join(sorted(p)),','.join(key),len(rows),int(not clash),
                          int(gq==gb),int(parity),int(equal_cost),len(clash),
                          *(clash[0] if clash else ('','','',''))])
            if key!='010':
                continue
            assert not clash
            accepts=[k for k in family if f[k]]
            if data is not None:
                d=data['cases'][pid-1]
                old={r['cut']:r for r in d['cuts']}
                assert len(rows)==d['extensions'] and set(old)==set(map(label,family))
            for j in family:
                # Compute sufficient sets again on actual full rows, without grouping cuts.
                good={k:sufficient(family,j,sub,z) for k,z in [('F',f),('g',g)]}
                good.update(B=gb[j],Q=gq[j])
                for x,z in [('F',f),('g',g),('B',b),('Q',q)]:
                    assert good[x]=={a for a in sub if len({z[cut(t)] for t in rows
                                                             if consistent(j,cut(t),a)})==1}
                costs={k:cost(goods) for k,goods in good.items()}
                for k,c in costs.items():
                    freq[k][c]+=1
                assert max(costs['g'],costs['F'])<=costs['Q']==costs['B']
                conditional=None
                if f[j]:
                    cb=sufficient(accepts,j,sub,b)
                    assert cb==sufficient(accepts,j,sub,g)
                    conditional=cost(cb)
                if data is not None:
                    r=old[label(j)]
                    assert r['best_size']==costs['B'] and r['admission_size']==costs['F']
                    assert r['outcome']==f[j] and r['basis'][0]=='d'+str(g[j]+1)
                    assert sorted(r['optimal'])==shortest(gb[j])
                    assert r['known_acceptance_size']==conditional
                for grp in ['total','accepted' if f[j] else 'refused']:
                    counts[grp].update(n=1, choices=len(sub),
                                       B_gt_F=int(costs['B']>costs['F']),
                                       B_gt_g=int(costs['B']>costs['g']),
                                       B_gt_Q=int(costs['B']>costs['Q']),
                                       F_zero_B_positive=int(costs['F']==0<costs['B']))
                targets.append([pid,' '.join(sorted(p)),label(j),'d'+str(g[j]+1),f[j],
                                *(costs[k] for k in 'FgQB'),len(gb[j]),int(gb[j]==gq[j]),
                                conditional])
    assert len(targets)==997 and counts['total']['B_gt_F']==226
    assert len(edges)==2840 and sum(v['equivalent'] for v in variants.values())==2232
    assert sum(v['same_minima']-v['equivalent'] for v in variants.values())==50
    return {'groups':counts,'histograms':freq,'policies':variants,
            'policy_order_pairs':len(edges),'policy_cut_subset_triples':len(targets)*8*16}

def renewal(out):
    # 'a' grants, 'c' renews/grants, 'b' and 'e' revoke in different models.
    configs=[
        ('obnova','ac','011',True,False,[(0,['c']),(0,['c'])]),
        ('opoziv','abc','0101',True,False,[(1,['b']),(2,['bc']),(1,['c'])]),
        ('potvrda','abc','0101',True,True,[(0,['b','c']),(0,['b','c'])]),
        ('jednake_cene','ace','0110',False,False,[(1,['a']),(2,['ac']),(2,['ce']),(1,['e'])])]
    ret={}
    for name,v,status,known_a,positive,expected in configs:
        p=frozenset(a+b for a,b in combinations(v,2)) | ({'aD'} if known_a else set())
        raw={t for t,r in linear(v).items() if p<=r}
        rows={t for t in raw if not positive or status[t.index('D')]=='1'}
        assert set.intersection(*(set(linear(v)[t]) for t in rows))==set(p)
        family=sorted(map(cut,rows),key=len)
        b={j:('d2',label(j)) for j in family}
        q={j:('d2',int(status[len(j)])) for j in family}
        sub=powers(v)
        gb={j:sufficient(family,j,sub,b) for j in family}
        gq={j:sufficient(family,j,sub,q) for j in family}
        if rows==raw:
            assert test_criterion(rows,v,b,q,gb)[0]==gq
        assert [(cost(gq[j]),shortest(gb[j])) for j in family]==expected
        facts=[]
        for j in family:
            i=len(j)
            row=v[:i]+'D'+v[i:]
            border=frozenset(v[max(int(known_a),i-1):i+1])
            hp=all(any(j^k=={x} for k in family) for x in border)
            assert hp==(gb[j]=={s for s in sub if border<=s})==(not positive)
            facts.append(dict(row=row,outcome=q[j][1],min_Q=cost(gq[j]),min_B=cost(gb[j]),
                              optimal_Q=shortest(gq[j]),optimal_B=shortest(gb[j]),
                              border=label(border),H2_prime=hp))
            for s in sub:
                out.append([name,' '.join(sorted(p)),row,label(j),'d2',q[j][1],
                            label(s) or '∅',' '.join(x+'D' if x in j else 'D'+x for x in sorted(s)),
                            int(s in gq[j]),int(s in gb[j]),label(border),
                            int(border<=s),int(hp),cost(gq[j]),cost(gb[j])])
        ret[name]=dict(H2=rows==raw,all_sets_match=gb==gq,tests=len(sub)*len(rows),records=facts)
    assert len(out)==80 and not ret['jednake_cene']['all_sets_match']
    assert all(r['min_Q']==r['min_B'] for r in ret['jednake_cene']['records'])
    return ret

def controls():
    # Test the criterion for every Boolean map on the cuts of each 3-event order.
    v='xyz'
    u=linear(v)
    sub=powers(v)
    stats=Counter()
    for p in all_posets(v):
        rows={t for t,r in u.items() if p<=r}
        fam=sorted(set(map(cut,rows)),key=label)
        b={j:j for j in fam}
        gb={j:sufficient(fam,j,sub,b) for j in fam}
        stats['orders']+=1
        for values in product((0,1),repeat=len(fam)):
            q=dict(zip(fam,values))
            gq,clash=test_criterion(rows,v,b,q,gb)
            assert (not clash)==(len({(q[j]+len(j))%2 for j in fam})==1)
            stats.update(maps=1, uniform_equal=int(not clash), subset_tests=len(fam)*len(sub),
                         only_costs_equal=int(bool(clash) and all(cost(gb[j])==cost(gq[j]) for j in fam)))
    assert stats['orders']==219 and stats['maps']==2048 and stats['subset_tests']==71040
    # H2' does not ascend along a source-set inclusion.
    fam=list(map(frozenset,('','xy','uy')))
    b={j:j&set('xu') for j in fam}
    for src,wants in [('xu',['ux']),('xuy',['y'])]:
        assert shortest(sufficient(fam,fam[0],powers(src),b))==wants
    # All cuts occur, but yDx is isolated in the graph of feasible rows.
    rows={'Dxy','xDy','yDx','xyD'}
    assert len(set(map(cut,rows)))==4
    assert all('yDx' not in (i,k) for i,k,_ in adjacent(rows))
    return stats

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference',type=Path,nargs='?',help='results.json from verify.py')
    parser.add_argument('--csv',type=Path,help='new folder to create for the three CSV tables')
    a=parser.parse_args()
    data=None if a.reference is None else json.loads(a.reference.read_bytes())
    targets,swaps,renew=[],[],[]
    report={'payments':payments(data,targets,swaps),'consent':renewal(renew),
            'boolean_controls':controls()}
    if a.csv:
        a.csv.mkdir()
        for file,header,records in [
            ('ciljevi','broj_poretka poznate_veze presek aktivacija F c_F c_g c_Q c_B broj_dovoljnih_B isti_dovoljni_B_Q c_B_uz_prihvatanje',targets),
            ('zamene','broj_poretka poznate_veze F_d2 redova uslov_zamene isti_dovoljni paritet isti_minimumi spornih_zamena red1 red2 x S',swaps),
            ('obnova','ogled poznate_veze red presek aktivacija F S potvrdjene_veze dovoljno_Q dovoljno_B granica pokriveno H2_lokalno c_Q c_B',renew)]:
            with (a.csv/(file+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
                writer=csv.writer(f)
                writer.writerow(header.split())
                writer.writerows(records)
    print(json.dumps(report,sort_keys=True,indent=2))

if __name__=='__main__':
    main()
