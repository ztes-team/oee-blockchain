"""Independent audit of the order model in Admission Semantics v1.25.
Python 3.10+, no external dependencies, no use of the paper's program.
Optional argument: path to the results.json produced by verify.py.
"""
import itertools as it
from collections import Counter
import json, sys
from pathlib import Path

def bits(q):
    return (b for b in (1,2,4,8,16,32,64) if b&q)

def masks(n):
    return range(1<<n)

def posets():
    # Strict relations on five named elements. Reject any missing transitive edge.
    choices=[(0,1<<(5*a+b),1<<(5*b+a)) for a,b in it.combinations(range(5),2)]
    for vec in it.product(*choices):
        p=sum(vec)
        if all(not ((p>>(5*j))&31&~(p>>(5*i)))
               for i in range(5) for j in range(5) if (p>>(5*i+j))&1):
            yield p

def permdata():
    for t in it.permutations(range(5)):
        p=sum(1<<(a*5+b) for a,b in it.combinations(t,2))
        j=sum(1<<a for a in t[:t.index(4)])
        yield p,j,''.join('GHABD'[a] for a in t)

# A four-bit number is a subset of G,H,A,B. D has index 4.
# A bit vector with 16 bits represents a FAMILY of four-bit subsets.
U=15
ALL=(1<<16)-1
subs=[sum(1<<x for x in masks(4) if not x&~z) for z in masks(4)]
contains=[sum(1<<x for x in masks(4) if not z&~x) for z in masks(4)]
touch=[ALL^subs[U^x] for x in masks(4)]
weight=[sum(1<<x for x in masks(4) if x.bit_count()==k) for k in range(5)]
def cost(f):
    return next((i for i,w in enumerate(weight) if f&w),99)

def policy(j):
    # Prefix lengths, not simulation of an event machine.
    p=(j&3).bit_count()
    q=(j&12).bit_count()
    return (p==0 or (p==q==1)),(p,q if p==1 else -1)

def empirical(cuts,j,key):
    ans=ALL
    for k in cuts:
        if key(k)!=key(j):
            ans &= touch[k^j]
    return ans

