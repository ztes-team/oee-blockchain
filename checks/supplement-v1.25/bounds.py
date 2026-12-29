"""Admission Semantics v1.25. Appendix B.7, Python 3.10+, standard library only.
Imports no other program. --compare . compares the results only after the computation.
"""
from itertools import combinations, product
from collections import Counter
from functools import lru_cache
import csv, json, argparse
from pathlib import Path
if not __debug__:
    raise SystemExit("Run without -O")

@lru_cache(None)
def subsets(z):
    return tuple(s for s in range(z+1) if (s | z)==z)
def minimum(f):
    k=min(map(int.bit_count,f))
    return {s for s in f if s.bit_count()==k}
def incmin(f):
    return {t for t in f if not any(s!=t and (s|t)==t for s in f)}
def constant(items):
    return len(set(items))==1

def posets(names,required=()):
    # Each unordered pair is oriented or left incomparable.
    pairs=[(u,v) for u,v in combinations(names,2) if (u,v) not in required]
    for digits in product((-1,0,1),repeat=len(pairs)):
        p=set(required)
        for (a,b),i in zip(pairs,digits):
            if i:p.add((a,b) if i==1 else (b,a))
        if all((a,d) in p for a,b in p for c,d in p if b==c):
            yield p

def cuts(nam,p):
    # Identify possible D-prefixes by the ideal condition and the two sides of D.
    m={x:1<<i for i,x in enumerate(nam)}
    return tuple(j for j in range(1<<len(nam)) if all(
        bool(j&m[a]) if b=='D' else not (j&m[b]) if a=='D'
        else not (j&m[b]) or bool(j&m[a]) for a,b in p))

def switching():
    # G=bit 1 selects one of two declarations for X,Y. F varies independently.
    count=Counter()
    for p in posets('GXYD'):
        js=cuts('GXY',p)
        count['posets']+=1
        for r0,r1 in product((1,3,5,7),repeat=2):
            r=lambda j:(r0,r1)[j&1]
            b={j:(j&1,j&r(j)) for j in js}
            dom=sorted(set(b.values()))
            groups=[sorted({k for a,k in dom if a==g}) for g in (0,1)]
            reg={j:{s:{k for k in js if j&s==k&s} for s in range(8)} for j in js}
            bproof={j:{s for s,kset in reg[j].items() if constant(b[k] for k in kset)} for j in js}
            for vals in product((0,1),repeat=len(dom)):
                f=dict(zip(dom,vals))
                q={j:(b[j][0],f[b[j]]) for j in js}
                mono=all(f[g,i]<=f[g,k] for g,kk in enumerate(groups)
                         for i in kk for k in kk if (i&k)==i)
                all_z=direct=True
                for j in js:
                    good={s for s,rest in reg[j].items() if constant(q[k] for k in rest)}
                    assert bproof[j]<=good
                    extra=good-bproof[j]
                    if extra:all_z=False
                    if any(s&r(j)==s for s in extra):direct=False
                    front,=incmin(bproof[j]&set(subsets(r(j))))
                    opt=minimum(good&set(subsets(r(j))))
                    assert any(s&front==s for s in opt)
                    for s in opt:
                        residual=min((t&~s).bit_count() for t in bproof[j] if (t|r(j))==r(j))
                        assert residual==(front&~s).bit_count()
                        assert residual-(front.bit_count()-s.bit_count())==(s&~front).bit_count()
                        count['direct_shortest']+=1
                assert direct==all_z
                count['all_rules']+=1
                count['all_equal']+=int(all_z)
                single=len(set(q.values()))==len(dom)
                if not mono:
                    count['equal_without_value_nonmonotone']+=int(all_z and not single)
                    continue
                count['monotone_rules']+=1
                count['both_activations_different_declarations']+=int(all(groups) and r0!=r1)
                predicted=True
                for g,kk in enumerate(groups):
                    if not kk:continue
                    t=sum(len({bool(i&v) for i in kk})>1 for v in (1,2,4))
                    predicted &= (t==0 or (t==1 and len({f[g,i] for i in kk})==2))
                assert direct==predicted==single
                count['monotone_equal']+=int(direct)
    assert count['posets']==219 and count['all_rules']==17292
    return dict(count)

