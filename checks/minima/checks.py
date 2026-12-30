"""Reproducible finite checks. Python 3.10+ standard library. Run without -O."""
import json, itertools, math, sys, csv
from collections import Counter
from pathlib import Path
from functools import reduce
from operator import or_
if not __debug__: raise ValueError("Run without -O")
out=Path(__file__).resolve().parent

def bits(x):
    while x:
        i=x&-x
        yield i
        x-=i

def choose(mask,k):
    for s in itertools.combinations(bits(mask),k):
        yield sum(s)

def support(parts):
    r=Counter({0:1})
    for s in parts:
        r.update({v+s:c for v,c in r.items()})
    return r

def partitions(U,lo=2):
    if not U: yield ()
    for i in range(lo,U+1):
        for p in partitions(U-i,i):
            yield (i,)+p

class Model:
    # Each event is represented by one bit. All events actually precede D.
    # Each added event lies below the listed (already created) maxima.
    def __init__(self):
        self.R=self.V=0
        self.down={}
    def new(self,*tops,req=True):
        x=self.V+1
        self.V|=x
        if req: self.R|=x
        self.down[x]=x
        for y in tops: self.down[y]|=x
        return x
    def closure(self,choice):
        return reduce(or_,(self.down[t] for t in bits(choice)),0)
    def first(self,limit,accept,T,Y):
        # All these tests are for monotone verdicts. The least consistent
        # ideal decides Q. B follows from T and each t is independently necessary.
        assert self.closure(T)&self.R==self.R and Y&T==Y
        for t in bits(T):
            assert self.closure(self.V^t)==self.V^t and self.R&t
            if t&Y: assert accept(self.V^t)
        # W=T-Y must be explicitly required in all clauses. Thus d=|Y|.
        assert all(not accept(self.V^t) for t in bits(T^Y))
        # Because every B message contains T, K(S) = |S union T|.
        count=0
        for k in range(limit+1):
            r=Counter()
            for A in choose(self.V,k):
                count+=1
                if accept(self.closure(A)):
                    r[(A|T).bit_count()-T.bit_count()]+=1
            if r: return k,r,count
        raise ValueError('No certificate found')

def path(a,b,d,E):
    p=b-d
    m=a-p
    U=max(E)
    L=U
    while L-1 in E: L-=1
    exc=b-a==1 and 0 not in E
    cut=m if exc else U
    g=Model()
    W=sum(g.new() for _ in range(p))
    y=[g.new() for _ in range(d)]
    Y=sum(y)
    P=[0]
    for i in range(L):
        x=g.new(req=False)
        P.append(P[-1]|g.new(x,y[i])|g.new(x,y[i+1]))
    chains={i:g.new(y[i]) for i in range(L+1,cut+1)}
    clauses={P[L]|sum(chains[i] for i in range(L+1,U+1))|sum(y[U+1:m+1])}
    clauses.update(P[j]|sum(y[j+1:m+1]) for j in E if j<L)
    if exc:
        clauses.update((Y^y[i])|chains[i] for i in range(U+1,m+1))
    else:
        clauses.update(Y^t for t in y)
    assert all(not c&~g.R for c in clauses)
    def accept(J): return J&W==W and any(J&c==c for c in clauses)
    k,r,n=g.first(a,accept,W|Y,Y)
    assert k==a and set(r)==E and g.V.bit_count()==b+cut+2*L
    pred=Counter({j:(1 if j<L else math.comb(U-L,j-L)) for j in E})
    if b-a==1 and 0 in E: pred[0]=d
    assert pred==r,(a,b,d,E,pred,r)
    return [a,b,d,' '.join(map(str,sorted(E))),U,L,int(exc),g.V.bit_count(),n,sum(r.values())]

def cycles(parts,bridge=False):
    g=Model()
    X=[];Y=[]
    for s in parts:
        X.append([g.new(req=False) for _ in range(s)])
        Y.append([g.new() for _ in range(s)])
    H=0
    for s,x,y in zip(parts,X,Y):
        for i in range(s):
            H|=g.new(x[i],y[i])|g.new(x[i],y[(i+1)%s])
    if bridge:
        assert parts==(2,3)
        H|=g.new(X[0][0],Y[1][0])
    return g,list(map(sum,X)),list(map(sum,Y)),H