def analyze():
    allperm=list(permdata())
    count=Counter()
    labels=Counter()
    freqs={k:Counter() for k in ('F','B','B_given_true','direct')}
    comparison={}
    distinct_minima=Counter()
    for p in posets():
        count['posets']+=1
        ext={t:j for pp,j,t in allperm if p&~pp==0}
        cuts=set(ext.values())
        assert cuts
        knownleft=sum(1<<x for x in range(4) if p&(1<<(5*x+4)))
        knownright=(p>>20)&15
        assert knownleft in cuts and (U^knownright) in cuts
        down=[0]*4
        up=[0]*4
        for x in range(4):
            up[x]=((p>>(5*x))&15)|(1<<x)
            down[x]=sum(1<<y for y in range(4) if x==y or (p>>(5*y+x))&1)
        case=(p&2 and p&(1<<13))
        if case:
            count['case_posets']+=1
            accept={k for k in cuts if policy(k)[0]}
            joint={k for k in cuts if policy(k)[1]==(1,1)}
            for test,win in [('F',accept),('both',joint)]:
                labels[test+('_all' if win==cuts else '_none' if not win else '_mixed')]+=1
            if cuts==accept and len({policy(k)[1][0] for k in cuts})>1:
                labels["all_different_version"]+=1
                assert any("DG" in t and t.replace("DG","GD") in ext for t in ext)
            order=tuple(sorted('GHABD'[a]+'GHABD'[b] for a in range(5) for b in range(5)
                               if p&(1<<(5*a+b))))
            for f,name in [(lambda k:k,'cut'),(lambda k:policy(k)[1],'B'),(lambda k:policy(k)[0],'F'),
                           (lambda k:policy(k)[1][0],'version'),(lambda k:k in joint,'joint')]:
                variable=len({f(k) for k in cuts})>1
                labels['variable_'+name]+=int(variable)
                assert variable==any(f(ext[t])!=f(ext[u]) for t in ext if t[-1]!='D'
                      for u in [t.replace('D'+t[t.index('D')+1],t[t.index('D')+1]+'D')] if u in ext)
        for j in cuts:
            count['poset_cut_pairs']+=1
            for r in masks(4):
                count['poset_cut_target_triples']+=1
                # Ground truth for B is equality on the ACTUAL R (Theorem 1).
                good=empirical(cuts,j,lambda k:k&r)
                left=j&r&~knownleft
                right=(U^j)&r&~knownright
                m=sum(1<<i for i in range(4) if up[i]&left==1<<i)
                n=sum(1<<i for i in range(4) if down[i]&right==1<<i)
                one=two=ALL
                for i in range(4):
                    if m&(1<<i): one &= touch[up[i]&j]
                    if n&(1<<i): two &= touch[down[i]&(U^j)]
                assert good==one&two
                assert good&subs[r]==contains[m|n]&subs[r]
                # A count of 99 denotes no proof.
                for z in masks(4):
                    best=cost(good&subs[z])
                    split=min(99,cost(one&subs[z&j])+cost(two&subs[z&~j]))
                    assert best==split
                    if best==99: count['unreachable_targets_with_Z']+=1
                    elif ((good&subs[z])&weight[best]).bit_count()>1:
                        count['multiple_minimum_sets_with_Z']+=1
                if case and r==(15 if policy(j)[1][0]==1 else 3):
                    assert empirical(cuts,j,lambda k:policy(k)[1])==good
                    f=cost(empirical(cuts,j,lambda k:policy(k)[0]))
                    b=cost(good)
                    c=cost(empirical(accept,j,lambda k:policy(k)[1])) if j in accept else None
                    count['case_pairs']+=1
                    count['F_less_B']+=int(f<b)
                    count['F_less_B_positive']+=int(j in accept and f<b)
                    freqs['F'][f]+=1; freqs['B'][b]+=1; freqs['direct'][(m|n).bit_count()]+=1
                    if c is not None:
                        freqs['B_given_true'][c]+=1
                        count['case_positive']+=1
                        count['smaller_given_true']+=int(c<b)
                    name=lambda k:''.join(sorted('GHAB'[i] for i in range(4) if k&(1<<i)))
                    optimal={name(k) for k in masks(4) if good&(1<<k) and k.bit_count()==b}
                    comparison[order,name(j)]=(j in accept,f,b,c,name(m|n),optimal)
    assert count['posets']==4231 and count['case_posets']==355 and len(comparison)==997
    count['tests_3a_S']=count['poset_cut_target_triples']*16
    count['tests_3c_Z']=count['tests_3a_S']
    return dict(count=count,labels=labels,frequencies=freqs),comparison

def markers():
    # All permutations and direct filtering, without a reachability procedure.
    allowed=[p for p in it.permutations("GHABXYD")
             if max(p.index("A"),p.index("G"))<p.index("X")<p.index("Y")<min(p.index("B"),p.index("H"))]
    cuts={''.join(sorted(p[:p.index('D')])) for p in allowed}
    ad={}
    for j in sorted(cuts):
        basis=lambda k:('H' in k,'G' in k,tuple(a in k for a in 'AB') if 'G' in k and 'H' not in k else ())
        opts=[]
        for n in range(7):
            for s in it.combinations("ABGHXY",n):
                if all(basis(k)==basis(j) or (set(k)^set(j))&set(s) for k in cuts):
                    opts.append(''.join(s))
        r="ABGH" if "G" in j and "H" not in j else "GH"
        direct=[s for s in opts if set(s)<=set(r)]
        assert all(set(direct[0])<=set(s) for s in direct)
        ad[j]=(direct[0],[s for s in opts if len(s)==len(opts[0])])
    assert ad['AGX']==('ABGH',['XY'])
    return {'orders':len(allowed),'cuts':len(cuts),'S':64*len(cuts),'result':ad}

def local_test():
    # Three independent events, all nonempty subsets of possible cuts.
    # All actual cuts, all R, all Z. Tests the proposed weaker local condition.
    counts=Counter()
    for fam in range(1,256):
        cuts={k for k in masks(3) if fam&(1<<k)}
        for j in cuts:
            for r in masks(3):
                wrong=[k^j for k in cuts if (k^j)&r]
                good=empirical(cuts,j,lambda k:k&r)
                assert (good&subs[r]==contains[r]&subs[r])==all(
                    any(w&r==x for w in wrong) for x in bits(r))
                for z in masks(3):
                    # With empty P each critical point x can only be covered by x.
                    exact=good&subs[z]==contains[r]&subs[z]
                    local=all(any(not w&(z&~x) for w in wrong) for x in bits(r))
                    assert exact==local
                    counts['checks']+=1
                    counts['exact']+=int(exact)
                    if fam!=255 and exact and r and r&z==r:counts['H2_relaxed_exact_R_subset_Z']+=1
    return counts

