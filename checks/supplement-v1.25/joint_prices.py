"""Direct finite checks for Theorem 5 and Proposition 8, v1.25. Python 3.10+.
A world is a D-prefix. Bit i of its mask gives the side of event i.
Each observed answer filters the current set of worlds by intersection.
"""
import argparse, csv, itertools as it, json, tempfile
from math import comb
from collections import Counter
from pathlib import Path

def insist(condition, description):
    if not condition:
        raise ValueError(str(description))

def subsets(x):
    x=list(x)
    for k in range(len(x)+1):
        yield from it.combinations(x,k)

def costs(names,worlds,ref,Q,B,visible=None):
    """Find the shortest sets of comparisons by actual filtering of possible worlds."""
    n=len(names)
    W=list(worlds)
    insist(ref in W,'reference missing')
    cols=[bytearray((len(W)+7)//8) for j in range(n+2)]
    for i,w in enumerate(W):
        mask=1<<(i%8)
        j=i//8
        if Q(w): cols[n][j]|=mask
        if B(w): cols[n+1][j]|=mask
        agree=((1<<n)-1)^(w^ref)
        while agree:
            ix=(agree & -agree).bit_length()-1
            cols[ix][j]|=mask
            agree&=agree-1
    *ok,q,b=[int.from_bytes(v,'little') for v in cols]
    allW=(1<<len(W))-1
    nq=allW^q
    nb=allW^b
    insist(b & nq==0 and Q(ref) and B(ref),'B must refine Q')
    Z=tuple(i for i,k in enumerate(names) if visible is None or k in visible)
    def remain(group,indices):
        for x in indices:
            group &= ok[x]
            if not group: break
        return group
    def minimum(bad,paid=(),one=False):
        z=[x for x in Z if x not in paid]
        bad=remain(bad,paid)
        for k in range(len(z)+1):
            found=[]
            for t in it.combinations(z,k):
                if not remain(bad,t):
                    found.append(t)
                    if one:return k
            if found:return found
        raise ValueError('infinite')
    S=minimum(nq)
    T=minimum(nb)
    d=minimum(q&nb,one=True)
    a=len(S[0]);b=len(T[0])
    R=[minimum(nb,s,True) for s in S]
    for s,r in zip(S,R):
        insist(b-a<=r<=d<=b and (r==b-a)==any(set(s)<=set(t) for t in T),(a,b,d,s,r))
        # Check (7) directly using all candidate B proofs up to size K.
        # Any larger proof has union larger than the candidate optimum.
        if n<=12:
            feasible=[t for t in subsets(Z) if len(t)<=a+r and not remain(nb,t)]
            insist(min(len(t)-b+len(set(s)-set(t)) for t in feasible)==a+r-b,'(7)')
            insist((r==b)==all(len(t)-b>=len(set(s)&set(t)) for t in feasible),'r=b')
    def fmt(L):
        return '*' if len(L)>1 else ('+'.join(names[i] for i in L[0]) or '-')
    hist=Counter(R)
    return dict(n=n,ideals=len(W),a=a,b=b,d=d,delta=b-a,nQ=len(S),nB=len(T),S=fmt(S),T=fmt(T),
        r_min=min(R),r_max=max(R),K_min=a+min(R),K_max=a+max(R),
        histogram=' '.join(f'{r}:{hist[r]}' for r in sorted(hist)))

def cuts(pred,i=0,selected=0):
    if i==len(pred):
        yield selected
    else:
        yield from cuts(pred,i+1,selected)
        if selected & pred[i]==pred[i]:
            yield from cuts(pred,i+1,selected | (1<<i))

def admission(b,allow_g):
    # G is before D, all b chains y_i < x_i are after D. Only G's eligibility varies.
    names=['G']+[f'{c}{i+1}' for i in range(b) for c in 'yx']
    pred=[0]+[j for i in range(b) for j in (0,1<<(2*i+1))]
    active=1
    def F(w):
        return bool(w & 1) or any(w & (1<<(2*i+2)) for i in range(b))
    return costs(names,(w for w in cuts(pred) if F(w)),active,
                 lambda w:bool(w & 1),lambda w:w==active,names if allow_g else names[1:])

def read(file):
    with file.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(file,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def joint(a,b,d,L,U):
    # Disjoint components, one fixed activation.  All events actually precede D.
    pred=[]; names=[]; required=0; positive=0; one=0; other=0
    def new(label,parents=0,needed=True):
        nonlocal required
        e=1<<len(names)
        names.append(label);pred.append(parents)
        if needed:required|=e
        return e
    m=a+d-b
    p=b-d
    for i in range(p): positive|=new(f'w{i+1}')
    for i in range(U-L):
        x=new(f'c{i+1}'); positive|=x;new(f'e{i+1}',x)
    for i in range(m-U):
        x=new(f'h{i+1}'); y=new(f'i{i+1}')
        positive|=x|y;new(f'j{i+1}',x|y)
    for i in range(b-a-int(L>0)):new(f'f{i+1}')
    if L:
        X=[new(f'x{i+1}') for i in range(L)]
        Y=[new(f'y{i+1}') for i in range(L)]
        V=[new(f'u{i+1}') for i in range(L+1)]
        one=sum(X)+sum(Y); other=sum(V)
        for i in range(L):new(f'z{i+1}',X[i]|Y[i],False)
        for i in range(L+1):
            new(f'a{i+1}',V[i]|(X[i] if i<L else 0)|(Y[i-1] if i else 0),False)
    def Q(w):return (w&positive)==positive and (w&one==one or w&other==other)
    return costs(names,cuts(pred),(1<<len(names))-1,Q,lambda w:w&required==required)

def check_joint(out):
    result=[]
    for b in range(6):
        for a in range(b+1):
            for d in range(b-a,b+1):
                for U in range(a+d-b+1):
                    for L in range(U+1 if a<b else 1):
                        row=joint(a,b,d,L,U)
                        insist((row['a'],row['b'],row['d'])==(a,b,d),row)
                        insist((row['K_min'],row['K_max'],row['nQ'])==(b+L,b+U,2**(U-L)),row)
                        expected=' '.join(f'{b-a+L+i}:{comb(U-L,i)}' for i in range(U-L+1))
                        insist(row['histogram']==expected,row)
                        result.append(dict(L=L,U=U,**row))
    write(out/'parovi_granica.csv',result)
    groups=Counter(r['b'] for r in result)
    insist(sum(groups.values())==182,groups)
    insist(len({(r['a'],r['b'],r['d']) for r in result})==56,'triple count')
    return dict(quintuples=len(result),by_b=dict(groups),max_cuts=max(r['ideals'] for r in result))


def process(out):
    result=check_joint(out)
    tests=[]
    for b in range(1,7):
        for grant in (False,True):
            c=admission(b,grant)
            insist(c['b']==c['d']==b and c['nB']==1,c)
            if not grant:
                insist((c['a'],c['K_min'],c['K_max'],c['nQ'])==(b,b,2*b,2**b),c)
            else:
                insist((c['a'],c['K_min'],c['K_max'],c['nQ'])==(1,1 if b==1 else b+1,b+1,3 if b==1 else 1),c)
            tests.append(dict(G_allowed=int(grant),**c))
    write(out/'upravljanje.csv',tests)
    return dict(**result,governance_tests=len(tests))

def confirm(out,folder):
    for p in sorted(out.iterdir()):
        target=folder/p.name
        if p.suffix=='.csv':
            insist(read(p)==read(target),p.name)
        else:
            insist(json.loads(p.read_bytes())==json.loads(target.read_bytes()),p.name)
    print('All generated files agree with',folder)

def run(f,exp,comparison):
    if exp is not None:
        exp.mkdir(parents=True,exist_ok=True)
        if comparison and exp.resolve()==comparison.resolve():
            raise ValueError('Use a distinct directory for --export')
    with tempfile.TemporaryDirectory() as scratch:
        out=Path(scratch)
        print(json.dumps(f(out),ensure_ascii=True))
        if comparison:confirm(out,comparison)
        if exp:
            for p in out.iterdir():(exp/p.name).write_bytes(p.read_bytes())

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--compare',type=Path)
    cli.add_argument('--export',type=Path)
    arg=cli.parse_args()
    run(process,arg.export,arg.compare)