def local_test():
    # h0 has all coordinates zero. Each other vector is absent or carries one of
    # 3 labels indicating whether B and Q differ from their values at h0.
    # This loses no information for certificates relative to this specific h0.
    # A certificate is tested by the labels still possible after revealing signs.
    ct=Counter()
    keep={s:[x for x in range(1,8) if s&x==0] for s in range(8)}
    for labels in product(range(4),repeat=7):
        lab=(1,)+labels
        allowed={s:{lab[x] for x in keep[s]} for s in range(8)}
        for z in range(8):
            ct['checked']+=1
            QB={s for s in subsets(z) if 3 not in allowed[s]}
            BB={s for s in subsets(z) if allowed[s]<={0,1}}
            assert BB<=QB
            changes_B={x&z for x in range(1,8) if lab[x]>=2}
            changes_Q={x&z for x in range(1,8) if lab[x]==3}
            test=all(any((e|u)==u for e in changes_Q) for u in changes_B)
            assert test==(BB==QB)==(incmin(changes_Q)==incmin(changes_B))
            if not test:
                w=next(u for u in changes_B if not any((e|u)==u for e in changes_Q))
                assert (z^w) in QB-BB
            ct['same']+=int(test)
            ct['same_empty']+=int(not QB and not BB)
            ct['same_possible']+=int(bool(BB) and test)
            ct['only_Q']+=int(bool(QB) and not BB)
            if not BB:continue
            ct['finite']+=1
            best_B=minimum(BB)
            cb=next(iter(best_B)).bit_count()
            d=min(t.bit_count() for t in subsets(z) if 2 not in allowed[t])
            opt=minimum(QB)
            delta=cb-next(iter(opt)).bit_count()
            prices=[]
            for s in QB:
                # Evaluate every possible supplement without reusing the difference formula.
                r=min(t.bit_count() for t in subsets(z^s) if allowed[t|s]<={0,1})
                assert r==min((b&~s).bit_count() for b in BB)
                assert r<=d
                if s in opt:
                    assert delta<=r
                    assert (r==delta)==any((s&b)==s for b in best_B)
                    assert r-delta==min(b.bit_count()-cb+(s&~b).bit_count() for b in BB)
                    prices.append(r)
                    ct['shortest']+=1
            cq=cb-delta
            if cb:
                assert cq+max(prices)<=2*cb
                assert cq+min(prices)<=2*cb-1
                if len(opt)==1:
                    assert cq+prices[0]<=2*cb-1
                    ct['unique_positive_B']+=1
                    ct['attains_unique_bound']+=int(cq+prices[0]==2*cb-1)
                ct['positive_B']+=1
                ct['attains_arbitrary_bound']+=int(cq+max(prices)==2*cb)
                ct['attains_best_bound']+=int(cq+min(prices)==2*cb-1)
            else:
                assert prices==[0] and cq==0
            ct['never_reaches_delta']+=int(min(prices)>delta)
            ct['depends_on_proof']+=int(min(prices)!=max(prices))
    assert ct['checked']==131072
    return dict(ct)

def restricted():
    # Proper subfamilies under every P with three signs, including one switch.
    ct=Counter()
    for p in posets("GXYD"):
        js0=cuts("GXY",p)
        for mask in range(1,(1<<len(js0))-1):
            js=[j for r,j in enumerate(js0) if mask>>r&1]
            for r0,r1 in product((1,3,5,7),repeat=2):
                b={j:(j&1,j&(r1 if j&1 else r0)) for j in js}
                dom=sorted(set(b.values()))
                for j in js:
                    z=r1 if j&1 else r0
                    # Compare projected frontiers in full and reduced domains.
                    baseproj={(j^k)&z for k in js0}
                    border=sum(t for t in (1,2,4) if t in baseproj)
                    hp=all(any(((j^k)&z)==e for k in js) for e in (1,2,4) if e&border)
                    cells={s:[k for k in js if (j&s)==(k&s)] for s in subsets(z)}
                    good={s for s,remain in cells.items() if constant(b[k] for k in remain)}
                    ct['tested']+=1
                    assert hp==(good=={s for s in subsets(z) if s&border==border})
                    if not hp:continue
                    ct['proper_weak_cases']+=1
                    ct['proper_smaller_border']+=int(border!=z)
                    for bits in product((0,1),repeat=len(dom)):
                        f=dict(zip(dom,bits))
                        q={k:(k&1,f[b[k]]) for k in js}
                        full={s for s,vs in cells.items() if constant(q[k] for k in vs)}
                        singleton=all(any(((j^k)&z)==e and q[k]!=q[j] for k in js)
                                      for e in (1,2,4) if border&e)
                        assert (good==full)==singleton
                        ct['singletons_match']+=int(singleton)
                        shortest=minimum(full)
                        assert any(s&border==s for s in shortest)
                        for s in shortest:
                            add=min(t.bit_count() for t in subsets(z^s) if (s|t) in good)
                            assert add==(border&~s).bit_count()
                            assert add-(border.bit_count()-s.bit_count())==(s&~border).bit_count()
                        ct['Q_functions_by_case']+=1
    return dict(ct)

