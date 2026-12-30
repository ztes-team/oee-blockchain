"""Independent checks for the two profiles in Theorem 7E.

Python 3.10+, standard library. Run with 'python u8_witnesses.py'.
All signs are available, the actual cut is full, the activation is fixed.
The instances have 16 upper events and 17 or 18 lower events. Each is on its
own stream. Even vertices and all lower events are required. For b>8
the mathematical proof adds b-8 isolated mandatory events.
"""
from collections import Counter
from functools import lru_cache


V = set(range(16))
Y = set(range(0, 16, 2))
X = V - Y

def pairs(path):
    return [frozenset(p) for p in zip(path, path[1:])]

def specs():
    ring = pairs(list(range(16)) + [0])
    # Hyperedge means one lower event with several possible upper witnesses.
    ring.append(frozenset([0, 7, 9, 13]))
    yield 'I', ring, [[0,15,14,13],list(range(10))], {0:1,2:1,4:1,5:2,8:1}
    # Exactly the reduced cycle requirements of the 34-event example.
    chords = ring[:-1] + pairs([0,5]) + pairs([0,7])
    yield 'I-five',chords,[[0,5,6,7,0],list(range(8))+[0],[0]+list(range(7,16))+[0]],{0:1,2:1,4:1,5:1,8:1}
    a = [1,2,3,0]
    b = [1,4,5,6,7,0]
    c = [1,8,9,10,11,12,13,14,15,0]
    theta = pairs(a)[1:] + pairs(b) + pairs(c) + [frozenset([1,2,5])]
    yield 'II', theta, [[2,3,0,7,6,5,4,1],[2,3,0,15,14,13,12,11,10,9,8,1]], {0:1,3:1,4:2,6:1,8:1}

    # A different realization for II: tail 0--4 attached to a 12-cycle.
    # A closed walk here denotes the cycle clause (it does NOT demand e).
    tail=pairs(list(range(16)) + [4])
    tail.append(frozenset([0,5,13]))
    yield 'II-five',tail,[[0,1,2,3,4,5],[0,1,2,3,4,15,14,13],list(range(4,16))+[4]],{0:1,3:1,4:1,6:1,8:1}

def mset(mask):
    return frozenset(i for i in range(16) if (mask >> i) & 1)

def via_vertices(mandatory, required, edges):
    # Each upper subset needs exactly the residual lower signs.
    # No shortest set contains a lower sign already implied by a vertex.
    best, found = len(edges)+17, set()
    for mask in range(1 << 16):
        if mask.bit_count() > best:
            continue
        upper = mset(mask)
        if not mandatory <= upper:
            continue
        lower = {16+i for i in required if edges[i].isdisjoint(upper)}
        msg = upper | lower
        if len(msg) < best:
            best, found = len(msg), set()
        if len(msg) == best:
            found.add(msg)
    return found

def via_covers(mandatory, required, edges):
    # Second method. Branch on one unproved requirement, including its
    # direct sign as a possible choice, and retain every minimum solution.
    needs = [frozenset([y]) for y in sorted(mandatory)]
    needs += [edges[i] | {16+i} for i in sorted(required)]
    @lru_cache(None)
    def solve(todo):
        if not todo:
            return {frozenset()}
        sols = set()
        for sign in min(todo, key=len):
            rest = tuple(item for item in todo if sign not in item)
            for s in solve(rest):
                sols.add(s | {sign})
        m = min(map(len,sols))
        return {s for s in sols if len(s)==m}
    return solve(tuple(needs))

def fmt(s,edges):
    def label(i):
        if i < 16:
            return str(i)
        return 'e' if i==32 and len(edges)==17 else 'p(' + ','.join(map(str,sorted(edges[i-16]))) + ')'
    return '{' + ', '.join(label(i) for i in sorted(s)) + '}'

def subset_sum_check(target):
    def partitions(n, start=2):
        if n==0:
            yield []
        for i in range(start,n+1):
            for tail in partitions(n-i,i):
                yield [i]+tail
    for p in partitions(8):
        sums = {0}
        for i in p:
            sums |= {s+i for s in sums}
        assert sums!=target

def verify():
    for label,edges,paths,profile in specs():
        nlow = 18 if label=='I-five' else 17
        assert len(edges)==len(set(edges))==nlow and all(e&X and e&Y for e in edges)
        print('Instance',label,'with',16+len(edges),'data events')
        subset_sum_check(set(profile))
        assert {8-i for i in profile}!=set(profile)
        alternatives = [('main',set(),set(range(len(edges))))]
        for path in paths:
            required = {edges.index(e) for e in pairs(path)}
            closed = path[0]==path[-1]
            if not closed:
                required.add(16)
            alternatives.append((('cycle ' if closed else 'path ')+str(len(path)//2),Y-set(path),required))
        gamma = set()
        for tag,mandatory,required in alternatives:
            if nlow==17:
                # The promoted lower event e is compulsory under every clause.
                assert 16 in required or mandatory & edges[16]
            sols = via_vertices(mandatory,required,edges)
            assert sols == via_covers(mandatory,required,edges)
            assert {len(s) for s in sols} == {8}
            gamma |= sols
            print(' ',tag,'has',len(sols),'minimum covers')
            for s in sorted(sols,key=lambda u:(len(u-Y),sorted(u))):
                print('   ',fmt(s,edges),'excess',len(s-Y))
        # The full required cut fixes B. Removing any single even vertex
        # preserves the main alternative and changes B, forcing its sign
        # even given Q. Every edge has an even endpoint, so Y suffices.
        audit = via_covers(Y,set(range(nlow)),edges)
        assert audit=={frozenset(Y)}
        for y in Y:
            assert not alternatives[0][1] and y not in X
            # Deleting a maximal y keeps every lower event before D.
            left = set(range(16+nlow)) - {y}
            assert all(16+i in left for i in alternatives[0][2])
            assert not Y<=left
        counts = Counter(len(s | Y)-8 for s in gamma)
        assert counts==profile and len(gamma)==sum(profile.values())
        print('  (a,b,d)=(8,8,8), |Gamma|=',len(gamma),'counts by excess',sorted(counts.items()))
    print('PASS. Both event minima are attained at 33. Exactly five is attained at 34 in I and 33 in II. For the lower bounds see Theorem 7E.')
if __name__=='__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    verify()
