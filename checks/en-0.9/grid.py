"""Independent verifier. Enumerate all ideals, then build all inclusion-minimal
certificates by incremental transversal generation. No lower bounds as input.
Keys for each test specify U, j, d-U, b-d. Only expected() uses the formulas."""
import json
from collections import Counter
if not __debug__:raise SystemExit('Assertions must be enabled')
def bits(mask):
    while mask:
        t=mask&-mask
        yield t
        mask^=t
def reduce_sets(masks):
    out=[]
    for x in sorted(set(masks),key=lambda x:(x.bit_count(),x)):
        if not any((f&x)==f for f in out):out.append(x)
    return out
def transversals(edges):
    sol=[0]
    for bad in edges:
        sol=reduce_sets(y for x in sol for y in ([x] if x&bad else (x|i for i in bits(bad))))
    return sol
def simulate(n,dep,R,rule):
    # dep is a list of (lower, upper) single-event masks. Recursively generate all ideals once.
    preds={1<<i:0 for i in range(n)}
    for l,t in dep:preds[t]|=l
    order=[];left=(1<<n)-1
    while left:
        u=next(v for v in bits(left) if not preds[v]&left)
        order.append((u,preds[u]));left^=u
    def walk(i,C):
        if i==n:
            yield C
        else:
            t,g=order[i]
            if g&C==g:yield from walk(i+1,C|t)
            yield from walk(i+1,C)
    V=(1<<n)-1
    assert rule(R)
    # Store only inclusion-minimal disagreements. The truth value is evaluated on R only.
    count=0
    fails=[[],[],[]]
    for C in walk(0,0):
        count+=1
        if C&R==R:continue
        mask=V^C
        for ii in (1,2 if rule(C&R) else 0):
            f=fails[ii]
            if not any((m&mask)==m for m in f):
                f[:]=[m for m in f if (m&mask)!=mask]
                f.append(mask)
    A,B,D=map(transversals,fails)
    a,b,d=[min(map(int.bit_count,s)) for s in (A,B,D)]
    G=[s for s in A if s.bit_count()==a]
    # B includes every inclusion-minimal audit set, including any nonminimum ones.
    hist=Counter(min((g|t).bit_count() for t in B)-b for g in G)
    return dict(N=n,a=a,b=b,d=d,hist=dict(sorted(hist.items())),cuts=count)
class Order:
    def __init__(self):
        self.k=0;self.R=0;self.edges=[]
    def new(self,*above,aux=False):
        v=1<<self.k;self.k+=1
        if not aux:self.R|=v
        self.edges.extend((v,u) for u in above)
        return v
    def cycle(self,n):
        x=[self.new(aux=True) for _ in range(n)]
        y=[self.new() for _ in range(n)]
        L=[self.new(x[i],y[i]) for i in range(n)]
        R=[self.new(x[(i+1)%n],y[i]) for i in range(n)]
        return x,y,L,sum(L+R)
    def test(self,q):return simulate(self.k,self.edges,self.R,q)
