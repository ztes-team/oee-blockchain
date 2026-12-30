"""Independent checks for full intervals and a single order relation.
Python 3.10+, standard library. Run without -O. Each event is required.
A bit is one when its event precedes D. The actual cut is the full set.
For each sign set S, bit flags record the existence of counterexamples
extending S. The minimum audit extension is computed over all supersets.
"""
from collections import Counter
from math import comb


def solve(n, legal, accept):
    m = 1 << n
    actual = m - 1
    assert legal(actual) and accept(actual)
    flags = bytearray(m)
    for j in range(actual):
        if legal(j):
            flags[j] = 2 if accept(j) else 1
    for i in range(n):
        p = 1 << i
        for v in range(0, m, 2*p):
            for j in range(v, v+p):
                flags[j] |= flags[j+p]
    a = b = d = n+1
    cost = [n+1]*m
    opt = []
    for j in reversed(range(m)):
        size = j.bit_count()
        if not flags[j]:
            b = min(b, size)
            cost[j] = size
        else:
            r = actual ^ j
            while r:
                l = r & -r
                cost[j] = min(cost[j], cost[j|l])
                r ^= l
        if not flags[j]&2:
            d = min(d, size)
        if not flags[j]&1:
            if size < a:
                a = size
                opt.clear()
            if size == a:
                opt.append(j)
    return a, b, d, set(opt), Counter(cost[j]-b for j in opt)


def intervals():
    rows = Counter()
    for b in range(1, 8):
        for d in range(1, b+1):
            for delta in range(1, d+1):
                for U in range(d-delta+1):
                    n = b+U
                    for model in ['mon', 'any']:
                        # First U bits = lower events x. Next d = y. Remaining b-d mandatory.
                        # For parity, only U+1 y are needed. Remaining bits encode the parity and fixed signs.
                        parity = model == 'any' and delta == 1 and d < b
                        t = U+1 if parity else d
                        low = (1<<U)-1
                        y = ((1<<t)-1)<<U
                        r = d-U if parity else 0
                        even = ((1<<r)-1)<<(U+t)
                        const = ((1<<n)-1) ^ (low|y|even)
                        main = low | sum(1 << (U+i) for i in range(U+1,t-delta+1))
                        head = ((1<<(U+1))-1)<<U
                        def legal(j):
                            return not ((j>>U)&low&~j)
                        def accept(j):
                            if j&const != const or (even & ~j).bit_count()%2:
                                return False
                            return j&main == main or ((y & ~j).bit_count() <= 1 and (delta >= 2 or not head & ~j))
                        aa,bb,dd,_,cnt = solve(n,legal,accept)
                        target = Counter({i:comb(U,i) for i in range(U+1)})
                        if delta == 1 and not parity:
                            target[0] = d-U
                        assert (aa,bb,dd,cnt) == (b-delta,b,d,target), (model,b,d,delta,U,cnt,target)
                        for j in range(U+1):
                            assert cnt[U]*comb(U,j)<=cnt[j]<=comb(U,j)*comb(d-j,delta)
                            if j:assert j*cnt[j]<=(U-j+1)*cnt[j-1]
                        rows[model,delta==1,d==b] += 1
    print('Full intervals, a < b, b <= 7:',sum(rows.values()),'constructions')
    for (model,unit,equal),count in sorted(rows.items()):
        print(' ',model,'delta=1',unit,'d=b',equal,count)


def one_edge():
    # x is bit 0, u is bit 1; x < u rules out x=0,u=1.
    # Allow any verdict, including one that reads u. Test F on every legal cut.
    rows = Counter()
    for n in range(2,5):
        valid = lambda v: v&3 != 2
        cuts = [j for j in range(1<<n) if valid(j)]
        for label in range(1<<(len(cuts)-1)):
            good = {v for i,v in enumerate(cuts[:-1]) if label>>i&1} | {cuts[-1]}
            a,b,d,gamma,cnt = solve(n,valid,good.__contains__)
            normalized = lambda v: not valid(v) or v in good
            a0,_,_,gamma0,_ = solve(n,lambda v:True,normalized)
            marked = sum(bool(s&1) for s in gamma0)
            assert (a,gamma)==(a0,gamma0) and b==n-1
            assert cnt==Counter({0:len(gamma)-marked,1:marked}) and cnt[0]>0
            rows[n,bool(marked)]+=1
    print('All positive actual outputs, one strict relation, n=2..4:',sum(rows.values()))
    for (n,variation),count in sorted(rows.items()):
        print(' ',n,'variable total',variation,count)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions')
    intervals()
    one_edge()
    print('All checks passed.')