def table_13():
    # Build P independently, test Q, B, d and every supplement by prefix lengths.
    arr=[];ct=Counter();per_P=Counter()
    letters='ACGH'
    def encode(s,j):
        return ' '.join(sorted(x+'D' if j>>i&1 else 'D'+x
                    for i,x in enumerate(letters) if s>>i&1)) or '∅'
    for p in posets(letters+'D',[('G','H'),('A','C')]):
        ct['orders']+=1
        name=' '.join(sorted(a+b for a,b in p))
        cuts_p=cuts(letters,p)
        pre={j:((j&12).bit_count(),(j&3).bit_count()) for j in cuts_p}
        b={j:(g,s if g==1 else None) for j,(g,s) in pre.items()}
        q={j:(g,g==0 or g==1 and s>=1) for j,(g,s) in pre.items()}
        for j in cuts_p:
            ct['pairs']+=1
            def ok(f,s,D):return all(f[j]==f[k] for k in D if (j&s)==(k&s))
            same=[k for k in cuts_p if q[k]==q[j]]
            d=min(t.bit_count() for t in range(16) if ok(b,t,same))
            if d==0:continue
            assert d==1
            ct['open']+=1
            per_P[name]+=0
            ct['activation_open']+=int(len({v[0] for v in pre.values()})>1)
            BS=minimum({s for s in range(16) if ok(b,s,cuts_p)})
            QS=minimum({s for s in range(16) if ok(q,s,cuts_p)})
            diff=next(iter(BS)).bit_count()-next(iter(QS)).bit_count()
            rem={s:min(t.bit_count() for t in range(16) if not (s&t) and ok(b,s|t,cuts_p)) for s in QS}
            assert min(rem.values())==diff
            assert all(v==int(not s&2) for s,v in rem.items())
            cat={(0,1):'some',(0,0):'all',(1,1):'none'}[min(rem.values()),max(rem.values())]
            ct[cat]+=1;per_P[name]+=int(cat=='some')
            jname=''.join(c for i,c in enumerate(letters) if j>>i&1)
            ct[cat+'_'+jname]+=1
            arr.append(dict(P=name,J=jname,Qmin='/'.join(sorted(encode(s,j) for s in QS)),
                Bmin='/'.join(sorted(encode(s,j) for s in BS)),delta=str(diff),d=str(d),
                r_min=str(min(rem.values())),r_max=str(max(rem.values())),category=cat,
                Q_costs='/'.join(sorted(encode(s,j)+'='+str(rem[s]) for s in QS))))
    ct['P_by_count_some']=dict(sorted(Counter(per_P.values()).items()))
    ct['orders_with_choice']=sum(1 for val in per_P.values() if val)
    ct['orders_with_two_cuts']=len(per_P)
    assert (ct['orders'],ct['pairs'],ct['open'])==(355,997,170)
    return dict(ct),sorted(arr,key=lambda r:(r['P'],r['J']))

def examples():
    # Empty P, one fixed activation, direct signs. Index 1=x, 2=y, 4=z.
    def classify(js,yes,j0=0):
        valid=lambda s:[j for j in js if (j^j0)&s==0]
        V=0
        for j in js:V|=j
        same={j for j in js if yes(j)==yes(j0)}
        B={s for s in subsets(V) if len(valid(s))==1}
        Q={s for s in subsets(V) if set(valid(s))<=same}
        d=min(s.bit_count() for s in subsets(V) if len(same.intersection(valid(s)))==1)
        return dict(SB=sorted(minimum(B)),SQ=sorted(minimum(Q)),d=d,equal=(Q==B),
          supplements={str(s):min(t.bit_count() for t in subsets(V^s) if s|t in B) for s in minimum(Q)})
    a=[classify([0,1,2],bool,j) for j in (0,1,2)]
    assert all(i['equal'] for i in a) and a[1]['d']==1
    b=classify([0,2,4,3,5],lambda x:not x&1)
    assert b['SQ']==[1] and b['SB']==[6] and b['supplements']=={'1':2} and b['d']==2
    c=classify([0,1,3],lambda x:bool(x&1),3)
    assert c['SQ']==[1,2] and c['SB']==[2] and c['supplements']=={'1':1,'2':0}
    return dict(monotone_no_H2=a,non_nested_no_H2prime=b,twofold=c)