def test_cycles(parts):
    # For arbitrary verdicts we use only necessary conditions on the
    # fixed required projection, without presuming all lower events are fixed.
    g,X,Y,H=cycles(parts)
    U=sum(parts)
    T=sum(Y)
    forbidden=[g.closure(A)&g.R for A in choose(g.V,U-1)]
    forbidden.extend(g.closure((T^y)|z)&g.R for y in bits(T) for z in bits(g.V^T))
    # Downward subset transform on required positions (dense indexing).
    rbits=list(bits(g.R))
    def dense(c): return sum(1<<i for i,t in enumerate(rbits) if t&c)
    bad=bytearray(1<<len(rbits))
    for c in forbidden: bad[dense(c)]=1
    for i in range(len(rbits)):
        step=1<<i
        for j in range(0,len(bad),2*step):
            for r in range(j,j+step):
                if bad[r+step]: bad[r]=1
    ok=set()
    for A in choose(g.V,U):
        if not bad[dense(g.closure(A))]: ok.add(A)
    sides={sum(t) for t in itertools.product(*zip(X,Y))}
    assert ok==sides
    cond=lambda J:J&H==H
    k,r,_=g.first(U,cond,T,T)
    assert k==U and r==support(parts)
    return {'parts':parts,'tested':math.comb(4*U,U),'survive':len(ok),'counts':dict(sorted(r.items()))}

def full_check(bridge):
    # Independent audit via explicit enumeration of all cuts, without a
    # monotonicity shortcut. Mark sign sets with some consistent bad cut.
    g,X,Y,H=cycles((2,3),bridge)
    V=g.V
    # bit flags: 1=bad Q, 2=bad B, 4=good Q and bad B
    invalid=bytearray(V+1)
    ideals=accepted=0
    top=sum(X)+sum(Y)
    A=top
    while True:
        forced=g.closure(A)
        opt=H&~forced
        B=opt
        while True:
            J=forced|B
            ideals+=1
            q=J&H==H
            b=J&g.R==g.R
            accepted+=q
            invalid[J]=(0 if q else 1)|(0 if b else (6 if q else 2))
            if B==0: break
            B=(B-1)&opt
        if A==0: break
        A=(A-1)&top
    step=1
    while step<=V:
        for j in range(0,V+1,2*step):
            for r in range(j,j+step): invalid[r]|=invalid[r+step]
        step*=2
    costs=[min(i.bit_count() for i,v in enumerate(invalid) if not v&f) for f in (1,2,4)]
    first=[i for i,v in enumerate(invalid) if i.bit_count()==costs[0] and not v&1]
    def K(S):
        other=V^S
        for k in range(other.bit_count()+1):
            if any(not invalid[S|extra]&2 for extra in choose(other,k)):
                return S.bit_count()+k
        raise AssertionError
    hist=Counter(K(S)-costs[1] for S in first)
    assert costs==[5,5,5] and sorted(hist)==([0,2,5] if bridge else [0,2,3,5])
    return dict(N=V.bit_count(),all_evidence=V+1,ideals=ideals,accepted=accepted,
                abd=costs,histogram=dict(sorted(hist.items())))

def run():
    if not __debug__: raise ValueError('Please run Python without -O')
    rows=[]
    for b in range(1,8):
        for a in range(b):
            for d in range(b-a,b+1):
                m=a+d-b
                for J in range(1,1<<(m+1)):
                    E={j for j in range(m+1) if J>>j&1}
                    rows.append(path(a,b,d,E))
    with (out/'paths.csv').open('w',newline='',encoding='utf8') as fp:
        w=csv.writer(fp)
        w.writerow('a b d E U lambda exception N tested minima'.split())
        w.writerows(rows)
    cs=[test_cycles(parts) for n in range(2,7) for parts in partitions(n)]
    summary={'paths':len(rows),'exceptional':sum(r[6] for r in rows),
             'strict':sum(r[6] and r[0]+r[2]-r[1]>r[4] for r in rows),
             'tested_paths':sum(r[-2] for r in rows),'minima_paths':sum(r[-1] for r in rows),
             'cycle_instances':len(cs),'tested_cycles':sum(r['tested'] for r in cs),
             'survivors':sum(r['survive'] for r in cs),'cycles':cs,
             'base':full_check(False),'bridge':full_check(True)}
    (out/'results.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print({k:v for k,v in summary.items() if k!='cycles'})

if __name__=='__main__': run()