def has(c,m):return (c&m)==m
def instance(U,j,r,s,kind,variant=''):
    # Build a Boolean realization, changing the base only for the indicated cases.
    order=Order();new=order.new
    mon=kind=='mon'
    extra=r if mon else int(j==1 and U>=3 and r>0 and not s and variant!='naive')
    blocks=[]
    if U==2:
        Y=[new() for _ in range(U+extra)]
        P=[new(y) for y in Y]
        if variant=='six':
            blocks.append(lambda c:has(c,sum(P)) and bool(c&(Y[0]|Y[1])))
        elif variant=='seven':
            blocks.append(lambda c:has(c,sum(P)) and bool(c&sum(Y)))
        else:
            blocks.append(lambda c:has(c,P[0]+P[1]+sum(Y[2:])) or
                any(has(c,sum(Y)-t+P[i]) for i,t in enumerate(Y) if i>=2))
    elif j==1:
        X,Y,L,H=order.cycle(U)
        if not extra:
            blocks.append(lambda c:has(c,H) or has(c,sum(Y[1:])+L[0]))
        else:
            W=[new() for _ in range(extra)]
            P=[new(w) for w in W]
            blocks.append(lambda c:has(c,H+sum(W)) or
                any(has(c,sum(Y)+sum(W)-t+P[i]) for i,t in enumerate(W)))
    elif j==U-1:
        X,Y,L,H=order.cycle(j)
        w=new();M=H+new(w)+new(w,X[0])
        for _ in range(extra):
            u=new();M+=new(u)+new(u)
        blocks.append(lambda c:has(c,M))
    elif not extra:
        X,Y,L,H=order.cycle(j)
        X2,Y2,L2,H2=order.cycle(U-j)
        M=H+H2+(new(X[0],Y2[0]) if 2*j!=U else 0)
        blocks.append(lambda c:has(c,M))
    else:
        X,Y,L,H=order.cycle(U)
        w=new();p=new(w,X[0]);q=new(w,X[j-1])
        M=H
        for _ in range(extra-1):
            u=new();M+=new(u)+new(u)
        blocks.append(lambda c:has(c,M) and (bool(c&w) or has(c,p+q+sum(Y[j-1:]))))
    if mon or s:
        singles=sum(new() for _ in range(s if mon else s-1))
        blocks.append(lambda c:has(c,singles))
        if not mon:
            parity=sum(new() for _ in range(r+1))
            blocks.append(lambda c:((parity&~c).bit_count()%2)==0)
    else:
        for _ in range(r-extra):
            u=new()
            p=new(u)
            if variant=='link':order.edges.append((p,X[0]))
            blocks.append(lambda c,p=p,u=u:bool(c&p)==bool(c&u))
    return order.test(lambda c:all(f(c) for f in blocks))
def expected(U,j,r,s,kind):
    d=U+r;b=d+s
    if kind=='mon':
        if U==2:N=b+d;m=d
        elif j==1:N=b+d+2*U;m=r or 2
        elif j==U-1:N=b+2*d+U-1;m=1
        elif r:N=b+2*d+U;m=1
        else:N=b+3*U+int(2*j!=U);m=1+int(2*j==U)
    else:
        lam=0 if U==2 else U-1 if j==U-1 else U
        N=b+(r if not s else 0)+(U+2*lam if j==1 else 2*U+lam+int(j<U-1 and 2*j!=U))
        m=1+int(U==2 or (j==1 and (not r or s>0)) or 2*j==U)
    return dict(N=N,a=b,b=b,d=d,hist={0:1,j:m,U:1})
def main():
    rows=[]
    for U in range(2,6):
        for j in range(1,U):
            for r,s in [(0,0),(0,1),(1,0),(1,1),(2,0),(2,1)]:
                for kind in ['mon','bool']:
                    got=instance(U,j,r,s,kind)
                    exp=expected(U,j,r,s,kind)
                    assert all(got[k]==v for k,v in exp.items()),(U,j,r,s,kind,got,exp)
                    rows.append(dict(U=U,j=j,kind=kind,**got))
    test={}
    for U,j,r,s,kind,tag,mul in [(2,1,1,0,'mon','six',(1,3,2)),(2,1,1,0,'mon','seven',(1,3,3)),
                (4,2,1,0,'bool','link',(1,2,1)),(3,1,2,0,'bool','naive',(1,2,1))]:
        got=instance(U,j,r,s,kind,tag)
        exp=expected(U,j,r,s,kind)
        assert all(got[k]==exp[k] for k in ('N','a','b','d'))
        assert got['hist']==dict(zip((0,j,U),mul))
        test[tag]=got
    return dict(count=len(rows),cuts=sum(x['cuts'] for x in rows),controls=test,cases=rows)
if __name__=='__main__':print(json.dumps(main(),indent=1))
