"""Finite checks for Theorem 7D, using only the Python standard library.
A lower event is represented by its set of upper witnesses. A clause is a
pair of sets of required upper and lower events. At the full cut, each lower
position can be confirmed by its own sign or via an upper witness.
"""
from itertools import combinations
from functools import lru_cache
from collections import Counter

def powerset(seq):
    for size in range(len(seq)+1):
        yield from combinations(seq,size)

def min_covers(rows):
    @lru_cache(None)
    def rec(rest):
        if not rest:
            return [frozenset()]
        best=10**6
        sols=set()
        for sign in min(rest,key=len):
            left=tuple(r for r in rest if sign not in r)
            for sub in rec(left):
                t=sub | {sign}
                if len(t)<best:
                    best=len(t)
                    sols=set()
                if len(t)==best:
                    sols.add(t)
        return sols
    out=rec(tuple(rows))
    rec.cache_clear()
    return out

def check(X,Y,edges,alternatives,expected):
    # Y are the maximal required events, X are auxiliary.
    assert not X & Y and all(e&Y and e|X|Y==X|Y for e in edges)
    assert all(any(y not in top for top,low in alternatives) for y in Y)
    # Thus the audit cost is |Y| and each y can be omitted under Q (d=|Y|).
    result=set()
    for top,low in alternatives:
        assert top<=Y
        needs=[frozenset([v]) for v in sorted(top)]
        needs.extend(frozenset(edges[i] | {-i-1}) for i in sorted(low))
        covers=min_covers(needs)
        assert {len(s) for s in covers}=={len(Y)}
        result.update(covers)
    profile=Counter(len(s-Y) for s in result)
    assert profile==expected, (expected,profile)
    return len(X)+len(Y)+len(edges)

def pairs(path):
    return [{i,j} for i,j in zip(path,path[1:])]

def ring(u):
    return pairs([*range(2*u),0])

def alt(X,Y,edges,walk):
    # Demand exactly the required events entailed by the chosen side.
    top=Y-set(walk)
    selected=(set(walk)&X) | top
    return top,{i for i,e in enumerate(edges) if e&selected}

def four(u,j,k):
    X=set(range(1,2*u,2))
    Y=set(range(0,2*u,2))
    if j+k==u:
        case='two cycles'
        edges=ring(j)+pairs([*range(2*j,2*u),2*j])
        paths=[]
    elif j+k<=u+1:
        case='one extra position'
        edges=ring(u)+[{0,2*j-1,2*u-2*k+1}]
        paths=[list(range(2*j)),[0]+list(range(2*u-1,2*u-2*k,-1))]
    else:
        case='three paths'
        lengths=[2*(j+k-u)-1,2*(u-k)+1,2*(u-j)+1]
        pool=iter(range(2,2*u))
        a,b,c=[[1]+[next(pool) for i in range(l-1)]+[0] for l in lengths]
        edges=pairs(a)+pairs(b)+pairs(c)
        paths=[a+b,a+c]
    alts=[(set(),set(range(len(edges))))]+[alt(X,Y,edges,t) for t in paths]
    n=check(X,Y,edges,alts,{0:1,j:1,k:1,u:1})
    assert n==4*u+(j+k!=u)
    return case

def detours(u,mids,idle):
    X=set(range(0,2*u,2))
    Y=set(range(1,2*u,2))
    edges=ring(u)
    det=set()
    walks=[]
    index={}
    for j in mids:
        h=min(j,u+2-j)
        a=2*(h-1)
        if h not in index:
            v=2*u+len(index)
            index[h]=v
            Y.add(v)
            det.add(v)
            edges.extend([{v,0},{v,a}])
        walk=([*range(a+1)] if h==j else [*range(a,2*u),0])+[index[h]]
        assert len(walk)==2*j
        walks.append(walk)
    alts=[(det,set(range(2*u)))]+[alt(X,Y,edges,t) for t in walks]
    # Add isolated triples required through both of their lower events.
    for i in range(idle):
        v=2*u+len(det)+i
        Y.add(v)
        for top,low in alts:
            low.update([len(edges),len(edges)+1])
        edges.extend([{v},{v}])
    n=check(X,Y,edges,alts,{j:1 for j in [0,*mids,u]})
    assert n==3*len(Y)+u
    return len(det)

def chord8():
    X=set(range(1,16,2))
    Y=set(range(0,16,2))
    edges=ring(8)+[{0,5},{0,7}]
    cycles={2:[0,5,6,7],3:list(range(6)),4:list(range(8)),5:[0,*range(7,16)],6:[0,*range(5,16)]}
    for j,t in cycles.items():
        assert len(t)==2*j and all(e in edges for e in pairs(t+[t[0]]))
    for selected in powerset(range(2,7)):
        clauses=[(set(),set(range(18)))]+[alt(X,Y,edges,cycles[j]) for j in selected]
        assert check(X,Y,edges,clauses,{j:1 for j in (0,*selected,8)})==34

def log_checks():
    for u in range(4,4097):
        t=(u-1).bit_length()
        for s,kind in ((max(2,(t+1)//2),1),(t,2)):
            v=u-s
            parts=[]
            while v:
                parts.append((v+1)//2)
                v//=2
            assert len(parts)<=t
            assert sum(2*x+kind for x in parts)<=2*u
            values=1
            for x in parts:
                values |= values<<x
            assert values==(1<<(u-s+1))-1
            assert len(parts)+s-2<=([0,3*t//2,2*t-2][kind])

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    log_checks()
    print('PASS 7D(b,d) arithmetic, including all subset sums and arc budgets, 4 <= U <= 4096')
    chord8()
    print('PASS 7D(a) 32 sets at U=8, including five messages for I on 34 events')
    seen=Counter(four(u,j,k) for u in range(5,11) for j,k in combinations(range(2,u-1),2))
    print('PASS 7D(c)',sum(seen.values()),'cases at U <= 10',dict(seen))
    n=0
    for u in range(2,10):
        for mids in powerset(range(2,u-1)):
            for idle in (0,1):
                detours(u,mids,idle)
                n+=1
    print('PASS 7D(d)',n,'paired-detour tests at U <= 9, with and without one idle triple')
