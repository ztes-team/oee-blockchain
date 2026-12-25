"""Tests for Sections 4.2.4, 4.3.5–7, 4.7.8–9 and B.6 (v1.25). Python >=3.10, standardna biblioteka.
Run without -O. The optional comparison step uses two CSV tables after all tests.
"""
from itertools import product,permutations,combinations
from collections import Counter,defaultdict
from pathlib import Path
import argparse,csv,json
def sub(m):
    a=m
    while True:
        yield a
        if not a:return
        a=(a-1)&m

def minimal(fam):
    return {s for s in fam if not any(t!=s and t&s==t for t in fam)}

def transitive_orders(letters,required):
    """Intersect orders one at a time. Every finite poset is the
    intersection of its linear extensions. This also works with forced pairs."""
    rel={a+b:1<<i for i,(a,b) in enumerate(permutations(letters,2))}
    data={}
    for h in permutations(letters):
        if not all(h.index(x)<h.index(y) for x,y in required):continue
        data[''.join(h)]=sum(rel[a+b] for a,b in combinations(h,2))
    found=set()
    for r in data.values():
        found |= {p&r for p in found}
        found.add(r)
    for p in sorted(found):
        yield ' '.join(sorted(a for a,r in rel.items() if r&p)),{h for h in data if data[h]&p==p}

def collapse(h,alphabet):
    return sum(1<<alphabet.index(x) for x in h[:h.index('D')])

def cells(dom,select):
    """A cell comprises all cuts sharing the signs of the chosen coordinates."""
    family=set()
    for s in sub(select):
        buckets=defaultdict(list)
        for x in dom:buckets[x&s].append(x)
        family.update(map(tuple,buckets.values()))
    return family

def price_cases():
    """Four kinds of rows, based at 000. Include invisible differences."""
    nums=Counter()
    order=sorted(range(8),key=int.bit_count)
    for codes in product(range(4),repeat=7):
        diff_q=[i+1 for i,t in enumerate(codes) if t==3]
        residue=[i+1 for i,t in enumerate(codes) if t==2]
        for z in order:
            nums['instances']+=1
            possible=[s for s in order if s&z==s]
            q=[s for s in possible if all(s&t for t in diff_q)]
            u=[s for s in possible if all(s&t for t in residue)]
            b=[s for s in possible if all(s&t for t in diff_q+residue)]
            # Local variant for arbitrary Z, also in the presence of empty intersections.
            condition=all(any((y&z&~x)==0 for y in diff_q) for x in diff_q+residue)
            # Compare with supports of all false alternatives, including the
            # degenerate case of empty families; construct a separating S.
            if not condition:
                x=next(x for x in residue if all((y&z&~x)!=0 for y in diff_q))
                assert z&~x in q and z&~x not in b
            elif not q:
                nums['both_empty']+=1
            if condition and b:
                nums['same_and_attainable']+=1
            assert condition==(b==q)
            nums['same_families']+=int(condition)
            if not b:
                assert not q or not u
                nums['excluded_infinite']+=1
                continue
            cb,cq,d=map(lambda t:t[0].bit_count(),[b,q,u])
            delta=cb-cq
            assert 0<=delta<=d
            assert (d==0)==(not residue)
            shortest=[s for s in q if s.bit_count()==cq]
            assert (delta==0)==any(s in b for s in shortest)
            extra=[]
            for s in shortest:
                charge=min((r&~s).bit_count() for r in b)
                # Start from the received S and enumerate the possible NEW signs.
                direct=min(t.bit_count() for t in sub(z&~s)
                           if all((t|s)&x for x in residue+diff_q))
                assert direct==charge
                assert (charge==delta)==any(t.bit_count()==cb and s&t==s for t in b)
                nums['shortest_Q_checked']+=1
                extra.append(charge)
                assert delta<=charge<=d
            nums['finite']+=1
            nums['delta_lt_d']+=int(delta<d)
            nums['strict_inside']+=int(0<delta<d)
            nums['d_positive_delta_zero']+=int(d>0 and delta==0)
            nums['different_supplements']+=int(min(extra)<max(extra))
            nums['best_more_than_delta']+=int(min(extra)>delta)
            nums['worst_more_than_delta']+=int(max(extra)>delta)
    return dict(nums)