def chain_of_pairs(k,alternative=True):
    # All ideals on 5k+2 nodes, actual D last. A set of true signs s admits
    # exactly the ideals containing s. Mark a sign choice as bad if ANY such ideal
    # gives the wrong answer. Propagate these masks to all subsets by a zeta pass.
    names=[f'{x}{i+1}' for x in 'xyuaz' for i in range(k+int(x in 'ua'))]
    n=len(names); size=1<<n
    unit={s:1<<i for i,s in enumerate(names)}
    R=sum(v for s,v in unit.items() if s[0] in 'xyu')
    U=sum(v for s,v in unit.items() if s[0]=='u')
    XY=R^U
    prereq=[(unit[f'u{i}'],unit[f'a{i}']) for i in range(1,k+2)]
    for i in range(1,k+1):
        prereq += [(unit[f'x{i}']|unit[f'y{i}'],unit[f'z{i}']),
                   (unit[f'x{i}'],unit[f'a{i}']),(unit[f'y{i}'],unit[f'a{i+1}'])]
    bad=bytearray(size)
    ideals=0
    for j in range(size):
        if any(j&b and a&j!=a for a,b in prereq):continue
        ideals+=1
        answer=(j&XY)==XY or (alternative and (j&U)==U)
        # bit 0: wrong Q, bit 1: wrong B even with the same Q
        if not answer:bad[j]=1
        elif j&R!=R:bad[j]=2
    for i in range(n):
        step=1<<i
        for l in range(0,size,2*step):
            for j in range(l,l+step):bad[j]|=bad[j+step]
    qmin=minimum([s for s,code in enumerate(bad) if not code&1])
    s0,=qmin
    bmin=minimum([s for s,code in enumerate(bad) if code==0])
    d=min(s.bit_count() for s,code in enumerate(bad) if not code&2)
    r=min(t.bit_count() for t in range(size) if (t&s0)==0 and not bad[s0|t])
    cq=s0.bit_count();cb=next(iter(bmin)).bit_count()
    assert s0==sum(v for s,v in unit.items() if s[0]=='z')
    assert (cq,cb,d,r)==(k,k+1,k+1,k+1)
    assert cq+r==2*cb-1
    return dict(k=k,n=n,subsets=size,ideals=ideals,cQ=cq,cB=cb,d=d,r=r,delta=cb-cq,
                total=cq+r,only_short_Q=[s for s,v in unit.items() if s0&v],short_B_count=len(bmin))

def disjoint_chains(b):
    # Index 2*i for x_i, 2*i+1 for y_i. Enumerate all cuts and all proofs.
    xs=sum(1<<(2*i) for i in range(b))
    ys=xs<<1
    v=xs|ys
    ideals=[j for j in range(v+1) if (j&ys)>>1 & ~j ==0]
    assert len(ideals)==3**b
    cert_Q={s for s in range(v+1) if all(j&xs==xs for j in ideals if j&s==s)}
    cert_B={s for s in range(v+1) if all(j==v for j in ideals if j&s==s)}
    best_Q=minimum(cert_Q)
    assert len(best_Q)==2**b and {xs,ys}<=best_Q
    assert minimum(cert_B)=={ys}
    def completion(s):
        return min(t.bit_count() for t in subsets(v^s) if (s|t) in cert_B)
    extra=Counter(completion(s) for s in best_Q)
    assert completion(xs)==b and completion(ys)==0
    assert all(s.bit_count()==b for s in best_Q)
    return dict(b=b,cuts=len(ideals),subsets=v+1,cQ=b,cB=b,shortest_Q=len(best_Q),
                r_hist={str(k):extra[k] for k in sorted(extra)},best_total=b,worst_total=2*b)

def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    p=argparse.ArgumentParser()
    p.add_argument('--compare',type=Path)
    a=p.parse_args()
    result={}
    result['table13'],arr=table_13()
    t=result['table13']
    assert t['orders_with_choice']==52 and t['some']==60
    result['posledica2']=switching()
    result['lema4_tvr6']=local_test()
    result['proper_H2prime']=restricted()
    result['examples']=examples()
    result['original_example']=chain_of_pairs(1,False)
    result['path_family']=[chain_of_pairs(k) for k in range(1,4)]
    result['chains']=[disjoint_chains(i) for i in range(1,6)]
    one=cuts('X',[])
    q={s for s in (0,1) if constant(bool(j) for j in one if j&s==s)}
    B={s for s in (0,1) if constant(j for j in one if j&s==s)}
    assert q==B=={1}
    result['unique_b1']=dict(cQ=1,cB=1,r=0,total=1)
    if a.compare:
        with (a.compare/'dopune.csv').open(encoding='utf-8-sig',newline='') as f:
            ref=list(csv.DictReader(f))
        assert arr==sorted(ref,key=lambda t:(t['P'],t['J']))
        ex=json.loads((a.compare/'extensions-results.json').read_bytes())
        q=result['lema4_tvr6']
        for new,old in [('checked','instances'),('same','same_families'),('same_empty','both_empty'),
                        ('same_possible','same_and_attainable'),('finite','finite'),('shortest','shortest_Q_checked'),
                        ('never_reaches_delta','best_more_than_delta'),('depends_on_proof','different_supplements')]:
            assert q[new]==ex['local_and_cost'][old]
        assert json.loads((a.compare/'bounds-results.json').read_bytes())==json.loads(json.dumps(result))
        print("All 170 records and the summary values agree.",file=sys.stderr)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
