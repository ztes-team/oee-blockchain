"""Independent checks for Proposition 7 and Theorems 4-6, v1.25. Python >= 3.10, no dependencies.
Computes from ideals, difference sets and a direct enumeration of local outputs.
No manuscript code is imported or executed. References are read only after computation.
"""
from itertools import product, combinations
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from math import comb
import sys, json, csv, argparse
if not __debug__:
    raise SystemExit("Run without -O.")

def parts(items):
    items=tuple(items)
    return tuple(frozenset(s) for n in range(len(items)+1) for s in combinations(items,n))

def layers():
    # Relative to the actual assignment 000; signs that differ form a subset.
    # All four labels: absent, same B, other B with same Q, other Q.
    # Build certificate families by intersecting the visible difference constraints.
    universe=parts('xyz')
    sol={e:{s for s in universe if e & s} for e in universe}
    zone={z:{s for s in universe if s<=z} for z in universe}
    ct=Counter()
    groups=defaultdict(Counter)
    @lru_cache(None)
    def pick(family):
        low=min(len(s) for s in family)
        return low,tuple(s for s in family if len(s)==low)
    for labels in product(range(4),repeat=7):
        f=g=set(universe)
        for diff,lab in zip(universe[1:],labels):
            if lab==3:f=f&sol[diff]
            if lab==2:g=g&sol[diff]
        for z in universe:
            ct['checked']+=1
            ok=f&zone[z]; bb=ok&g
            if not bb:continue
            ct['finite']+=1
            b,bs=pick(frozenset(bb))
            a,qs=pick(frozenset(ok))
            d,_=pick(frozenset(g&zone[z]))
            rs=[]
            for s in qs:
                # Explicitly try new signs, also cross-check with the identity.
                r=min(len(u) for u in zone[z-s] if s|u in bb)
                assert r==min(len(t-s) for t in bb)
                assert (r==b)==all(len(t)-b>=len(s&t) for t in bb)
                assert a+r-b==min(len(t)-b+len(s-t) for t in bb)
                assert (r==b-a)==any(s<=t for t in bs)
                assert b-a<=r<=d<=b
                rs.append(r)
                ct['shortest']+=1
            ct['never_reaches_delta']+=int(min(rs)>b-a)
            ct['depends_on_proof']+=int(min(rs)!=max(rs))
            if b==0:
                assert (a,d,rs)==(0,0,[0])
                ct['b0']+=1
                continue
            kmin=a+min(rs);kmax=a+max(rs)
            assert b<=kmin<=kmax<=min(len(z),a+d,2*b)
            assert kmin<=2*b-1
            assert kmin<=(b if a==b else a+d)
            assert kmax!=2*b or a==b==d
            assert kmin!=2*b-1 or b==1 or (a==b-1 and d==b and min(rs)==b)
            if len(qs)==1:assert kmax==kmin<=2*b-1
            for rec in (ct,groups[b]):
                rec['positive_B']+=1
                rec['attains_arbitrary_bound']+=int(kmax==2*b)
                rec['attains_best_bound']+=int(kmin==2*b-1)
                rec['unique_positive_B']+=int(len(qs)==1)
                rec['attains_unique_bound']+=int(len(qs)==1 and kmin==2*b-1)
                rec['miss_b']+=int(kmin>b)
    assert ct['checked']==8*4**7
    return dict(total=dict(ct),by_b={str(b):dict(v) for b,v in sorted(groups.items())})

def minimal_edges(edges):
    small=[]
    for edge in sorted(set(edges),key=lambda v:(v.bit_count(),v)):
        if not any((f&edge)==f for f in small):small.append(edge)
    return tuple(small)

def shortest(edges):
    # Branch on a required difference, with memoization and deduplication.
    @lru_cache(None)
    def solve(h):
        if not h:return (0,)
        e=h[0]
        best=10**6;sol=set()
        while e:
            bit=e&-e;e^=bit
            for sub in solve(tuple(x for x in h if not x&bit)):
                s=bit|sub
                if s.bit_count()<best:
                    sol.clear();best=s.bit_count()
                if s.bit_count()==best:sol.add(s)
        return tuple(sorted(sol))
    return solve(minimal_edges(edges))