def stress():
    """Seven events plus D. Cuts = ideals of this poset, D incomparable."""
    names='xyuvzab'
    p=['xz','yz','xa','ua','yb','vb']
    # Actual cut is the full set.
    dom=[x for x in range(128) if all(not(x>>names.index(b)&1) or (x>>names.index(a)&1) for a,b in p)]
    def solve(target):
        choices=[s for s in range(128) if all((s&x)!=s or target(x) for x in dom)]
        size=min(map(int.bit_count,choices))
        return choices,[''.join(a for i,a in enumerate(names) if s>>i&1) for s in choices if s.bit_count()==size]
    qs,shortq=solve(lambda x:x&3==3)
    bs,shortb=solve(lambda x:x&15==15)
    _,shortd=solve(lambda x:x&3!=3 or x&15==15)
    ext=min((x&~16).bit_count() for x in bs)
    assert shortq==['z'] and shortb==['ab'] and len(shortd[0])==ext==2
    return {'order':p,'cuts':len(dom),'short_Q':shortq,'short_B':shortb,'short_d':shortd,
        'delta':len(shortb[0])-len(shortq[0]),'r_z':ext,'d':len(shortd[0])}

def benchmark():
    """Renewal. Classify full event orders by explicit read and inspect all sign patterns."""
    totals=Counter();table=Counter();supp=Counter();rows_out=[]
    for p,extensions in transitive_orders('ACGHD',['AC','GH']):
        totals['P']+=1
        truth={}
        for h in extensions:
            active='1';act='-'
            for a in h:
                if a=='D':break
                if a=='G':active='2'
                if a=='H':active='3'
                if a in 'AC':act=a
            j=''.join(sorted(h.split('D')[0]))
            f=(active=='1' or (active=='2' and act!='-'))
            b=(active,act if active=='2' else '-')
            q=(active,f)
            assert j not in truth or truth[j]==(q,b)
            truth[j]=(q,b)
        for j,(q,b) in truth.items():
            totals['P_J']+=1
            options=[]
            for s in range(16):
                sel={a for i,a in enumerate('ACGH') if (s>>i)&1}
                eligible=[v for other,v in truth.items() if not sel.intersection(set(j)^set(other))]
                okq=all(q0==q for q0,b0 in eligible)
                okb=all(b0==b for q0,b0 in eligible)
                okd=all(b0==b for q0,b0 in eligible if q0==q)
                assert okb==(okq and okd)
                options.append((sel,okq,okb,okd))
            qsets=[x[0] for x in options if x[1]]
            bsets=[x[0] for x in options if x[2]]
            dsets=[x[0] for x in options if x[3]]
            cq,cb,d=[min(map(len,v)) for v in (qsets,bsets,dsets)]
            delta=cb-cq
            assert 0<=delta<=d<=1
            if not d:
                assert qsets==bsets
                totals['unique']+=1
                continue
            totals['ambiguous']+=1
            totals['g_initially_open']+=int(len({q0[0] for q0,_ in truth.values()})>1)
            qmin=[s for s in qsets if len(s)==cq]
            bmin=[s for s in bsets if len(s)==cb]
            per_s={frozenset(s):min(len(t-s) for t in bsets) for s in qmin}
            for s,price in per_s.items():
                assert delta<=price<=d
                assert (price==delta)==any(s<=t for t in bmin)
                assert price==int('C' not in s)
            topup=set(per_s.values())
            assert min(topup)==delta
            assert all((s in bsets)==('C' in s) for s in qsets)
            cat={(1,):'none',(0,1):'some',(0,):'all'}[tuple(sorted(topup))]
            table[j+'_'+cat]+=1
            supp[cat]+=1
            def encode(choices):
                return '/'.join(sorted(' '.join(sorted((a+'D' if a in j else 'D'+a) for a in s)) or '∅' for s in choices))
            rows_out.append({'P':p,'J':j,'Qmin':encode(qmin),'Bmin':encode(bmin),
                   'delta':delta,'d':d,'r_min':min(topup), 'r_max':max(topup),'category':cat,
                   'Q_costs':'/'.join(sorted(encode([s])+'='+str(t) for s,t in per_s.items()))})
    assert totals['P_J']==997 and totals['P']==355 and len(rows_out)==170
    assert (supp['none'],supp['some'],supp['all'])==(104,60,6)
    rows_out.sort(key=lambda row:(row['P'],row['J']))
    return {'counts':dict(totals),'breakdown':dict(table),'total':dict(supp)},rows_out



