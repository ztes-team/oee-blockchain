"""Check worst-case totals for all ordered pairs of three-input functions true at 111."""
import itertools as it
import json,collections
if not __debug__:raise RuntimeError('Run without -O.')
def certificate(f):
    return min(t.bit_count() for t in range(8) if all(f>>h&1 or t&~h for h in range(8)))
def run():
    # bits 0..2 for F1, 3..5 for F2, x=6, u=7, t=8. Only x < u.
    V=511
    cuts=[h for h in range(512) if not h&128 or h&64]
    assert len(cuts)==384
    # Test B from the definition, including all supersets.
    aud=[s for s in range(512) if all(s&~h or h==V for h in cuts)]
    assert set(aud)=={V^64,V}
    b=min(t.bit_count() for t in aud)
    K=[min(t.bit_count() for t in aud if not s&~t) for s in range(512)]
    # One bit for each ordered pair of truth tables. Each has F(111)=1.
    funcs=list(range(128,256))
    pairs=list(it.product(funcs,repeat=2))
    allpairs=(1<<len(pairs))-1
    e1=[sum(1<<i for i,(f,g) in enumerate(pairs) if f>>h&1) for h in range(8)]
    e2=[sum(1<<i for i,(f,g) in enumerate(pairs) if g>>h&1) for h in range(8)]
    bad=[0]*512
    for h in cuts:
        first=e1[h&7] if h&64 else 0
        second=e2[(h>>3)&7] if h&256 else 0
        bad[h]=allpairs^(first|second)
    for j in range(9):
        for h in range(512):
            if not h&(1<<j):bad[h]|=bad[h|(1<<j)]
    opt={}; remaining=allpairs
    for r in range(10):
        reached=[0,0]
        for h in range(512):
            if h.bit_count()==r:reached[K[h]-b]|=remaining & ~bad[h]
        for j in (0,1):opt[r,j]=reached[j]
        remaining &= ~(reached[0]|reached[1])
    assert remaining==0
    c={f:certificate(f) for f in funcs}
    count=collections.Counter()
    for i,(f,g) in enumerate(pairs):
        found=[(r,j) for (r,j),s in opt.items() if s>>i&1]
        a=1+min(c[f],c[g])
        assert found==([(a,0),(a,1)] if c[f]<=c[g] else [(a,0)])
        count['variable' if len(found)==2 else 'constant']+=1
        count['ties']+=int(c[f]==c[g])
    assert count['ties']==sum(t*t for t in collections.Counter(c.values()).values())
    return dict(pairs=len(pairs),cuts=len(cuts),messages=512,b=b,costs=dict(collections.Counter(c.values())),**count)
if __name__=='__main__':print(json.dumps(run(),indent=2))
