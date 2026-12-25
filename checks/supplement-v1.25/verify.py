"""Admission Semantics v1.25. Stand-alone exhaustive check with no external modules.
Run python -I -B verify.py in a directory of your choice. Results go to stdout.
"""
from itertools import combinations, permutations, product
from collections import Counter
import json
import sys

TWO = "GHAB"
D = "D"

def bag(xs):
    a = sorted(xs)
    for n in range(len(a)+1):
        for c in combinations(a,n):
            yield frozenset(c)

def closure(edges, nodes):
    p = set(edges)
    for m in nodes:
        p |= {x+y for x in nodes for y in nodes if x+m in p and m+y in p}
    return frozenset(p)

def posets():
    base = {"GH","AB"}
    pairs = [i+j for i,j in combinations(TWO+D,2) if i+j not in base]
    assert len(pairs)==8
    ps=set()
    for ch in product(range(3),repeat=8):
        p = closure(base|{s if a==1 else s[::-1] for s,a in zip(pairs,ch) if a},TWO+D)
        if not any(x+x in p for x in TWO+D):
            ps.add(p)
    return sorted(ps,key=lambda p:sorted(p))

def extensions(xs,base):
    return {s:frozenset(a+b for a,b in combinations(s,2))
            for s in map(''.join,permutations(xs+D))
            if all(s.index(a)<s.index(b) for a,b in base)}

def prefix(s):
    return frozenset(s[:s.index(D)])

def profile(s):
    # Compute from the chronological input. All other admission guards are true.
    policy = 'd1'
    consent = 'initial'
    for a in s:
        if a==D:
            basis=(policy,consent if policy=='d2' else None)
            both = (policy=='d2' and consent=='A')
            return {'version':policy,'both':both,'admit':policy=='d1' or both,
                    'basis':basis,'cut':tuple(sorted(prefix(s)))}
        if a in 'GH': policy = {'G':'d2','H':'d3'}[a]
        if a in 'AB': consent = a
    raise ValueError(s)

def boundary(p,r,j):
    left = {x for x in r & j if x+D not in p}
    right= {x for x in r - j if D+x not in p}
    return (frozenset(x for x in left if not any(x+y in p for y in left)),
            frozenset(x for x in right if not any(y+x in p for y in right)))

def covers(p,bound,j,s):
    low,high=bound
    return (all(any(u==x or u+x in p for x in s&j) for u in low) and
            all(any(u==x or x+u in p for x in s-j) for u in high))

def certify(p,actual,bycut,xs):
    # The proof target includes the entire governance stream, plus consent
    # exactly if d2 is active. X and Y are independent order witnesses.
    r=frozenset("GHAB" if "G" in actual and "H" not in actual else "GH")
    bl,br=boundary(p,r,actual)
    forced=bl|br
    reference=bycut[actual]["basis"]
    for i in bycut:
        assert (bycut[i]["basis"]==reference)==(r&i==r&actual)
    feasible=[]
    yes=[]
    given_acceptance=[]
    for t in bag(xs):
        same=[w for k,w in bycut.items() if k&t==actual&t]
        # Independent comparison of every order still possible after disclosure.
        ok=all(f["basis"]==reference for f in same)
        assert ok==covers(p,(bl,br),actual,t)
        if t<=r:
            assert ok == (forced<=t)
        if ok: feasible.append(t)
        if bycut[actual]["admit"] and all(f["basis"]==reference for f in same if f["admit"]):
            given_acceptance.append(t)
        if all(f["admit"]==bycut[actual]["admit"] for f in same):
            yes.append(t)
    assert forced in feasible
    if bycut[actual]["admit"]:
        assert len(given_acceptance[0]) <= len(feasible[0])
    return {"cut":''.join(sorted(actual)),"outcome":bycut[actual]["admit"],
            "basis":reference, "direct":''.join(sorted(forced)),
            "known_acceptance_size":len(given_acceptance[0]) if given_acceptance else None,
            "admission_size":len(yes[0]), "best_size":len(feasible[0]),
            "optimal":[''.join(sorted(t)) for t in feasible if len(t)==len(feasible[0])]}