def profile(names,ideals,basis,positive,exhaust=False):
    # Actual D is last. Bit masks are over occurrence labels, not cut indices.
    n=len(names);v=(1<<n)-1
    assert positive(v)
    q,b,given=set(),set(),set()
    def record(edges,x):
        if any((e&x)==e for e in edges):return
        edges.difference_update({e for e in edges if (e&x)==x})
        edges.add(x)
    count=0
    for j in ideals:
        count+=1
        if j&basis==basis:
            assert positive(j)
            continue
        diff=v^j
        record(b,diff)
        record(given if positive(j) else q,diff)
    ss,tt,uu=map(shortest,(q,b,given))
    a,cb,d=[f[0].bit_count() for f in (ss,tt,uu)]
    rr={s:shortest([e for e in b if not e&s]) for s in ss}
    if exhaust:
        # For the smaller instances, test every combination of signs as well.
        for family,sol in ((q,ss),(b,tt),(given,uu)):
            ok=[s for s in range(v+1) if all(s&e for e in family)]
            m=min(s.bit_count() for s in ok)
            assert tuple(s for s in ok if s.bit_count()==m)==sol
        for s,sol in rr.items():
            assert sol[0].bit_count()==min(t.bit_count() for t in range(v+1)
                   if not s&t and all(e&(t|s) for e in b))
    def labels(s):return '+'.join(x for i,x in enumerate(names) if s>>i&1) or '-'
    prices=Counter(t[0].bit_count() for t in rr.values())
    assert cb-a<=min(prices)<=max(prices)<=d<=cb
    return dict(n=n,ideals=count,a=a,b=cb,d=d,delta=cb-a,
          nQ=len(ss),nB=len(tt),S=labels(ss[0]) if len(ss)==1 else '*',
          T=labels(tt[0]) if len(tt)==1 else '*',r_min=min(prices),r_max=max(prices),
          K_min=a+min(prices),K_max=a+max(prices),
          histogram=' '.join(str(i)+':'+str(k) for i,k in sorted(prices.items())))

def model(k,h,pad=0,extra=(),exhaust=False):
    # k pairs, h>=k+1 u-events. pad compulsory singletons. extra: u_j < z_(j-1).
    assert 0<=k<h and all(2<=j<=k for j in extra)
    cols=lambda c,n:[c+str(i) for i in range(1,n+1)]
    xs,ys,us,zs,aa,ww=[cols(c,r) for c,r in zip('xyuzaw',(k,k,h,k,h,pad))]
    names=xs+ys+us+ww+zs+aa
    lower=xs+ys+us+ww
    parents={a:{u} for a,u in zip(aa,us)}
    for i,(x,y,z) in enumerate(zip(xs,ys,zs)):
        parents[z]={x,y}
        parents[aa[i]].add(x)
        parents[aa[i+1]].add(y)
    for j in extra:parents[zs[j-2]].add(us[j-1])
    enc={x:1<<i for i,x in enumerate(names)}
    mask=lambda f:sum(enc[x] for x in f)
    p=[(mask(t),enc[y]) for y,t in parents.items()]
    def generate():
        # Enumerate any subset of the lower layer, then just subsets of enabled helpers.
        for lo in range(1<<len(lower)):
            mask0=sum(top for req,top in p if req&lo==req)
            up=mask0
            while True:
                yield lo|up
                if up==0:break
                up=(up-1)&mask0
    X,U,W=mask(xs+ys),mask(us),mask(ww)
    def good(j):return j&W==W and (j&X==X or j&U==U)
    profile1=profile(names,generate(),X|U|W,good,exhaust)
    name=lambda ss:'+'.join(s for s in names if s in ss) or '-'
    assert profile1['S']==name(ww+zs) and profile1['nQ']==1
    if k>0 and h==k+1:assert profile1['nB']==1 and profile1['T']==name(ww+aa)
    assert (profile1['a'],profile1['b'],profile1['d'],profile1['r_min'])==(k+pad,h+pad,h,h-len(extra))
    return profile1

def chains(d,pad=0):
    # The first d streams have two events each, the rest only one.
    names=[q+str(i) for i in range(1,d+1) for q in ('x','y')]+['w'+str(i+1) for i in range(pad)]
    def ideals():
        for vals in product((0,1,3),repeat=d):
            base=sum(bits<<(2*i) for i,bits in enumerate(vals))
            for w in range(1<<pad):yield base|(w<<(2*d))
    required=sum(1<<i for i,q in enumerate(names) if q[0]!='y')
    row=profile(names,ideals(),(1<<len(names))-1,lambda j:j&required==required,d+pad<=4)
    assert row['nQ']==2**d and row['nB']==1
    assert row['histogram']==' '.join(str(i)+':'+str(comb(d,i)) for i in range(d+1))
    assert row['a']==row['b']==d+pad and row['d']==row['r_max']==d and row['r_min']==0
    return row

