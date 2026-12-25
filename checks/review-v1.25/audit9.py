"""Review of Proposition 9. All naturally labelled posets up to four points.
The free distinguished decision is excluded from n.  No paper code imported.
"""
from pathlib import Path
import csv,itertools as it,math,collections,argparse

def require(v,reason):
    if not v:raise AssertionError(reason)
def positions(n):return range(1<<n)
def bits(t):
    while t:
        low=t&-t
        yield low
        t-=low
def direct(n,graph):
    cuts=[v for v in positions(n) if all((v>>j&1)<= (v>>i&1) for i,j in graph)]
    hit=[sum(1<<v for v in positions(n) if v&e) for e in positions(n)]
    grades=[sum(1<<v for v in positions(n) if v.bit_count()==j) for j in range(n+1)]
    c=collections.Counter()
    for ref in cuts:
        diffs=[v^ref for v in cuts if v!=ref]
        boundary=sum(e for e in diffs if e.bit_count()==1)
        b=boundary.bit_count()
        S_B=[v for v in positions(n)if all(v&e for e in diffs)]
        require(set(S_B)=={v for v in positions(n)if v&boundary==boundary},'basis')
        # Every non-boundary sign is implied by a sign of the same side.
        phi={}
        for i in bits(((1<<n)-1)^boundary):
            phi[i]=next(z for z in bits(boundary) if bool(z&ref)==bool(i&ref)
                          and all(not (i&e) or z&e for e in diffs))
        charge={v:min((v|w).bit_count() for w in S_B)-b for v in positions(n)}
        cache={}
        def visit(z,masks,factor):
            # Each difference changing Q cuts down masks. A same-Q difference
            # may be present or absent unless it is a mandatory local witness.
            if z==len(diffs):
                grade=next(g for g in grades if g&masks)
                sig=masks&grade
                if sig not in cache:
                    first={t.bit_length()-1 for t in bits(sig)}
                    H=collections.Counter(charge[v]for v in first);U=max(H)
                    for v in first:
                        for bit in bits(v&~boundary):
                            alt=(v^bit)|phi[bit]
                            require(alt in first and charge[alt]==charge[v]-1,'edge')
                    require(all(H[i]>=math.comb(U,i) for i in range(U+1)),H)
                    if H[U]>=2 and U>0:
                        require(all(H[i]>=2*math.comb(U,i)-math.comb(U-1,i)for i in range(U+1)),H)
                    cache[sig]=U
                u=cache[sig]
                c['groups']+=1
                c['tests']+=factor
                if u:c['positive']+=factor
                if u==2:c['two']+=factor
                if u==2 and ref in (3,12):c['mixed']+=factor
                c['max']=max(u,c['max'])
                return
            e=diffs[z]
            visit(z+1,masks&hit[e],factor)
            visit(z+1,masks,factor*(1 if e.bit_count()==1 else 2))
        visit(0,(1<<(1<<n))-1,1)
    c.update(orders=1,refs=len(cuts))
    return c

def main(out,base):
    data=[];selected=[]
    target={(0,1),(2,3)}
    for n in range(5):
        edges=list(it.combinations(range(n),2))
        subtotal=collections.Counter()
        for mask in positions(len(edges)):
            graph={e for i,e in enumerate(edges) if mask>>i&1}
            if any((u,z)not in graph for u,v in graph for w,z in graph if w==v):continue
            c=direct(n,graph)
            m0=max(subtotal['max'],c['max'])
            subtotal.update(c);subtotal['max']=m0
            if n==4 and graph==target:partial=c
        selected.append(subtotal if n<4 else partial)
        data.append([n]+[subtotal[x]for x in ('orders','refs','groups','tests','positive','two','max')])
    require(sum(x['tests']for x in selected)==28149,'paper totals')
    if base:
        with (base/'skupovi'/'neposredni.csv').open(encoding='utf8')as f:
            rows=list(csv.DictReader(f))
        require(len(rows)==5,'row count')
        for n,(c,r) in enumerate(zip(selected,rows)):
            require(all(c[x]==int(r[y]) for x,y in [('refs','references'),('orders','orders'),
                    ('positive','U_positive'),('two','U_two'),('max','U_max'),('tests','tests'),('mixed','mixed_two')]),(n,r,c))
    with (out/'T9.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow('n posets roots groups labelled positive two highest'.split());w.writerows(data)
    print('T9',data, 'groups',sum(x[3]for x in data),'labelled',sum(x[4]for x in data))
    # Independent products of chains. Only the earliest sign is needed by Q.
    # B requires all prefixes, so the last sign in each chain is indispensable.
    tall=[]
    for u in range(1,10):
        sizes=[3]+[2]*(u-1)
        h=collections.Counter(sum(pos!=length-1 for pos,length in zip(choice,sizes))
            for choice in it.product(*(range(k)for k in sizes)))
        require(all(h[j]==2*math.comb(u,j)-math.comb(u-1,j) for j in range(u+1)),h)
        tall.append((u,sum(h.values()),' '.join(str(h[i])for i in range(u+1))))
    with (out/'T9_two_max.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow(['U','first','levels']);w.writerows(tall)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--paper',type=Path)
    ap.add_argument('output',type=Path)
    opt=ap.parse_args()
    opt.output.mkdir(parents=True,exist_ok=False)
    main(opt.output,opt.paper)