def one(p,orders,xs):
    ex={s:profile(s) for s,b in orders.items() if p<=b}
    assert ex
    bycut={}
    for s,f in ex.items():
        assert bycut.setdefault(prefix(s),f)==f
    required={"GD","DH","AD","DB"}
    t=closure(p|required,xs+D)
    status="all" if required<=p else "none" if any(z+z in t for z in xs+D) else "mixed"
    labels={}
    pairs={}
    for key in next(iter(ex.values())):
        val={v[key] for v in ex.values()}
        if key in ("admit","both"):
            labels[key]="mixed" if len(val)>1 else ("all" if True in val else "none")
        adjacent=None
        for s in ex:
            i=s.index(D)
            if i==len(s)-1: continue
            a=s[:i]+s[i+1]+D+s[i+2:]
            if a in ex and ex[a][key]!=ex[s][key]:
                adjacent=(s,a)
                break
        assert (len(val)>1)==bool(adjacent)
        pairs[key]=adjacent
    assert labels["both"]==status
    # Exact cut bounds, reached at the earliest and latest legal D.
    lo=frozenset(x for x in xs if x+D in p)
    hi=frozenset(x for x in xs if D+x not in p)
    assert lo in bycut and hi in bycut and all(lo<=j<=hi for j in bycut)
    assert (lo==hi)==(len(bycut)==1)
    return {"order":sorted(p),"extensions":len(ex),"labels":labels,
            "swaps":pairs,"cuts":[certify(p,j,bycut,frozenset(xs)) for j in bycut]}

def witness_check(p,actual,choices,permitted):
    # One call corresponds to (P, actual cut, admissible family, allowed sources).
    # A candidate witness changes the *basis*, not merely the Boolean verdict.
    r=frozenset("GHAB" if "G" in actual and "H" not in actual else "GH")
    bd=boundary(p,r,actual)
    bad={u^actual for u in choices if choices[u]!=choices[actual]}
    assert bad=={u^actual for u in choices if (u^actual)&r}
    failures=[]
    for x in sorted(bd[0]|bd[1]):
        cx=frozenset(s for s in permitted if s==x or
             (x in bd[0] and s in actual and x+s in p) or
             (x in bd[1] and s not in actual and s+x in p))
        if not any((diff&permitted)<=cx for diff in bad):
            failures.append(x)
    suff=[]
    predicted=[]
    for s in bag(permitted):
        if all(choices[u]==choices[actual] for u in choices if u&s==actual&s):
            suff.append(s)
        if covers(p,bd,actual,s):predicted.append(s)
    assert set(predicted)<=set(suff)
    assert (not failures)==(suff==predicted)
    if permitted==r:
        assert (not failures)==all(any(d&r=={x} for d in bad) for x in bd[0]|bd[1])
    def low(v):
        return len(v[0]) if v else None
    return {'miss':''.join(failures),'exact':not failures,'covered_min':low(predicted),
            'true_min':low(suff),'equal_price':low(predicted)==low(suff),
            'counter':next((''.join(sorted(s)) for s in suff if s not in predicted),None)}

def admission_families(details,ex):
    rows=[]
    counts={nm:Counter() for nm in ('given','common')}
    for pi,o in enumerate(details,1):
        p=frozenset(o['order'])
        ok={t:q for t,q in ex.items() if p<=q and profile(t)['admit']}
        if not ok:continue
        common=frozenset.intersection(*ok.values())
        choices={prefix(t):profile(t)['basis'] for t in ok}
        for c in o['cuts']:
            if not c['outcome']:continue
            j=frozenset(c['cut'])
            item={'number':pi,'cut':c['cut'],'common_order':sorted(common)}
            for name,graph in [('given',p),('common',common)]:
                result=witness_check(graph,j,choices,frozenset(TWO))
                assert result['true_min']==c['known_acceptance_size']
                if name=='given':assert result['covered_min']==c['best_size']
                has_all=all(t in ok for t,q in ex.items() if graph<=q)
                assert not has_all or result['exact']
                result['H2']=has_all
                counts[name]['cases']+=1
                counts[name]['complete']+=int(has_all)
                counts[name]['exact']+=int(result['exact'])
                counts[name]['equal_price_only']+=int(result['equal_price'] and not result['exact'])
                counts[name]['over']+=int(not result['equal_price'])
                item[name]=result
            rows.append(item)
    assert len(rows)==475 and counts['given']['over']==201
    return counts,rows