def renewal():
    # Use only the table's stated input orders, independently generate every extension.
    from itertools import permutations
    pset=set()
    names="ACGHD"
    # Construct all intersections of the 30 total orders by closure under pairwise intersection.
    allorders=[x for x in permutations(names) if x.index('A')<x.index('C') and x.index('G')<x.index('H')]
    ext=[frozenset(''.join(p) for p in combinations(x,2)) for x in allorders]
    for x in ext:pset.update({x}|{x&y for y in pset})
    assert len(pset)==355
    allS=parts('ACGH')
    out=[]; counts=Counter(); multiple=Counter()
    for P in sorted(pset,key=lambda x:' '.join(sorted(x))):
        jset={frozenset(x[:x.index('D')]) for x,edges in zip(allorders,ext) if P<=edges}
        def b(j):
            g=len(j&set("GH"))
            return (g,len(j&set("AC")) if g==1 else None)
        def q(j):
            g,s=b(j)
            return (g,g==0 or (g==1 and s>0))
        for j in sorted(jset,key=lambda j:''.join(sorted(j))):
            counts['pairs']+=1
            fq=[k for k in jset if q(k)==q(j)]
            def good(S,op,domain=jset):return all(op(k)==op(j) for k in domain if S&j==S&k)
            def shortest_sets(op):
                sets=[s for s in allS if good(s,op)]
                return [s for s in sets if len(s)==len(sets[0])]
            d=next(len(s) for s in allS if good(s,b,fq))
            if not d:continue
            assert d==1
            sq,sb=shortest_sets(q),shortest_sets(b)
            rs={s:next(len(t) for t in allS if not s&t and good(s|t,b)) for s in sq}
            tag={(0,0):'all',(0,1):'some',(1,1):'none'}[min(rs.values()),max(rs.values())]
            counts[tag]+=1
            multiple[P]+=int(tag=='some')
            def fmt(s):return ' '.join(sorted(x+'D' if x in j else 'D'+x for x in s)) or '∅'
            show=lambda S:'/'.join(sorted(fmt(s) for s in S))
            out.append(dict(P=' '.join(sorted(P)),J=''.join(sorted(j)),Qmin=show(sq),Bmin=show(sb),
               delta=str(len(sb[0])-len(sq[0])),d=str(d),r_min=str(min(rs.values())),r_max=str(max(rs.values())),
               category=tag,Q_costs='/'.join(sorted(fmt(s)+'='+str(y) for s,y in rs.items()))))
    counts.update({'orders':len(pset),'d1':len(out),'orders_d1':len(multiple),
                   'two_cuts_choice':sum(v==2 for v in multiple.values()),'one_cut_choice':sum(v==1 for v in multiple.values())})
    return dict(counts),out

def admitted(b,adverse):
    # F=1 is disclosed before Q is certified. Use the actual set, not D last.
    # For 'adverse', use G<X and Y<H (if present), with F identically true.
    # For 'best', retain exactly the cuts satisfying a monotone rule per activation.
    m=min(2,b if adverse else b-1)
    gov=tuple("GH"[:m])
    aux=tuple('w'+str(i+1) for i in range(b))
    actual=frozenset((('G',) if m else ())+((aux[0],) if adverse else ()))
    Z=parts(gov+aux)
    v=frozenset(gov);need=set(aux)
    D=[]
    for j in Z:
        if 'H' in j and 'G' not in j:continue
        if adverse:
            if aux[0] in j and 'G' not in j:continue
            if m==2 and 'H' in j and aux[1] not in j:continue
        else:
            if (j&v)!=(actual&v) and not j&need:continue
        D.append(actual^j)
    assert frozenset() in D
    def select(changes):
        sol=[]
        for s in Z:
            if sol and len(s)>len(sol[0]):break
            if all(s&e for e in changes):sol.append(s)
        return sol
    S=select([e for e in D if e&v])
    T=select([e for e in D if e])
    U=select([e for e in D if e and not e&v])
    K=[len(s)+len(select([e for e in D if e and not e&s])[0]) for s in S]
    assert len(S[0])==m and len(T[0])==len(U[0])==b and max(K)==m+b
    assert T==[frozenset(aux)]
    if adverse:assert min(K)==b
    else:assert S==[v] and min(K)==min(2*b-1,b+2)
    return dict(mode='arbitrary' if adverse else 'best',b=b,a=m,d=len(U[0]),admitted_cuts=len(D),nQ=len(S),K_min=min(K),K_max=max(K))

