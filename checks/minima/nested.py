"""Verify the nested chains on a fixed order, without enumerating
the comparison sets via the proposed representation. Python >= 3.10.
Each legal assignment is a subset of events present before D.
An integer truth table has bit number s set for assignment s.
"""
from itertools import combinations
from math import comb
from collections import Counter
import csv
if not __debug__:raise SystemExit('Assertions required')

def bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask-=bit

class Audit:
    def __init__(self,n,edges):
        V=(1<<n)-1
        self.V=V
        self.full=1<<V
        self.all=(1<<(V+1))-1
        self.ones=[sum(1<<s for s in range(V+1) if s>>i&1) for i in range(n)]
        self.by_size=[sum(1<<s for s in range(V+1) if s.bit_count()==k) for k in range(n+1)]
        self.cuts=self.all
        for i,j in edges:self.cuts&=~(self.ones[j]&~self.ones[i])
        audits=self.certs(self.cuts^self.full)
        self.b=self.minimum(audits)
        prev=0
        self.extra=[]
        for sz in range(self.b,n+1):
            down=self.down(audits&self.by_size[sz])
            self.extra.append(down&~prev)
            prev|=down
        assert prev==self.all
    def down(self,f):
        for i,mask in enumerate(self.ones):
            f|=(f&mask)>>(1<<i)
        return f
    def certs(self,forbidden):
        return self.all^self.down(forbidden)
    def minimum(self,f):
        return next(i for i,m in enumerate(self.by_size) if f&m)
    def term(self,S):
        v=self.cuts
        for i in bits(S):v&=self.ones[i]
        return v
    def measure(self,Q):
        assert self.full&Q and not Q&~self.cuts
        good=self.certs(self.cuts^Q)
        d=self.minimum(self.certs(Q^self.full))
        a=self.minimum(good)
        G=good&self.by_size[a]
        ns=tuple((m&G).bit_count() for m in self.extra)
        return a,self.b,d,G,ns

def path(A,b,u,a,d,cls,stats,cases):
    delta=b-a
    m=d-delta
    X=A.V^((1<<b)-1)
    active=((1<<u)-1)
    start=u+1 if delta==1 and d<b and cls=='any' else d
    G=0
    low=2**u+(d-u-1 if delta==1 and (cls=='mon' or d==b) else 0)
    upper=tuple(comb(u,j)*comb(d-j,delta) for j in range(u+1))
    next_g=low
    prev_Q=0
    def inspect(Q):
        nonlocal G,next_g,prev_Q
        av,bv,dv,H,prof=A.measure(Q)
        assert (av,bv,dv)==(a,b,d)
        assert prof[u]>=1 and prof[0]>=low-2**u+1
        for j in range(u+1):
            assert prof[u]*comb(u,j)<=prof[j]<=upper[j]
            if j:assert j*prof[j]<=(u-j+1)*prof[j-1]
        # A monotone verdict has no rejecting cut above any accepting cut.
        if cls=='mon':assert not Q&A.down(A.cuts^Q)
        cases.add((a,b,d,u,Q))
        stats['U>=2']+=int(u>=2)
        stats['U>=2 and n_U>1']+=int(u>=2 and prof[u]>1)
        assert H.bit_count()==next_g and not G&~H
        if G:assert (H^G).bit_count()==1
        if cls=='mon':assert not prev_Q&~Q
        if next_g==low:assert prof[0]==low-2**u+1
        G=H
        prev_Q=Q
        next_g+=1
    for r in range(start,d+1):
        Y=(1<<r)-1
        main=X|sum(1<<i for i in range(u+1,r-delta+1))
        Q=A.term(main)
        for i in range(r):
            if delta>=2 or i>u:Q|=A.term(Y^(1<<i))
        if r<d:
            # Coordinates r..d are the parity component.
            odd=0
            for i in range(r,d+1): odd^=A.cuts^A.ones[i]
            Q&=~odd
            Q&=A.term(sum(1<<i for i in range(d+1,b)))
        else:
            mandatory=sum(1<<i for i in range(d,b))
            Q&=A.term(mandatory)
        inspect(Q)
    reps=X|(((1<<d)-1)^active)
    threshold=sum(1<<s for s in bits(A.cuts) if s&mandatory==mandatory and
                  (s&reps).bit_count()>=m)
    maximum=A.measure(threshold)
    assert maximum[:3]==(a,b,d) and maximum[4]==upper and not G&~maximum[3]
    # Identify already certified messages semantically, not by the list of terms.
    missing=maximum[3]&~G
    for j,layer in enumerate(A.extra):
        for s in bits(missing&layer):
            Q|=A.term(s)
            inspect(Q)
    assert prev_Q==threshold and G==maximum[3] and next_g-1==sum(upper)
    return low,next_g-1,d-start

def cautionary():
    # One extra event allows two lower signs to share a boundary witness.
    A=Audit(4,[(0,2),(1,2)])
    data=A.measure(A.ones[0]&A.cuts|A.ones[1]&A.cuts|A.ones[3]&A.cuts)
    assert data[:3]==(1,2,2) and data[4]==(2,2,0)
    # A fixed fork obstructs simultaneous equality. x<y1, x<y2.
    A=Audit(4,[(0,1),(0,2)])
    data=A.measure(A.term(9)|A.term(6))
    assert data[:3]==(2,3,3) and data[4]==(3,1)
    # Improper interpolation on six events. x1,x2,y1,y2,y3,y4
    A=Audit(6,[(0,2),(1,3)])
    Q=A.term(1+2+16)|A.term(4+8+32)
    changes=[]
    for term in [0,4+8+16,1+2+32]:
        data=A.measure(Q if not term else Q|A.term(term))
        assert data[:3]==(3,4,4) and all(data[4])
        changes.append(data[3].bit_count())
    assert changes==[5,5,8]
    print('Off-minimum example, fixed fork and wrong-order examples: PASS')

def main():
    cautionary()
    paths=totals=transitions=parities=0
    stats=Counter()
    cases=set()
    with open("nested_counts.csv","w",newline="",encoding="utf8") as f:
        out=csv.writer(f)
        out.writerow(['a','b','d','U','class','minimum','maximum','unit_steps','parity_steps'])
        for b in range(1,9):
            for u in range(b):
                A=Audit(b+u,[(b+i,i) for i in range(u)])
                for a in range(u,b):
                    for d in range(b-a+u,b+1):
                        for cls in ('mon','any'):
                            lo,hi,k=path(A,b,u,a,d,cls,stats,cases)
                            paths+=1
                            totals+=hi-lo+1
                            transitions+=hi-lo
                            parities+=k
                            out.writerow([a,b,d,u,cls,lo,hi,hi-lo,k])
            print('Through b',b,'paths',paths,'totals',totals,'steps',transitions,
                  'parity steps',parities,flush=True)
    print('Distinct tuples (a,b,d,U,verdict table):',len(cases))
    print('Class-labelled realizations with U>=2:',stats['U>=2'])
    print('Class-labelled realizations with U>=2 and n_U>1:',stats['U>=2 and n_U>1'])
    print('PASS')
if __name__=='__main__':main()