def time_example():
    # Fixed candidate, event label 90 and deadline 100 (inclusive).
    # The example is deliberately independent of any specific implementation.
    base=extensions(TWO,{"GH","AB","GD","DH","AD","DB"})
    worlds=[(h,t) for h in sorted(base) for t in range(98,104)]
    def target(h,t):
        assert profile(h)['admit'] and 90<=t
        return t<=100
    def outputs(key):
        ans={}
        for h,t in worlds:ans.setdefault(key(h,t),set()).add(int(target(h,t)))
        return {str(k):sorted(v) for k,v in ans.items()}
    layers={'exact':outputs(lambda h,t:t),'pairs':outputs(lambda h,t:98+2*((t-98)//2)),
            'all':outputs(lambda h,t:'all'),'predicate':outputs(lambda h,t:int(t<=100))}
    assert layers['pairs']=={'98':[1],'100':[0,1],'102':[0]}
    assert all(len(x)==1 for x in layers['exact'].values())
    assert all(len(x)==1 for x in layers['predicate'].values())
    assert layers['all']['all']==[0,1]
    comparisons=0
    for s in bag(TWO):
        for h,t in worlds:
            compatible={target(u,z) for u,z in worlds if (prefix(h)&s)==(prefix(u)&s)
                        and (z-98)//2==(t-98)//2}
            assert (len(compatible)==2)==(t in (100,101))
            comparisons+=1
    return {'orders':len(base),'worlds':len(worlds),'comparisons':comparisons,
            'layers':layers,'event_time':90,'inclusive_deadline':100}

def test_small_examples():
    # R=Z={x,y}. Concrete examples in 4.3.5.
    def minsets(family,t):
        return [''.join(sorted(q)) for q in bag('xy')
                if all(v==t or q&(frozenset(t)^frozenset(v)) for v in family)]
    single=minsets(['','x','y'],'')
    coupled=minsets(['x','y'],'x')
    chain=minsets(['','xy'],'xy')
    assert single==['xy'] and coupled==chain==['x','y','xy']
    return {'independent':single,'opposite':coupled,'chain':chain}

def main():
    ex=extensions(TWO,["GH","AB"])
    assert len(ex)==30 and sum(profile(s)["both"] for s in ex)==4
    details=[one(p,ex,TWO) for p in posets()]
    labels={q:Counter(row["labels"][q] for row in details) for q in ("both","admit")}
    differing={q:sum(bool(row["swaps"][q]) for row in details)
               for q in ("admit","both","version","cut","basis")}
    special=[row for row in details if row["labels"]["admit"]=="all" and row["swaps"]["version"]]
    assert all(set(a for a,b in zip(*r["swaps"]["version"]) if a!=b)=={"G","D"} for r in special)
    cuts=[c for row in details for c in row["cuts"]]
    npos=sum(c["outcome"] for c in cuts)
    assert all(c["admission_size"]<=c["best_size"]<=len(c["direct"]) for c in cuts)
    assert len(details)==355 and len(special)==15
    assert labels["both"]=={"all":9,"none":166,"mixed":180}
    assert labels["admit"]=={"all":74,"none":81,"mixed":200}
    conditioned=[c for c in cuts if c["outcome"]]
    assert all(c["best_size"]==c["known_acceptance_size"] for r in details if r["labels"]["admit"]=="all" for c in r["cuts"])
    summary={"orders":len(ex), "partial_orders":len(details), "labels":labels,
             "swaps":differing,"accept_all_multiple_versions":len(special),
             "poset_cut_pairs":len(cuts), "accepted_cut_pairs":npos,
             "subsets_tested":16*len(cuts),
             "accepted_unfiltered":Counter(c["best_size"] for c in conditioned),
             "accepted_filtered":Counter(c["known_acceptance_size"] for c in conditioned),
             "saved_when_known":sum(c["known_acceptance_size"]<c["best_size"] for c in conditioned),
             "direct_minima":Counter(len(c["direct"]) for c in cuts),
             "extended_minima":Counter(c["best_size"] for c in cuts),
             "admission_minima":Counter(c["admission_size"] for c in cuts),
             "strict_improvement":sum(c["best_size"]<len(c["direct"]) for c in cuts),
             "more_for_basis":sum(c["admission_size"]<c["best_size"] for c in cuts),
             "more_for_basis_accepted":sum(c["admission_size"]<c["best_size"] and c["outcome"] for c in cuts)}
    xs=TWO+"XY"
    base={"GX","AX","XY","YH","YB"}
    trace=one(closure(base,xs+D),extensions(xs,base),xs)
    target=next(z for z in trace["cuts"] if z["cut"]=="AGX")
    assert target["direct"]=="ABGH" and target["optimal"]==["XY"]
    summary["with_markers"]={"extensions":trace["extensions"],"cuts":len(trace["cuts"]),
                             "target":target,"subsets":64*len(trace["cuts"])}
    summary['witness_checks'],families=admission_families(details,ex)
    summary['time']=time_example()
    summary['local_examples']=test_small_examples()
    return {"summary":summary,"cases":details,"markers":trace,"admission_families":families}

if __name__=="__main__":
    if not __debug__: raise SystemExit("Run without -O")
    result=main()
    print(json.dumps(result["summary"] if "--summary" in sys.argv else result,
                     indent=2,sort_keys=True))