def experiments():
    local=layers()
    counts,rows=renewal()
    cases=[]
    for i in range(1,8):
        cases.append(dict(case='chains',change='-',**chains(i)))
    cases.append(dict(case='unique_b1',change='-',**chains(0,1)))
    for k in range(1,6):
        p=model(k,k+1,exhaust=k<=3)
        assert p['K_min']==p['K_max']==2*k+1
        cases.append(dict(case='eq6',change='-',**p))
    for k in range(2,5):
        for ell in sorted(parts(range(2,k+1)),key=lambda t:(len(t),sorted(t))):
            q=model(k,k+1,extra=ell,exhaust=k<=3)
            ref=next(t for t in cases if t['case']=='eq6' and t['a']==k)
            assert all(q[j]==ref[j] for j in ('a','b','d','S','T','nQ','nB'))
            assert q['nQ']==q['nB']==1
            assert q['r_min']==q['r_max']==k+1-len(ell)
            assert q['K_min']==q['K_max']==2*k+1-len(ell)
            cases.append(dict(case='changed',change=','.join(map(str,sorted(ell))) or '-',**q))
    triples=[]
    for b in range(1,6):
        for a in range(0,b+1):
            for d in range(b-a,b+1):
                q=chains(d,b-d) if a==b else model(a+d-b,d,b-d)
                assert q['a']==a and q['b']==b and q['d']==d
                assert q['K_min']==(b if a==b else a+d)
                assert q['K_max']==a+d
                triples.append(q)
    return dict(local=local,renewal=counts,cases=cases,triples=triples,admitted=[admitted(b,w) for b in range(1,9) for w in (True,False)]),rows

def compare(result,rows,path):
    src=json.loads((path/'bounds-results.json').read_bytes())
    with (path/'dopune.csv').open(encoding='utf-8-sig',newline='') as f:
        check=list(csv.DictReader(f))
    for key,n in result['local']['total'].items():
        if key not in ('b0','miss_b'):assert src['lema4_tvr6'][key]==n,key
    for u in src['chains']:
        v=next(v for v in result['cases'] if v['case']=='chains' and v['b']==u['b'])
        assert v['ideals']==u['cuts'] and v['K_min']==u['best_total'] and v['K_max']==u['worst_total']
        assert v['histogram']==' '.join(x+':'+str(y) for x,y in sorted(u['r_hist'].items()))
    for u in src['path_family']:
        v=next(v for v in result['cases'] if v['case']=='eq6' and v['a']==u['k'])
        for s,t in [('ideals','ideals'),('a','cQ'),('b','cB'),('d','d'),('delta','delta'),('r_min','r'),('K_min','total'),('nB','short_B_count')]:
            assert v[s]==u[t]
        assert v['S']=='+'.join(u['only_short_Q'])
    key=lambda row:(row['P'],row['J'])
    assert sorted(check,key=key)==sorted(rows,key=key)
    print('All selected aggregates, constructions and 170 rows agree.',file=sys.stderr)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser()
    p.add_argument('--compare',type=Path)
    p.add_argument('--export',type=Path)
    a=p.parse_args()
    result,rows=experiments()
    if a.compare:compare(result,rows,a.compare)
    tables={'konstrukcije.csv':result['cases'],'trojke.csv':result['triples'],'prihvaceni.csv':result['admitted']}
    if a.export:
        a.export.mkdir()
        for name,data in tables.items():
            with (a.export/name).open('x',newline='',encoding='utf-8-sig') as f:
                w=csv.DictWriter(f,fieldnames=list(data[0]))
                w.writeheader();w.writerows(data)
    if a.compare:
        assert result==json.loads((a.compare/'sharpness-results.json').read_bytes())
        for name,data in tables.items():
            with (a.compare/name).open(encoding='utf-8-sig',newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in x.items()} for x in data]
        print('All checks agree with the accompanying tables.',file=sys.stderr)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