def monotone_rules():
    """Independent enumeration of Table 12 restricted to nondecreasing values."""
    result=Counter(); series=Counter(); control={}
    for p,rows in transitive_orders('ABGHD',['AB','GH']):
        dom=sorted({collapse(h,'ABGH') for h in rows})
        groups=cells(dom,15)
        def b(j):return (j&12,j&3 if j&12==4 else -1)
        svals={(j&3).bit_count() for j in dom if j&12==4}
        m=len(svals)
        for bits in ('000','001','011','111'):
            def q(j):
                return (j&12,bits[(j&3).bit_count()] if j&12==4 else int(not j&12))
            equal=all(len({q(x) for x in c})>1 or len({b(x) for x in c})==1 for c in groups)
            expect=m<2 or (m==2 and bits[min(svals)]!=bits[max(svals)])
            assert equal==expect
            control[p,bits]=(m,int(equal))
            result[str(m)+'_cases']+=1
            result[str(m)+'_pass']+=int(equal)
            series[bits]+=int(equal)
    return {'m':dict(result),'equal_per_rule':dict(series)},control

def direct_nesting():
    """Three data events, fixed activation, R=V. All binary functions."""
    ct=Counter()
    for p,rows in transitive_orders('xyzD',[]):
        ct['orders']+=1
        u=sorted({collapse(h,'xyz') for h in rows})
        for j in u:
            mask={s:{x for x in u if (j^x)&s==0} for s in range(8)}
            bsets={s for s,c in mask.items() if len(c)==1}
            a,=minimal(bsets)
            for f in product([0,1],repeat=len(u)):
                m=dict(zip(u,f))
                qsets={s for s,c in mask.items() if all(m[x]==m[j] for x in c)}
                q=min(map(int.bit_count,qsets))
                best={s for s in qsets if s.bit_count()==q}
                assert any(s&a==s for s in best)
                ct['actual_cases']+=1
                ct['has_nonextendable_optimum']+=int(any(s&a!=s for s in best))
    return dict(ct)

def weak_direct():
    """All nonempty cut subfamilies from three data events and D.
    Keep a fixed activation, R=V. H2'(R) requires a witness differing
    exactly at each still variable boundary coordinate, relative to j."""
    ct=Counter()
    for p,rows in transitive_orders('xyzD',[]):
        dom=sorted({collapse(h,'xyz') for h in rows})
        for j in dom:
            # A one-bit change in the full domain is exactly a frontier sign.
            border=sum(t for t in (1,2,4) if j^t in dom)
            for h in sub((1<<len(dom))-1):
                if not h>>dom.index(j)&1:continue
                subfamily=[x for i,x in enumerate(dom) if h>>i&1]
                weak=all((j^t) in subfamily for t in (1,2,4) if t&border)
                cells_s={s:[x for x in subfamily if not (x^j)&s] for s in range(8)}
                good_b={s for s,c in cells_s.items() if len(c)==1}
                assert weak==all((s in good_b)==(s&border==border) for s in range(8))
                ct['cases']+=1
                if not weak:continue
                ct['H2prime']+=1
                ct['proper_H2prime']+=int(len(dom)>len(subfamily))
                for bits in product((0,1),repeat=len(subfamily)):
                    f=dict(zip(subfamily,bits))
                    qsets={s for s,c in cells_s.items() if all(f[x]==f[j] for x in c)}
                    cq=min(map(int.bit_count,qsets))
                    best=[s for s in qsets if s.bit_count()==cq]
                    assert any(s&border==s for s in best)
                    for s in best:
                        assert (border&~s).bit_count()==min((b&~s).bit_count() for b in good_b)
                    ct['functions']+=1
                    ct['proper_functions']+=int(len(dom)>len(subfamily))
    return dict(ct)