def witnesses():
    # Four independent external actions constrained only by the two chains.
    # D is a completed attempt at a fixed order, separate from any append.
    # These are logical names, not replay-invariant physical addresses.
    def run(t):
        gov=cons=0
        saldo=40
        spent=False
        log=[]
        for e in t:
            if e in "GH":
                assert "GH"[gov]==e
                gov+=1
            elif e in "AB":
                assert "AB"[cons]==e
                cons+=1
            else:
                assert e=="D"
                fixed_ok=not spent and saldo>=30
                f=fixed_ok and (gov==0 or (gov==1 and 30<=50 and cons==1))
                basis=(gov,cons if gov==1 else -1)
                if not f:continue
                saldo-=30
                spent=True
            log.append(e)
        assert (f,basis)==policy(sum(1<<'GHAB'.index(e) for e in t[:t.index('D')]))
        assert ('D' in log)==f and (saldo==10)==f
        return f,basis
    rows={t:run(t) for _,_,t in permdata() if t.index('G')<t.index('H') and t.index('A')<t.index('B')}
    assert len(rows)==30
    assert rows['ADGHB'][0]==rows['AGDHB'][0] and rows['ADGHB'][1]!=rows['AGDHB'][1]
    assert rows['GADHB'][0] and not rows['GABDH'][0]
    p={t for t in rows if t.index('D')<t.index('H')}
    a={t for t in p if rows[t][0]}
    def rel(fam):
        return sorted(x+y for x,y in it.permutations('GHABD',2)
                      if all(t.index(x)<t.index(y) for t in fam))
    assert rel(a)==rel(p)==['AB','DH','GH']
    def opt(fam):
        def agrees(t,s):
            return all((t.index(e)<t.index("D"))==(e in "GA") for e in s)
        for n in range(5):
            opts=[''.join(s) for s in it.combinations("ABGH",n) if all(
                not agrees(t,s) or rows[t][1]==rows["GADHB"][1] for t in fam)]
            if opts:return opts
    assert opt(p)==["ABG"] and opt(a)==["G"]
    return dict(orders=len(rows),outcomes=rows,ordered=len(p),accepted=len(a),
                shared_order=rel(a),all_min=opt(p),filtered_min=opt(a))

def local_all():
    # All posets on three events plus D, all nonempty families of possible cuts.
    counts=Counter()
    nodes='ABCD'
    idx={e:1<<i for i,e in enumerate('ABC')}
    orders={''.join(t):set(it.combinations(t,2)) for t in it.permutations(nodes)}
    for choices in it.product((0,1,2),repeat=6):
        p={(x,y) if d==1 else (y,x) for (x,y),d in zip(it.combinations(nodes,2),choices) if d}
        if any((x,b) not in p for x,y in p for a,b in p if y==a):continue
        counts['posets']+=1
        up={b:sum(v for y,v in idx.items() if x==y or (x,y) in p) for x,b in idx.items()}
        down={b:sum(v for y,v in idx.items() if x==y or (y,x) in p) for x,b in idx.items()}
        ll=sum(v for x,v in idx.items() if (x,'D') in p)
        uu=sum(v for x,v in idx.items() if ('D',x) in p)
        group=sorted({sum(idx[x] for x in t[:t.index('D')]) for t,q in orders.items() if p<=q})
        for fam in range(1,1<<len(group)):
            cuts={k for i,k in enumerate(group) if fam&(1<<i)}
            counts['families']+=1
            for j in cuts:
                for r in masks(3):
                    wrong=[k^j for k in cuts if (k^j)&r]
                    good=empirical(cuts,j,lambda k:k&r)
                    left,right=r&j&~ll,r&~j&~uu
                    cc=[up[x]&j for x in bits(left) if up[x]&left==x]
                    cc+=[down[x]&~j for x in bits(right) if down[x]&right==x]
                    cover=ALL
                    for q in cc:cover &=touch[q]
                    for z in masks(3):
                        exact=(good&subs[z])==(cover&subs[z])
                        local=all(any(not w&(z&~q) for w in wrong) for q in cc)
                        assert exact==local
                        counts['checks']+=1
                        counts['exact']+=int(exact)
    assert counts['posets']==219
    return counts

