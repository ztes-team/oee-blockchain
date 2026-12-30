"""From cut semantics, test the comparison reduction and the marked-feature map."""
import itertools as it,json,collections
if not __debug__:raise SystemExit('Enable assertions.')
def profiles(n,cuts,strict=False):
    # Bits of an integer index the legal cuts. All data are required.
    V=(1<<n)-1
    assert V in cuts
    same=[1<<len(cuts)]*(V+1)
    same[0]=(1<<len(cuts))-1
    pos=[sum(1<<i for i,h in enumerate(cuts) if (h>>j)&1) for j in range(n)]
    for s in range(1,V+1):
        low=s&-s
        same[s]=same[s^low]&pos[low.bit_length()-1]
    exact=1<<cuts.index(V)
    audit=[s for s in range(V+1) if same[s]==exact]
    price=[min(t.bit_count() for t in audit if not s&~t) for s in range(V+1)]
    b=min(price)
    if strict:assert set(audit)=={V,V^(1<<(n-3))}
    ordered=sorted(range(V+1),key=int.bit_count)
    def calc(Q):
        assert exact&Q
        neg=same[0]^Q
        a=next(s.bit_count() for s in ordered if not (same[s]&neg))
        G={s for s in ordered if s.bit_count()==a and not (same[s]&neg)}
        E={price[s]-b for s in G}
        d=next(s.bit_count() for s in ordered if same[s]&Q==exact)
        return a,b,d,E,G
    return calc
def functions(n):
    k=1<<n
    return range(1<<(k-1),1<<k)
def cert(F,n):
    return min(s.bit_count() for s in range(1<<n) if
               all(F>>h&1 or s&~h for h in range(1<<n)))
def compare():
    result=collections.Counter()
    for i,j in [(0,0),(1,0),(0,1),(1,1),(1,2),(2,1),(2,2),(3,0),(0,3),(3,1),(1,3),(3,2),(2,3)]:
        n=i+j+3
        x,u,t=[1<<k for k in range(n-3,n)]
        cuts=[h for h in range(1<<n) if not h&u or h&x]
        calc=profiles(n,cuts,True)
        for f,g in it.product(functions(i),functions(j)):
            Q=sum(1<<l for l,h in enumerate(cuts) if
                    (h&x and (f>>(h% (1<<i)))&1) or (h&t and (g>>((h>>i)%(1<<j)))&1))
            a,b,d,E,G=calc(Q)
            c1=cert(f,i);c2=cert(g,j)
            assert a==1+min(c1,c2) and a<b==d==n-1
            assert E==({0,1} if c1<=c2 else {0})
            assert not any(s&u and s&x for s in G)
            assert (2*c1<2*c2+1)==(c1<=c2)
            result['cases']+=1
            result['tie' if c1==c2 else ('left' if c1<c2 else 'right')]+=1
            result['zero_cost_side']+=int(c1*c2==0)
    return dict(result)
def marked(n=4):
    base=list(range(1<<n))
    pre=profiles(n,base)
    counts=collections.Counter()
    F=list(functions(n))
    opt={f:pre(f)[-1] for f in F}
    for x in (1<<i for i in range(n)):
        u=1<<n
        cuts=[h for h in range(2*u) if not h&u or h&x]
        post=profiles(n+1,cuts)
        for f in F:
            old=opt[f]
            truth=sum(1<<i for i,h in enumerate(cuts) if f>>(h%u)&1)
            a,b,d,E,G=post(truth)
            expected=old|{(s^x)|u for s in old if s&x}
            assert G==expected
            relevant=any(s&x for s in old)
            assert b==n and E==({0,1} if relevant else {0})
            counts['cases']+=1
            counts['positive']+=int(relevant)
            counts['negative']+=int(not relevant)
            counts['same_price_many']+=int(len(G)>1 and not relevant)
    return dict(counts)
if __name__=='__main__':
    print(json.dumps(dict(comparison=compare(),lift=marked()),indent=2))