def monotonicity():
    """All projected three-event examples under H2, including incomparable events.
    A nonincreasing rule is the complement of a nondecreasing rule, with
    identical families. Compare both all sources and direct sources."""
    c=Counter()
    for p,rows in transitive_orders('xyzD',[]):
        cuts=sorted({collapse(h,'xyz') for h in rows})
        for r in range(8):
            dom=sorted({k&r for k in cuts})
            t=(max(dom,key=int.bit_count)^min(dom,key=int.bit_count)).bit_count()
            assert t==sum(len({x&bit for x in dom})==2 for bit in (1,2,4))
            c['domains']+=1
            for f in product((0,1),repeat=len(dom)):
                val=dict(zip(dom,f))
                if any(val[a]>val[b] for a in dom for b in dom if a&b==a):continue
                c['functions']+=1
                predicted=t==0 or (t==1 and val[dom[0]]!=val[dom[-1]])
                if t==1:assert len(dom)==2
                for z in (r,7):
                    ok=all(len({val[x&r] for x in group})>1 or
                           len({x&r for x in group})==1 for group in cells(cuts,z))
                    assert ok==predicted
                c['equal']+=int(predicted)
                c['t'+str(t)]+=1
    return dict(c)

def compare(rows,path,control):
    def norm(z):
        return {frozenset(y.split()) for y in z.split('/')}
    def read_table(n):
        with (path/n).open(encoding='utf-8-sig',newline='') as stream:
            return list(csv.DictReader(stream))
    src=read_table('dokazi_011.csv')
    pol=read_table('politike.csv')
    assert len(pol)==2840
    assert control=={(r['poznate_veze'],r['F_d2'].replace(',','')):(int(r['broj_dostiznih_duzina']),int(r['isti_dovoljni'])) for r in pol if r['F_d2'].replace(',','') in ('000','001','011','111')}
    idx={(r['poznate_veze'],r['presek']):r for r in src}
    assert len(src)==len(idx)==len(rows)==len({(r['P'],r['J']) for r in rows})
    for r in rows:
        u=idx[(r['P'],r['J'])]
        for tag in 'QB':
            assert norm(u['najkraci_'+tag])==norm(r[tag+'min'])
            assert int(u['c_'+tag])==len(next(iter(norm(r[tag+'min'])))-{'∅'})
        assert int(u['razlika_cena'])==r['delta']
        assert int(u['neki_najkraci_Q_sadrzi_C'])==1-r['r_min']
        assert int(u['svaki_najkraci_Q_sadrzi_C'])==1-r['r_max']
    import sys
    print('Matched 1420 monotone policy cases and all shortest certificates for 170 cases.',file=sys.stderr)

def main():
    if not __debug__:raise SystemExit("Run without -O")
    parser=argparse.ArgumentParser()
    parser.add_argument('--compare',type=Path,help='Folder containing politike.csv and dokazi_011.csv')
    parser.add_argument('--csv',type=Path,help='New file for all 170 cases')
    args=parser.parse_args()
    results={'local_and_cost':price_cases(),'auxiliary_example':stress(),'weak_direct':weak_direct(),
             'monotonicity':monotonicity()}
    results['table13'],rows=benchmark()
    results['monotone'],control=monotone_rules()
    results['nested']=direct_nesting()
    if args.compare:compare(rows,args.compare,control)
    if args.csv:
        with args.csv.open('x',encoding='utf-8-sig',newline='') as stream:
            out=csv.DictWriter(stream,fieldnames=rows[0].keys())
            out.writeheader()
            out.writerows(rows)
    print(json.dumps(results,sort_keys=True,indent=2))
if __name__=='__main__':
    main()
