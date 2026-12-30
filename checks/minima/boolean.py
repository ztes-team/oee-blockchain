"""All ideals of a product, independently of all lower-bound arguments."""
from collections import Counter
import json
from three import build,solve,antichain
if not __debug__: raise SystemExit("Enable assertions.")
def check(U,j,r,s):
    d=U+r;b=d+s
    c=build(U,j,U,U,True)
    pairs=[]
    parity=singles=0
    if s:
        parity=sum(c.add() for i in range(r+1))
        singles=sum(c.add() for i in range(s-1))
    else:
        for i in range(r):
            top=c.add()
            pairs.append(top|c.add(above=top))
    # Parents have lower indices. For each event, omission requires all its parents omitted.
    assert all((up^bit)<bit for bit,up in c.up.items())
    def walk(i,mask):
        if i>c.V:
            yield mask
        else:
            yield from walk(i*2,mask)
            if not (c.up[i]^i)&~mask:yield from walk(i*2,mask|i)
    def retain(fam,O):
        if any(not z&~O for z in fam):return
        fam[:]=[z for z in fam if O&~z]+[O]
    Q=[];B=[];D=[];total=0
    for O in walk(1,0):
        total+=1
        if not O&c.req:continue
        good=(not O&singles and (O&parity).bit_count()%2==0 and all((O&mask) in (0,mask) for mask in pairs) and any(not O&z for z in c.alts))
        retain(B,O)
        retain(D if good else Q,O)
    G,T,M=[solve(antichain(E)) for E in (Q,B,D)]
    assert (b,b,d)==tuple(a[0].bit_count() for a in [G,T,M])
    E={solve(antichain(bad for bad in B if not bad&S))[0].bit_count() for S in G}
    assert E=={0,j,U}
    inc=2 if U==2 else 3*U if j==1 else 3*U-1 if j==U-1 else 3*U+int(2*j!=U)
    assert c.V.bit_count()==b+inc+(0 if s else r),(U,j,b,d,r,s,inc)
    return dict(a=b,b=b,d=d,j=j,U=U,N=c.V.bit_count(),cuts=total,Gamma=len(G))
if __name__=="__main__":
    cases=[check(U,j,r,s) for U in range(2,6) for j in range(1,U)
            for r,s in [(0,0),(1,0),(1,1),(2,0),(2,2)]]
    print(json.dumps(dict(tested=len(cases),cuts=sum(r["cuts"] for r in cases),cases=cases),indent=1))
