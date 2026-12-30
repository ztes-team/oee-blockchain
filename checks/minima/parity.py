"""Small nonmonotone examples using explicit cuts, no monotone shortcut."""
from checks import Model, choose
import json
from pathlib import Path

def evaluate(g,accept):
    ideals=[J for J in range(g.V+1) if g.closure(J)==J]
    badQ=[J for J in ideals if not accept(J)]
    badB=[J for J in ideals if J&g.R!=g.R]
    badD=[J for J in badB if accept(J)]
    def suff(S,fail): return all(S&~J for J in fail)
    def smallest(fail):
        for i in range(len(g.down)+1):
            sets=[S for S in choose(g.V,i) if suff(S,fail)]
            if sets:return sets
        raise AssertionError
    first=smallest(badQ)
    a=first[0].bit_count()
    b=smallest(badB)[0].bit_count()
    d=smallest(badD)[0].bit_count()
    def K(S):
        return min(T.bit_count() for T in range(g.V+1) if S&T==S and suff(T,badB))
    return [a,b,d,sorted({K(S)-b for S in first}),len(g.down)]

def run():
    assert __debug__
    g=Model()
    u,v=g.new(),g.new()
    ans=[evaluate(g,lambda J:bool(u&J)==bool(v&J))]
    assert ans[0]==[2,2,1,[0],2]
    for r in (1,2,3,4):
        g=Model()
        u,v,x=g.new(),g.new(),g.new(req=False)
        lo=g.new(u,x)|g.new(v,x)
        group=sum(g.new() for i in range(r+1))
        result=evaluate(g,lambda J:(J&lo)==lo and (group&~J).bit_count()%2==0)
        assert result==[2+r,3+r,2+r,[1],6+r]
        ans.append(result)
    (Path(__file__).resolve().parent/'parity.json').write_text(json.dumps(ans)+'\n',encoding='utf8')
    print(ans)
if __name__=='__main__': run()
