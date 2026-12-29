"""A finite regression check for Theorem 8(d). Python >=3.10; standard library.

Three independent streams have prefix lengths in {0,1,2}. Each sign for an
event is its membership in the prefix. Stream 0 is governance. Every distinct
prefix of that stream identifies a different activation. Streams 1 and 2 are
required under all three activations. The governance contribution is fixed
once the activation is certified. Data contributions need not be monotone.
"""
from collections import Counter
from itertools import product
import json

if not __debug__:
    raise SystemExit("Run with assertions enabled")
INF=10**6
values=range(3)
cuts=list(product(values,repeat=3))
def signs(cut):
    return sum(((1<<length)-1)<<(2*i) for i,length in enumerate(cut))
sign=[signs(c) for c in cuts]
def tables(case):
    # Immutable inputs, no recurrence shared with the exhaustive oracle.
    if case==0:return (0,1,3),((0,0,0),(0,0,0))
    if case==1:return (2,-2,1),((0,2,1),(-1,0,3))
    return (-1,0,2),((2,-2,2),(1,4,-1))

def direct(actual,governance,data,threshold):
    answers=[(g,governance[g]+data[0][x]+data[1][y]>=threshold) for g,x,y in cuts]
    differences={sign[actual]^sign[j] for j,ans in enumerate(answers) if ans!=answers[actual]}
    # A subset is sufficient precisely when it intersects every difference.
    cheapest=[s.bit_count() if all(s&v for v in differences) else INF for s in range(64)]
    for i in range(6):
        for z in range(64):
            if z>>i&1:cheapest[z]=min(cheapest[z],cheapest[z^(1<<i)])
    return cheapest

def local_masks(actual,available):
    # The two nearest available events bracket a contiguous interval.
    before=[t for t in (1,2) if t<=actual and available>>(t-1)&1]
    after=[t for t in (1,2) if t>actual and available>>(t-1)&1]
    lower=[(0,0)]+([(max(before),1)] if before else [])
    upper=[(2,0)]+([(min(after)-1,1)] if after else [])
    return [(i+j,lo,hi) for lo,i in lower for hi,j in upper]
options={(a,z):local_masks(a,z) for a in values for z in range(4)}

def dp(cut,z,governance,data,threshold,adjust=True):
    g,x,y=cut
    fixed=governance[g]
    accept=fixed+data[0][x]+data[1][y]>=threshold
    gc=min((cost for cost,lo,hi in options[g,z&3] if lo==hi==g),default=INF)
    if gc==INF:return INF
    bound=threshold-fixed if adjust else threshold
    choose=max if accept else min
    adversary=min if accept else max
    states={0:0}
    for i,stream in enumerate(data,1):
        nxt={}
        for cost,lo,hi in options[cut[i],(z>>(2*i))&3]:
            value=adversary(stream[lo:hi+1])
            for old,current in states.items():
                new=cost+old
                nxt[new]=choose(nxt.get(new,current+value),current+value)
        states=nxt
    return min((gc+c for c,v in states.items() if (v>=bound)==accept),default=INF)

def main():
    counts=Counter()
    for case in range(3):
        g,data=tables(case)
        for theta in range(-3,7):
            for actual,cut in enumerate(cuts):
                expected=direct(actual,g,data,theta)
                for z in range(64):
                    got=dp(cut,z,g,data,theta)
                    assert got==expected[z],(case,theta,cut,z,got,expected[z])
                    counts['instances']+=1
                    counts['finite' if got<INF else 'infeasible']+=1
                    if got<INF and g[cut[0]]!=0:counts['finite_with_nonzero_governance']+=1
                    if dp(cut,z,g,data,theta,False)!=got:counts['without_adjustment_disagreements']+=1
    g,data=tables(0)
    assert dp((1,0,0),3,g,data,1)==2
    assert dp((1,0,0),3,g,data,1,False)==INF
    assert counts['instances']==3*10*27*64
    assert counts['without_adjustment_disagreements']>0
    print(json.dumps(dict(sorted(counts.items())),indent=2))
if __name__=='__main__':main()