def accepted_check():
    # Independent reference on all 475 successful cases.
    # Compare the full tables of sufficient subsets on the admitted and
    # ordered domains. No boundary or witness formula is used in this step.
    data=list(permdata())
    res={}
    for p in posets():
        if not p&2 or not p&(1<<13):continue
        ok=[(pp,j) for pp,j,_ in data if p&~pp==0 and policy(j)[0]]
        if not ok:continue
        facts=ok[0][0]
        for pp,j in ok:facts &= pp
        fam={j for _,j in ok}
        def key(b):return policy(b)[1]
        def order(b):
            return tuple(sorted("GHABD"[x]+"GHABD"[y] for x in range(5) for y in range(5) if b&(1<<(5*x+y))))
        for j in fam:
            name=''.join(sorted('GHAB'[x] for x in range(4) if j&(1<<x)))
            answer=empirical(fam,j,key)
            vals={}
            for lab,graph in [('given',p),('common',facts)]:
                full=[v for pp,v,_ in data if not graph&~pp]
                rule=empirical(set(full),j,key)
                vals[lab]=(len(full)==len(ok),answer==rule,cost(answer),cost(rule))
            res[(order(p),name)]=(order(facts),vals)
    assert len(res)==475
    return res

def temporal_check():
    # Independent case enumeration for the expiration rule in the paper.
    sample=[(t,x,j) for _,j,x in permdata() if j==5 and x.index('G')<x.index('H')
            and x.index('A')<x.index('B') for t in [98,99,100,101,102,103]]
    assert len(sample)==24
    groups={'98':{98,99},'100':{100,101},'102':{102,103}}
    def decision(t):return int(t in (98,99,100))
    obs={k:sorted({decision(t) for t,_,_ in sample if t in pair}) for k,pair in groups.items()}
    unclear=0
    for t,x,j in sample:
        group=next(v for v in groups.values() if t in v)
        for s in masks(4):
            same={decision(t2) for t2,_,j2 in sample if t2 in group and not ((j2^j)&s)}
            unclear+=int(len(same)>1)
            assert (len(same)>1)==(100 in group)
    assert unclear==128
    return dict(pairs=obs,worlds=len(sample),underdetermined=unclear,comparisons=len(sample)*16)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Please run without -O')
    results,index=analyze()
    results['markers']=markers()
    results['local']=local_test()
    results['filtered']=local_all()
    results['witness']=witnesses()
    tmp=accepted_check()
    results['time']=temporal_check()
    for name in ("given","common"):
        c=Counter()
        for _,od in tmp.values():
            complete,exact,real,cover=od[name]
            c['cases']+=1
            c['complete']+=int(complete)
            c['exact']+=int(exact)
            c['equal_price_only']+=int(not exact and real==cover)
            c['over']+=int(real<cover)
        results[name]=c
    if len(sys.argv)>1:
        src=json.loads(Path(sys.argv[1]).read_bytes())
        ref={(tuple(sorted(o['order'])),j['cut']):(j['outcome'],j['admission_size'],j['best_size'],
             j['known_acceptance_size'],j['direct'],set(j['optimal'])) for o in src['cases'] for j in o['cuts']}
        assert index==ref
        assert {j['cut']:(j['direct'],sorted(j['optimal'])) for j in src['markers']['cuts']}==results['markers']['result']
        compare={}
        for r in src['admission_families']:
            k=(tuple(src["cases"][r["number"]-1]['order']),r["cut"])
            compare[k]=(tuple(r['common_order']),{a:tuple(r[a][s] for s in ('H2','exact','true_min','covered_min')) for a in ('given','common')})
        assert tmp==compare
        assert all(results[key]==src['summary']['witness_checks'][key] for key in ('common','given'))
        assert results['time']['pairs']==src['summary']['time']['layers']['pairs']
        assert results['time']['comparisons']==src['summary']['time']['comparisons']
        print('Matched the payment, accepted-family, marker and temporal cases.',file=sys.stderr)
    print(json.dumps(results,indent=2,sort_keys=True))
