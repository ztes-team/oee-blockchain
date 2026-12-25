"""Independent checks of both constructions and of the linear-size variant.
Uses only standard Python. No functions imported from the paper's archive.
All bit masks encode occurrence sets. Y comes first, then X, then W.
"""
import csv, math, sys, argparse, json
import itertools as it
from pathlib import Path
from collections import Counter

def require(q,msg):
    if not q: raise AssertionError(msg)
def low(n):return (1<<n)-1
def subs(x):
    y=x
    while True:
        yield y
        if y==0:return
        y=(y-1)&x
def read(name,base):
    with (base/'skupovi'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return {(int(r['a']),int(r['b']),int(r['d']),r['E']):r for r in csv.DictReader(f)}
def fmt(v):return ' '.join(map(str,v))

def check_answers(G,B,dp,a,b,d,E,T,target):
    require(min(map(int.bit_count,G))==a and set(G)==target,('first',a,b,d,E,G))
    require(B=={T} and T.bit_count()==b and dp==d,('second',B,dp))
    prices=sorted((q|T).bit_count() for q in G)
    require(prices==[b+e for e in E],('prices',prices,E))
    return prices

def original_edges(Y,m,d,E):
    # Enumerate ALL subsets of X+Y. Sort by size, then keep minimal hits.
    members=[Y]+[low(m-j)|(low(j)<<d) for j in E]
    hits=[]
    for r in range(d+m+1):
        for idx in it.combinations(range(d+m),r):
            h=sum(1<<i for i in idx)
            if all(h&v for v in members) and not any(h&k==k for k in hits):
                hits.append(h)
    t=max(E)
    # Alternative count, including m=0. k is 1-based.
    predicted=m-t+sum((m-max([e for e in E if e<k]) if min(E)<k else d)-(m-t)
                       for k in range(1,t+1))
    require(all(x.bit_count()<=2 for x in hits) and len(hits)==predicted and len(hits)<=m*d,'blocker count')
    return hits

def sparse_edges(m,d,E):
    if not m:return []
    x=lambda i:1<<(d+i-1)
    y=lambda i:1<<(i-1)
    v=[x(i)|y(i)for i in range(1,m+1)]
    v += [x(i)|y(i+1)for i in range(1,m)]
    v += [x(i+1)|y(i)for i in range(1,m)if i not in E]
    if 0 not in E:
        require(d>m,'no spare y')
        v.append(x(1)|y(m+1))
    if m not in E:v.append(y(m))
    require(len(v)==3*m-len(E) and all(z&low(d)for z in v),'linear size')
    return v

def full_small(n,W,Y,edges):
    # Independent brute-force verification. Build all ideals and all masks.
    # For each counterexample mark all sign subsets true in that ideal.
    pairs=[(1<<(n+i),h) for i,h in enumerate(edges*2)]
    at=low(n+len(pairs));bottom=at^low(n)
    q_need=W|bottom
    possible=[v for v in range(at+1)if all(v&atom or not v&h for atom,h in pairs)]
    qbad=set();bbad=set();dbad=set()
    for v in possible:
        if v&q_need!=q_need:
            qbad.update(subs(v));bbad.update(subs(v))
        elif v&Y!=Y:
            bbad.update(subs(v));dbad.update(subs(v))
    def best(removed):
        pool=set(range(at+1))-removed
        val=min(map(int.bit_count,pool))
        return val,{s for s in pool if s.bit_count()==val}
    a,g=best(qbad);b,z=best(bbad);d,_=best(dbad)
    mincost={s:min((t|s).bit_count()for t in range(at+1)if t not in bbad) for s in g}
    return (a,b,d,g,z,mincost,len(possible),at+1)

def aux(W,Y,n,edges,copies=2):
    # Partition ALL candidate sign sets by their upper part U.
    # To minimize conditional on U, every lower vertex not forced by U must
    # be bought; no other lower purchase can help. Missing W cannot be repaired.
    # Given Q, every upper projection containing W occurs (take ALL lower vertices).
    table=[];basis=[];given=[]
    for u in range(1<<n):
        if u&W!=W:continue
        missing=sum(1<<(n+i) for i,h in enumerate(edges*copies) if not h&u)
        table.append(u|missing)
        if u&Y==Y:
            basis.append(u|missing)
            given.append(u^W)
    def best(t):
        val=min(map(int.bit_count,t))
        return [v for v in t if v.bit_count()==val]
    G=best(table);B=set(best(basis))
    return G,B,min(map(int.bit_count,given))

def hidden(W,Y,n,target,T):
    # Enumerate all allowed pairs (control side, data cut).
    # Compute costs from all supersets of S by subset DP, excluding G.
    M=1<<n
    bad=[0]*M
    npre=0;nacc=0
    for pre in range(M):
        if not pre&~Y:
            npre+=1;nacc+=1
            if pre:bad[M-1-pre]|=2  # Same Q, different basis
        npre+=1
        if all(pre&u for u in target|{T}):
            nacc+=1
            bad[M-1-pre]|=1  # Different activation
    for k in range(n):
        bit=1<<k
        for s in range(M):
            if not s&bit:bad[s]|=bad[s|bit]
    a=min(s.bit_count()for s in range(M)if not bad[s]&1)
    dd=min(s.bit_count()for s in range(M)if not bad[s]&2)
    K=[n+1 if bad[s] else s.bit_count() for s in range(M)]
    b=min(K)
    B={u for u in range(M)if K[u]==b}
    G=[s for s in range(M)if not bad[s]&1 and s.bit_count()==a]
    for bit in (1<<k for k in range(n)):
        for s in range(M):
            if not s&bit:K[s]=min(K[s],K[s|bit])
    return G,B,dd,npre,nacc,sorted(K[s] for s in G)

def showG(a,b,d,E,Y,n,target,T):
    # Restore the (n+1)st sign. Compute costs via actual counterexamples.
    size=1<<(n+1)
    delta=bytearray(size)
    for pre in range(1<<n):
        if pre and not pre&~Y:delta[pre]=2
        if all(pre&c for c in target|{T}):delta[pre|(1<<n)]=1
    for i in range(n+1):
        u=1<<i
        for j in range(size):
            if j&u:delta[j]|=delta[j^u]
    use=range(size)
    bad=[delta[size-1-j] for j in use]
    ag=min(j.bit_count()for j in use if not bad[j]&1)
    first=[j for j in use if j.bit_count()==ag and not bad[j]&1]
    bb=[j for j in use if not bad[j]]
    bg=min(j.bit_count() for j in bb)
    costs=[min((q|j).bit_count()for j in bb)for q in first]
    result=[ag,bg,min(costs),max(costs)]
    require(result==[int(a>0),min(b,d+1), d if (not a or (b==d and a==1 and 0 in E)) else d+1,d+int(a>0)],result)
    return result

def main(out,base,limit=6):
    files=[read(x,base)for x in ('pomocni','monotono_G')] if base else []
    actual=set(); book=[];small=[];counts=Counter()
    for b in range(limit+1):
        for d in range(b+1):
            for m in range(d+1):
                a=b-d+m
                for member in range(1,2<<(m)):
                    if a==b and not member&1:continue
                    E=[u for u in range(m+1)if member>>u&1]
                    n=b+m;Y=low(d);W=low(n)^low(d+m);T=W|Y
                    target={W|low(m-j)|low(j)<<d for j in E}
                    alt={W|(low(m)^low(j))|low(j)<<d for j in E}
                    key=(a,b,d,fmt(E))
                    H=original_edges(Y,m,d,E)
                    H2=sparse_edges(m,d,E)
                    for tag,edges,fam in [('original',H,target),('linear',H2,alt)]:
                        g,bb,dc=aux(W,Y,n,edges)
                        costs=check_answers(g,bb,dc,a,b,d,E,T,fam)
                        if n+2*len(edges)<=12:
                            aa,bbb,ddd,gg,zz,kk,p,s=full_small(n,W,Y,edges)
                            require((aa,bbb,ddd,gg,zz)==(a,b,d,set(g),bb) and sorted(kk.values())==costs,key)
                            small.append((*key,tag,p,s))
                        counts[tag]+=1
                    g,bb,dc,npre,nacc,kc=hidden(W,Y,n,target,T)
                    require(check_answers(g,bb,dc,a,b,d,E,T,target)==costs==kc,key)
                    visible=showG(a,b,d,E,Y,n,target,T)
                    counts['hidden']+=1
                    counts['cuts']+=npre
                    if b<=5:
                        actual.add(key)
                        for k,f in enumerate(files):
                            row=f[key]
                            require(row['prices']==fmt(costs) and int(row['choices'])==len(g)
                                    and row['r_counts']==fmt(f"{v-a}:1"for v in costs),key)
                            if k:
                                require((int(row['before']),int(row['accepted']))==(npre,nacc),key)
                                require([int(row[h]) for h in ('G_a','G_b','G_K_min','G_K_max')]==visible,key)
                            else:require(int(row['n'])==n+2*len(H),key)
                    book.append((*key,fmt(costs),len(g),len(H),len(H2),n+2*len(H),n+2*len(H2),npre,nacc,*visible))
    for f in files:require(set(f)==actual,'keys')
    require(len(actual)==283,'size')
    # Delete one lower copy in the smallest example and enumerate again.
    G,BB,dd=aux(0,1,2,[1],1)
    require(set(G)=={1,4}and BB=={1}and dd==1,'single copy')
    for name,header,data in [('T7','a b d E prices count blockers sparse_edges n_original n_linear before accepted G_a G_b G_K_min G_K_max',book),('T7_ideals','a b d E version ideals masks',small)]:
        with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f);w.writerow(header.split());w.writerows(data)
    print('T7',dict(counts),'direct subset checks',len(small),'ideals',sum(r[-2]for r in small),'masks',sum(r[-1]for r in small))
    print('T7 direct by construction',Counter(r[4]for r in small),'max n',max(r[8]for r in book),max(r[9]for r in book))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--paper',type=Path)
    ap.add_argument('output',type=Path)
    opt=ap.parse_args()
    opt.output.mkdir(parents=True,exist_ok=False)
    main(opt.output,opt.paper)
