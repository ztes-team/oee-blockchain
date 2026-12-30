"""Exhaustive incidence test for five messages at N=b+25, d=U=8.
The proof in Theorem 7E justifies reduction to 17 positions.
Run under Python 3.10+ without -O. This file uses only Python integers.
"""
from itertools import combinations
from functools import lru_cache

N = 8
M = (1 << N) - 1
ALL = (1 << (M*M)) - 1
BITS = [1 << i for i in range(N)]

# One bit per ordered pair (A,B) of nonempty subsets of X and Y.
# Bit (a-1)*255 + b-1 corresponds to the two ordinary subset masks a,b.
A_bit, B_bit = {}, {}
for i in BITS:
    rows = sum(1 << ((a-1)*M) for a in range(1,M+1) if i & a)
    cols = sum(1 << (b-1) for b in range(1,M+1) if i & b)
    A_bit[i] = rows * ((1 << M)-1)
    B_bit[i] = cols * sum(1 << (j*M) for j in range(M))

@lru_cache(None)
def hits(subset,side):
    """All assignments whose chosen support on this side meets subset."""
    if not subset:
        return 0
    i = subset & -subset
    return (A_bit if side == 'X' else B_bit)[i] | hits(subset ^ i,side)

def parts(n,m=1):
    if n==0:
        yield ()
    for k in range(m,n+1):
        for tail in parts(n-k,k):
            yield (k,)+tail

def core(r,cycles):
    """r=0: 16 edges. r>0: path X0,Y0,...,X(r-1),Y(r-1), then cycles."""
    edges = [(i,i) for i in range(N)]
    edges += [(i+1,i) for i in range(r-1)]
    u = r
    for size in cycles:
        edges += [(u+(i+1)%size,u+i) for i in range(size)]
        u += size
    assert u==N and len(edges)==16-(r>0)
    return edges

def exceptional(r,I,J):
    """Each exceptional slot is (X-support,Y-support), as bitmaps per vertex.
    An assignment forces the slot when it contains a selected x or retained y.
    Return masks for coverage, for privacy to each x among selected signs,
    and for singleton support on Y with a selected X witness.
    """
    ax = hits(I,'X')
    by = hits(M^J,'Y')
    def Aprivate(x):
        return A_bit[x] & ~hits(I^x,'X')
    def Bsingle(y):
        return B_bit[y] & ~hits(M^y,'Y')
    if not r:
        return ax|by, [(lambda x: Aprivate(x) & ~by,lambda y: Bsingle(y) & ax)]
    # alpha=(A,{Y_end}), beta=({X0},B).
    tail=1 << (r-1)
    left=1
    yy = ALL if J & tail == 0 else 0
    xx = ALL if I & left else 0
    return (ax|yy)&(xx|by), [
        (lambda x: Aprivate(x) & ~yy, lambda y: ax if y==tail else 0),
        (lambda x: xx & ~by if x==left else 0,lambda y: Bsingle(y) & xx)]

def fill(gaps,side,slots):
    if not gaps:
        return ALL
    if len(gaps)>len(slots):
        return 0
    if len(slots)==1:
        return slots[0][side](gaps[0])
    f,g=slots[0][side],slots[1][side]
    if len(gaps)==1:
        return f(gaps[0]) | g(gaps[0])
    u,v=gaps
    return (f(u)&g(v)) | (f(v)&g(u))

def test(r,cycles,target):
    edges=core(r,cycles)
    seen=[0]*9
    possible=[0]*9
    keep=ALL
    for j in range(1,8):
        for iset in combinations(range(8),j):
            I=sum(BITS[i] for i in iset)
            for jset in combinations(range(8),j):
                J=sum(BITS[i] for i in jset)
                dx=[0]*8
                dy=[0]*8
                main=True
                for x,y in edges:
                    if not J & BITS[y]:
                        continue
                    if I & BITS[x]:
                        dx[x]+=1
                        dy[y]+=1
                    else:
                        main=False
                # Only the exceptional slots can supply missing positions.
                if not main and j not in target:
                    continue
                xg=[BITS[i] for i in iset for _ in range(2-dx[i])]
                yg=[BITS[i] for i in jset for _ in range(2-dy[i])]
                if not main and max(len(xg),len(yg)) > 1+(r>0):
                    continue
                cover,slots=exceptional(r,I,J)
                feasible=fill(xg,0,slots) & fill(yg,1,slots)
                if j in target:
                    possible[j] |= feasible
                if main:
                    # Covering all positions already suffices for Q. A forced
                    # message must be legal, unique at its cost and feasible.
                    keep &= ~cover if j not in target else ~(cover & (seen[j] | ~feasible))
                    seen[j] |= cover
                    if not keep:
                        return 0
        if j in target:
            keep &= possible[j]
            if not keep:
                return 0
    return keep

def run(target,verbose=False):
    total=survive=count=0
    for r in range(9):
        nr=left=0
        for cycles in parts(8-r):
            keep=test(r,cycles,target)
            nr+=1
            left+=keep.bit_count()
            if verbose and keep:
                bit=(keep&-keep).bit_length()-1
                print(' example r,cycles,A,B',r,cycles,bit//M+1,bit%M+1)
        print('r =',r,'cores',nr,'survivors',left)
        total+=nr*M*M
        count+=nr
        survive+=left
    print('cores',count,'labeled support pairs including isomorphic copies',total,'survivors',survive)
    return survive

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    print('I  missing excesses outside {0,2,4,5,8}')
    assert run({2,4,5}) == 0
    print('II positive control {0,3,4,6,8}')
    assert run({3,4,6}) > 0
