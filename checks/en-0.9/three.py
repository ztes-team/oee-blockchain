"""Independent verification via minimal sets of omitted events. Python 3.10+."""
from collections import Counter
from functools import lru_cache
import itertools as it, json
if not __debug__: raise SystemExit('Please enable assertions.')
def bits(n):
    while n:
        i=n&-n
        yield i
        n-=i
def antichain(fam):
    ret=[]
    for i in sorted(set(fam),key=lambda k:(k.bit_count(),k)):
        if all(y&i!=y for y in ret): ret.append(i)
    return tuple(ret)

@lru_cache(None)
def solve(edges):
    """All minimum hitting sets, over all events (also all direct lower signs)."""
    if not edges:return (0,)
    cand={i|s for i in bits(edges[0]) for s in solve(tuple(e for e in edges if not e&i))}
    size=min(s.bit_count() for s in cand)
    return tuple(s for s in cand if s.bit_count()==size)

class Case:
    def __init__(self):
        self.up={}
        self.req=0
        self.V=0
        self.alts=[]
    def add(self,required=True,above=0):
        t=self.V+1
        self.V|=t
        if required:self.req|=t
        self.up[t]=t|above
        return t
    def cycles(self,s):
        x=[self.add(False) for i in range(s)]
        y=[self.add() for i in range(s)]
        H=[]
        for i in range(s):
            H+= [ self.add(above=y[i]|x[i]),self.add(above=y[i]|x[(i+1)%s]) ]
        return x,y,H
    def actual(self,extra_check=False):
        assert all(not (c&~self.req) for c in self.alts)
        assert all(not (self.up[y]&~mask) for mask in self.up.values() for y in bits(mask))
        # Each legal omission set is upward closed. Q fails iff each alternative
        # loses at least one bit. Generate all inclusion-minimal bad omissions.
        Qbad=(0,)
        for c in self.alts:
            Qbad=antichain(g|self.up[i] for g in Qbad for i in bits(c))
        Bbad=antichain(self.up[i] for i in bits(self.req))
        Dbad=tuple(h for h in Bbad if any(not h&c for c in self.alts))
        if extra_check:
            # Entire unrelated check from the definitions: visit every legal cut.
            allb=[]; allq=[]; alld=[]
            for omit in range(self.V+1):
                if any(omit&t and k&~omit for t,k in self.up.items() if t!=k): continue
                if omit&self.req:
                    allb.append(omit)
                    if any(not c&omit for c in self.alts):alld.append(omit)
                    else:allq.append(omit)
            assert [antichain(r) for r in [allb,allq,alld]]==[Bbad,Qbad,Dbad]
        gam=solve(Qbad); audits=solve(Bbad); known=solve(Dbad)
        a,b,d=(seq[0].bit_count() for seq in (gam,audits,known))
        hist=Counter()
        for s in gam:
            residual=tuple(e for e in Bbad if not e&s)
            hist[a+solve(residual)[0].bit_count()-b]+=1
        return dict(N=self.V.bit_count(),a=a,b=b,d=d,hist=dict(sorted(hist.items())),
              full_cut_check=extra_check,bad_families=[len(Qbad),len(Bbad),len(Dbad)])
def build(U,j,d,b,raw=False):
    assert b>=d>=U>j>=1
    c=Case()
    I=sum(c.add() for _ in range(b-d))
    if U==2:
        y=[c.add() for _ in range(d)]
        p=[c.add(above=t) for t in y]
        c.alts=[I+p[0]+p[1]+sum(y[2:])]+[I+sum(y)-y[k]+p[k] for k in range(2,d)]
        N=b+d; counts=[1,d,1]; group="interval"
    elif j==U-1:
        x,y,H=c.cycles(j)
        for k in range(j,d):
            t=c.add()
            H.extend([c.add(above=t|(x[0] if k==j else 0)),c.add(above=t)])
        c.alts=[I+sum(H)]
        N=b+2*d+U-1; counts=[1,1,1]; group="tail"
    elif j==1:
        x,y,H=c.cycles(U)
        g=[c.add() for _ in range(d-U)]
        c.alts=[I+sum(H)+sum(g)]
        if g:
            for w in g:
                p=c.add(above=w)
                c.alts.append(I+sum(y)+sum(g)-w+p)
        else:c.alts.append(I+sum(y[1:])+H[0])
        N=b+d+2*U; counts=[1,d-U if g else 2,1]; group="unit"
    elif d==U:
        x,y,H=c.cycles(j)
        xx,yy,HH=c.cycles(U-j)
        bridge=c.add(above=x[0]|yy[0]) if 2*j!=U else 0
        c.alts=[I+sum(H)+sum(HH)+bridge]
        N=b+3*U+int(2*j!=U); counts=[1,2 if 2*j==U else 1,1];group="split"
    else:
        x,y,H=c.cycles(U)
        w=c.add()
        p=c.add(above=w|x[0]); r=c.add(above=w|x[j-1])
        g=I+sum(H)
        for _ in range(d-U-1):
            z=c.add()
            g+=c.add(above=z)+c.add(above=z)
        c.alts=[g+w,g+p+r+sum(y[j-1:])]
        N=b+2*d+U;counts=[1,1,1];group="switch"
    if raw:return c
    data=c.actual(extra_check=N<=16)
    assert data['N']==N and data['a']==data['b']==b and data['d']==d
    assert data['hist']=={0:counts[0],j:counts[1],U:counts[2]},(U,j,d,b,data)
    return dict(U=U,j=j,group=group,**data)
def parity():
    # Counterexample to unrestricted use of a monotone bound. All legal cuts.
    c=Case()
    _,_,H=c.cycles(2)
    _,_,L=c.cycles(2)
    p=c.add(); q=c.add()
    H=sum(H+L)
    Bbad=[];Qbad=[];Dbad=[];cuts=0
    links=[(u,h) for u,h in c.up.items() if u!=h]
    for o in range(c.V+1):
        if any(o&t and k&~o for t,k in links):continue
        cuts+=1
        if o&c.req:
            Bbad.append(o)
            if not o&H and bool(o&p)==bool(o&q):Dbad.append(o)
            else:Qbad.append(o)
    gam,aud,cond=[solve(antichain(seq)) for seq in [Qbad,Bbad,Dbad]]
    a,b,d=[seq[0].bit_count() for seq in [gam,aud,cond]]
    hist=Counter(a+solve(tuple(e for e in antichain(Bbad) if not e&s))[0].bit_count()-b for s in gam)
    assert (a,b,d,dict(hist))==(6,6,5,{0:1,2:2,4:1})
    return dict(a=a,b=b,d=d,hist=dict(sorted(hist.items())),cuts=cuts,N=c.V.bit_count())
if __name__=='__main__':
    rows=[build(U,j,d,b) for U in range(2,10) for j in range(1,U) for d in range(U,U+4) for b in range(d,d+3)]
    print(json.dumps(dict(tested=len(rows),full=sum(r['full_cut_check'] for r in rows),
         groups=dict(Counter(r['group'] for r in rows)),parity=parity(),cases=rows),indent=1))
