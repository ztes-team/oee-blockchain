"""Admission Semantics 1.25. Finite checks for Theorem 7 and Proposition 9.
Also verifies Theorem 5 up to b=6 and Proposition 8 up to b=8.
Requires the original B.8 tables in nove_provere beside this file.
Python >=3.10, standard library only.
"""
from pathlib import Path
from itertools import product
from math import comb
from collections import Counter
import argparse,csv,math,itertools as it,tempfile,shutil

def check(x,reason):
    if not x: raise ValueError(str(reason))

def save(folder,name,rows):
    with (folder/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def bits(x):
    while x:
        bit=x & -x
        yield bit
        x^=bit
def antichain(masks):
    out=[]
    for x in sorted(set(masks),key=lambda x:(x.bit_count(),x)):
        if not any(y&x==y for y in out): out.append(x)
    return tuple(out)
def trans(edges):
    pool=(0,)
    for edge in antichain(edges):
        new=set()
        for x in pool:
            if x & edge:new.add(x)
            else:new.update(x|y for y in bits(edge))
        pool=antichain(new)
    return pool
def shortest(family):
    return tuple(y for y in family if y.bit_count()==family[0].bit_count())
def values(A,C):
    # A is the family of differences for histories with an incorrect Q.
    # C corresponds to the correct Q but an incorrect B. An empty edge
    # prevents certification. Empty families require zero comparisons.
    A,C=antichain(A),antichain(C)
    check(0 not in A+C,'b infinite')
    sq=shortest(trans(A))
    tb=trans(A+C)
    bq=shortest(tb)
    a,b,d=[x[0].bit_count() for x in [sq,bq,trans(C)]]
    costs=[]
    for s in sq:
        via=min((t&~s).bit_count() for t in tb)
        direct=trans(c for c in C if c&s==0)[0].bit_count()
        check(via==direct and b-a<=via<=d<=b,(A,C,s,via,direct))
        costs.append(via)
    hist=Counter(costs)
    histo=' '.join(f'{i}:{hist[i]}' for i in sorted(hist))
    res=dict(a=a,b=b,d=d,nQ=len(sq),nB=len(bq),K_min=a+min(hist),K_max=a+max(hist),
             r_min=min(hist),r_max=max(hist),histogram=histo)
    return res,sq,bq,tb

def instance(a,b,d,L,U):
    # Build the covering relations of a two-level poset, bottom to top.
    # A missing bottom event forces its successors to be absent.
    labels=[];successors={};bottom=top=required=ordinary=left=right=0
    def event(name,is_top=False,needed=True):
        nonlocal bottom,top,required
        v=1<<len(labels);labels.append(name)
        if is_top: top|=v
        else: bottom|=v;successors[v]=0
        if needed:required|=v
        return v
    for i in range(b-d):ordinary |= event(f'w{i}')
    for i in range(U-L):
        x=event(f'x{i}');ordinary|=x;successors[x]|=event(f'y{i}',True)
    for i in range(a+d-b-U):
        z=event(f'Z{i}',True)
        for side in 'XY':
            t=event(f'{side}{i}');ordinary|=t;successors[t]|=z
    for i in range(b-a-int(L>0)):event(f't{i}')
    if L:
        aux=[event(f'A{i}',True,False) for i in range(L+1)]
        for i,t in enumerate(aux):
            u=event(f'u{i}');right|=u;successors[u]=t
        for i in range(L):
            x,y=event(f'p{i}'),event(f'q{i}')
            left|=x|y
            z=event(f'z{i}',True,False)
            successors[x]=z|aux[i]
            successors[y]=z|aux[i+1]
    # Independently enumerate absent bottom events and all free upper subsets.
    # Differences are projected only after Q and B have been evaluated.
    A=[];C=[];worlds=0
    drop=0
    while True:
        forced=0
        for v in bits(drop):forced|=successors[v]
        allgone=drop|forced
        free=top&~forced
        okQ=not(drop&ordinary) and not((drop&left) and (drop&right))
        extra=0
        while True:
            delta=allgone|extra
            worlds+=1
            if not okQ:
                if not any(k&delta==k for k in A): A.append(delta)
            elif delta&required:
                if not any(k&delta==k for k in C): C.append(delta)
            if extra==free:break
            extra=(extra-free)&free
        if drop==bottom:break
        drop=(drop-bottom)&bottom
    res,ss,tt,allT=values(A,C)
    check((res['a'],res['b'],res['d'],res['K_min'],res['K_max'],len(ss))==(a,b,d,b+L,b+U,1<<(U-L)),res)
    check(res['histogram']==' '.join(f'{b-a+L+i}:{comb(U-L,i)}' for i in range(U-L+1)),res)
    return dict(L=L,U=U,n=len(labels),ideals=worlds,**res)
def gov(n,grant):
    # Direct Cartesian product of prefix lengths 0,1,2 and two activations.
    A=[];C=[];worlds=0;N=2*n
    for p in product(range(3),repeat=n):
        data=sum(((1<<v)-1)<<(2*i) for i,v in enumerate(p))
        for activated in (True,False):
            if not activated and 2 not in p:continue
            worlds+=1
            if not activated:A.append(data|((1<<N) if grant else 0))
            elif data:C.append(data)
    v,S,T,allT=values(A,C)
    check(T==(sum(1<<(2*i) for i in range(n)),),T)
    check(v['b']==v['d']==n and worlds==2*3**n-2**n,v)
    if not grant:
        h=' '.join(f'{i}:{comb(n,i)}' for i in range(n+1))
        check(v['a']==n and len(S)==2**n and v['histogram']==h,v)
    elif n==1:check(v['histogram']=='0:1 1:2' and v['a']==1,v)
    else:check(S==(1<<N,) and v['histogram']==f'{n}:1',v)
    return dict(G_allowed=int(grant),n=N+1,ideals=worlds,**v)
def compare(old,data,keys):
    idx={tuple(str(t[k]) for k in keys):t for t in data}
    check(len(idx)==len(data),keys)
    for r in rows(old):
        key=tuple(r[k] for k in keys)
        w=idx[key]
        for col,item in w.items():
            check(str(item)==r[col],(old.name,key,col,item,r[col]))
    return len(rows(old))
def subsets(n):
    return range(1<<n)
def direct(n):
    # n <= 3: all naturally labelled posets. n = 4: two disjoint
    # two-point chains only, including a complete chain on each side of D.
    two=mixed=0
    # Each concrete poset up to relabelling has a natural labelling.
    # P has no D-relations. Every permitted subfamily with local witnesses
    # and every assignment of agreement with Q is checked, relative to a reference.
    orders=0;refs=0;cnt=0;nontrivial=0;umax=0
    for k in subsets(n*(n-1)//2):
        arrows={e for j,e in enumerate(it.combinations(range(n),2))if k>>j&1}
        if any((x,w) not in arrows for x,y in arrows for z,w in arrows if y==z):continue
        if n==4 and arrows!={(0,1),(2,3)}:continue
        orders+=1
        ideals=[j for j in subsets(n) if all(not (j>>y&1) or j>>x&1 for x,y in arrows)]
        for ref in ideals:
            refs+=1
            diffs=[j^ref for j in ideals if j!=ref]
            boundary=sum(x for x in diffs if x.bit_count()==1)
            check(all(t&boundary for t in diffs),diffs)
            # 0 absent, 1 present with opposite Q, 2 present with same Q
            for labels in it.product(*[(1,2) if x.bit_count()==1 else (0,1,2) for x in diffs]):
                A=[x for x,v in zip(diffs,labels)if v==1]
                C=[x for x,v in zip(diffs,labels)if v==2]
                S=[s for s in subsets(n) if all(s&t for t in A)]
                a=min(s.bit_count()for s in S)
                S=[s for s in S if s.bit_count()==a]
                cnt+=1
                b=boundary.bit_count()
                H=Counter()
                for s in S:
                    best=min((s|t).bit_count() for t in subsets(n) if all((s|t)&u for u in A+C))
                    check(best-b==(s&~boundary).bit_count(),(ref,labels,s))
                    H[best-b]+=1
                U=max(H)
                check(all(H[i]>=math.comb(U,i) for i in range(U+1)),H)
                if U==2:
                    two+=1
                    mixed+=int(n==4 and ref in (3,12))
                umax=max(umax,U);nontrivial+=int(U>0)
    return dict(n=n,orders=orders,references=refs,tests=cnt,U_positive=nontrivial,U_max=umax,U_two=two,mixed_two=mixed)
def gap_example():
    # Four private requirements at the intersections of two rows and two columns.
    # The two row signs are auxiliary. y1,y2 are required.
    cols=[(0,2),(1,3)];rows=[(0,1),(2,3)]
    edges=[(i,4+j) for j,c in enumerate(cols+rows) for i in c]
    cuts=[v for v in subsets(8) if all(not (v>>j&1) or (v>>i&1) for i,j in edges)]
    q=lambda v:v&15==15
    b=lambda v:v&63==63
    masks=[s for s in subsets(8) if all(q(v)for v in cuts if v&s==s)]
    a=min(s.bit_count()for s in masks)
    G=[s for s in masks if s.bit_count()==a]
    B=[s for s in subsets(8) if all(b(v)for v in cuts if v&s==s)]
    T=[s for s in B if s.bit_count()==2]
    check(G==[48,192] and T==[48] and min(s.bit_count()for s in B)==2,(G,T))
    d=min(s.bit_count() for s in subsets(8) if all(b(v)for v in cuts if v&s==s and q(v)))
    K=[min((s|t).bit_count()for t in B) for s in G]
    check(K==[2,4] and d==2,(K,d))
    return [dict(cut=v,mask=v,feasible=int(v in cuts),would_give_Q=int(q(v)) if v in cuts else '',
                 would_give_B=int(b(v)) if v in cuts else '',sign_set_proves_Q=int(v in masks),
                 sign_set_proves_B=int(v in B),shortest_Q=int(v in G)) for v in subsets(8)]
def make(a,b,d,E):
    # Use the auxiliary-source construction of Theorem 7, part (i).
    p=b-d;m=a-p
    cols=(1<<d)-1
    target={j:(1<<(m-j))-1 | (((1<<j)-1)<<d) for j in E}
    blocks={cols,*target.values()}
    # Find all inclusion-minimal hitting sets by a pass over the power set.
    # Working only on X and Y, all W enter Q directly.
    hits=antichain(v for v in range(1<<(m+d)) if all(v&h for h in blocks))
    W=((1<<p)-1)<<(d+m)
    B0=W|cols
    upper=d+m+p
    n=upper
    lower=[]
    for h in hits:
        for copy in range(2):
            lower.append((1<<n,h));n+=1
    # A missing w, or a missing atom and all its successors, are
    # all minimal ways to lose Q. A single missing y loses B while keeping Q.
    bad=list(bits(W))+[atom|succ for atom,succ in lower]
    same=list(bits(cols))
    res,Q,B,T=values(bad,same)
    check((res['a'],res['b'],res['d'])==(a,b,d),res)
    check(T==(B0,) and set(Q)=={W|s for s in target.values()},(res,T,Q))
    check(sorted((s|B0).bit_count()-b for s in Q)==E,(E,Q))
    # For b<=3 perform a second calculation by explicit generation of all
    # potentially shortest sign sets, including the duplicated lower atoms.
    tried=0
    if b<=3:
        observed=[]
        for i in range(a+1):
            for t in it.combinations(range(n),i):
                mask=sum(1<<q for q in t)
                tried+=1
                if mask&W!=W:continue
                if all(mask&(atom|succ) for atom,succ in lower):
                    observed.append(mask)
        check(set(observed)==set(Q),observed)
    return dict(a=a,b=b,d=d,E=' '.join(map(str,E)),atoms=len(lower),n=n,
                prices=' '.join(str((s|B0).bit_count()) for s in sorted(Q,key=lambda s:(s|B0).bit_count())),
                r_counts=res['histogram'],choices=len(Q),K_min=res['K_min'],K_max=res['K_max'],direct_tests=tried)
def chain(u):
    X=[1<<(2*i) for i in range(u)];Y=[2*x for x in X]
    A=[x|y for x,y in zip(X,Y)]
    v,q,b,t=values(A,Y)
    check(v['K_min']==u and v['K_max']==2*u and len(q)==2**u,v)
    check(v['histogram']==' '.join(f'{j}:{math.comb(u,j)}' for j in range(u+1)),v)
    return dict(U=u,**v)
def cuttest(a,b,d,E):
    # Use the conditioned construction of Theorem 7, part (ii).
    p=b-d;m=a-p
    # Data ordered W, Y, X. All X and W have G as predecessor. D unconstrained.
    W=(1<<p)-1;Y=((1<<d)-1)<<p;X=((1<<m)-1)<<b;G=1<<(b+m)
    B0=Y|W
    S={j: W|(((1<<(m-j))-1)<<p)|(((1<<j)-1)<<b) for j in E}
    clauses=set(S.values()) | {B0}
    valid=[];C=[];A=[];before=0
    for cut in range(2*G):
        if not cut&G and cut&(X|W):continue
        before+=1
        # Old activation always admits. New activation uses a positive CNF.
        if cut&G and not all(cut&edge for edge in clauses):continue
        valid.append(cut)
        if cut&G:A.append(cut^G)
        elif cut:C.append(cut)
    # No use of the claimed formula for constructing any proof families.
    v,Q,B,T=values(A,C)
    check((v['a'],v['b'],v['d'])==(a,b,d),v)
    check(set(Q)==set(S.values()) and T==(B0,),(v,S,Q,T))
    check(all(a+(B0&~s).bit_count()==b+j for j,s in S.items()),(v,S))
    check(v['histogram']==' '.join(f'{b-a+j}:1' for j in E),v)
    # Also test the whole sufficient family by enumeration of sign sets
    # on the restricted domain, not only the minima.
    QA=antichain(A);CB=antichain(C)
    for s in range(G):
        good=all(s&wrong for wrong in QA)
        check(good==any(s&target==target for target in clauses),(a,b,d,E,s))
        check((good and all(s&wrong for wrong in CB))==(s&B0==B0),(E,s))
    restored=values([G|u for u in A],C)[0]
    return dict(a=a,b=b,d=d,E=' '.join(map(str,E)),nData=b+m,
                prices=' '.join(map(str,sorted((s|B0).bit_count() for s in Q))),r_counts=v['histogram'],
                before=before,accepted=len(valid),choices=len(Q),K_min=v['K_min'],K_max=v['K_max'],
                G_a=restored['a'],G_b=restored['b'],G_K_min=restored['K_min'],G_K_max=restored['K_max'])

def add_args(cli):
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--compare',type=Path,metavar='DIR',help='Compare every CSV cell with DIR')
    group.add_argument('--write',type=Path,metavar='NEW_DIR',help='Export CSVs to a new folder')

def run(args,fn):
    with tempfile.TemporaryDirectory(prefix='adm125-') as tmp:
        out=Path(tmp)
        fn(out)
        files=sorted(out.glob('*.csv'))
        check(files,'empty result')
        if args.compare:
            def parsed(p):
                with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
            for f in files:
                got=parsed(f)
                expected=parsed(args.compare/f.name)
                check(len(got)==len(expected),(f.name,len(got),len(expected)))
                for i,(a,b) in enumerate(zip(got,expected),1):
                    check(a==b,(f.name,i,a,b))
                print(f.name,len(got)-1,'OK')
        if args.write:
            args.write.mkdir(parents=True,exist_ok=False)
            for f in files:shutil.copyfile(f,args.write/f.name)

def sets(limit):
    for b in range(limit+1):
        for a in range(b+1):
            for d in range(b-a,b+1):
                m=a+d-b
                for mask in range(1, 2<<m):
                    if a==b and not mask&1: continue
                    yield a,b,d,[j for j in range(m+1) if mask>>j&1]

def main(folder):
    # Theorem 5 and Proposition 8. Cross-check the tables in B.8.
    data=[]
    for b in range(7):
        for a in range(b+1):
            for d in range(b-a,b+1):
                for L in range(1 if a==b else 1+a+d-b):
                    for U in range(L,1+a+d-b):
                        data.append(instance(a,b,d,L,U))
    g=[gov(b,t) for b in range(1,9) for t in (False,True)]
    save(folder,'petorke.csv',data)
    save(folder,'jedan_znak.csv',g)
    old=Path(__file__).resolve().parent/'nove_provere'
    check(compare(old/'parovi_granica.csv',data,['a','b','d','L','U'])==182,'original 182')
    check(compare(old/'upravljanje.csv',g,['G_allowed','b'])==12,'original 12')
    check(len(data)==336 and max(t['ideals'] for t in data)==665704,'B.8 extension')
    print('B.8',len(data),len(g),flush=True)
    # Proposition 9. Direct checks, equality cases, and the eight-event counterexample.
    dr=[direct(n) for n in range(5)]
    save(folder,'neposredni.csv',dr)
    save(folder,'lanci.csv',[chain(i) for i in range(9)])
    gap=gap_example()
    save(folder,'praznina.csv',gap)
    check(sum(v['feasible'] for v in gap)==47 and sum(r['tests'] for r in dr[:4])==7413 and dr[4]['tests']==20736 and dr[4]['mixed_two']>0, 'direct/gap')
    # Theorem 7. Realize each set twice. The two routines construct different systems.
    fixed=[]; hidden=[]; summary=[]
    for a,b,d,E in sets(5):
        f=make(a,b,d,E)
        h=cuttest(a,b,d,E)
        check(all(h[k]==f[k] for k in ('a','b','d','E','K_min','K_max','choices','prices','r_counts')), (f,h))
        fixed.append(f); hidden.append(h)
    save(folder,'pomocni.csv',fixed)
    save(folder,'monotono_G.csv',hidden)
    for b in range(6):
        group=[f for f in fixed if f['b']==b]
        uniq=lambda keys:len({tuple(w[k] for k in keys)for w in group})
        summary.append(dict(b=b,triples=uniq(['a','d']),endpoints=uniq(['a','d','K_min','K_max']),
                       sets=len(group),gaps=sum(w['K_max']-w['K_min']+1>w['choices'] for w in group),
                       choices=sum(w['choices'] for w in group)))
    check([sum(t[k] for t in summary) for k in ('triples','endpoints','sets','gaps')]==[56,182,283,101],summary)
    save(folder,'brojevi.csv',summary)
    extra=[cuttest(b-1,b,b,[b-1]) for b in range(2,9)]
    check(all(w['K_min']==w['K_max']==2*w['b']-1 and w['G_a']==1 and
              w['G_b']==w['b'] and w['G_K_min']==w['G_K_max']==w['b']+1 for w in extra),extra)
    save(folder,'monotono_primer.csv',extra)
    print('Prop. 9',sum(v['tests']for v in dr),'Thm. 7',len(fixed), 'direct tests',sum(v['direct_tests'] for v in fixed))
    print('b=4',extra[2])
    print('Counts per b',summary)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    add_args(cli)
    run(cli.parse_args(),main)
