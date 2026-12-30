"""Two-block examples for the three-value corollary. Requires checks.py."""
from checks import Model,Counter,choose
from pathlib import Path
import json
if not __debug__:raise ValueError("Run without -O")
def verify(j,k):
    g=Model()
    H=0;Y=0
    endpoints=[]
    for s in (j,k):
        x=[g.new(req=False) for i in range(s)]
        y=[g.new() for i in range(s)]
        endpoints.append((x[0],y[0]))
        Y+=sum(y)
        for i in range(s):
            H|=g.new(x[i],y[i])|g.new(x[i],y[(i+1)%s])
    if j!=k:
        H|=g.new(endpoints[0][0],endpoints[1][1])
    a,r,tested=g.first(j+k,lambda J:J&H==H,Y,Y)
    assert a==j+k and g.V.bit_count()==4*a+(j!=k)
    assert r==Counter([0,j,j+k]+([j] if j==k else []))
    return {'j':j,'U':j+k,'histogram':dict(sorted(r.items())),'N':g.V.bit_count(),'tested':tested}
def run():
    res=[verify(j,U-j) for U in range(4,7) for j in range(2,U-1)]
    print(res)
    (Path(__file__).resolve().parent/'two_blocks.json').write_text(json.dumps(res,indent=2)+'\n',encoding='utf8')
if __name__=='__main__': run()
