"""Finite checks for Theorems 7′ and 9(C).
Python 3.10+, standard library, no input, no external programs. Run without -O.
Matches the definitions directly on finite sets. No previously supplied verification
code or stored manuscript outputs are used to calculate the answers.
"""
from itertools import combinations, product
from math import comb
from functools import lru_cache
import json

if not __debug__:
    raise SystemExit("Run without -O (assertions are part of the checks).")
out={}

def mask(n):
    return (1<<n)-1

def ones(A):
    while A:
        u=A&-A
        yield u.bit_length()-1
        A^=u

def meet(sets,M):
    for t in sets:M&=t
    return M

@lru_cache(maxsize=4)
def universe(n):
    """Bits index subsets of n signs. The same universe indexes cuts
    by the set of their signs agreeing with the actual history."""
    V=mask(1<<n)
    x=[]
    for i in range(n):
        if n<3:
            col=sum(1<<s for s in range(1<<n) if s>>i&1)
        else:
            if i<3:
                raw=bytes([0xaa,0xcc,0xf0][i:i+1])*(1<<(n-3))
            else:
                raw=(bytes(1<<(i-3))+b'\xff'*(1<<(i-3)))*(1<<(n-i-1))
            col=int.from_bytes(raw,'little')
        x.append(col)
    # Weight classes computed from the previous classes on one fewer bit.
    layer=[1]
    for i in range(n):
        layer=[a|(b<<(1<<i)) for a,b in zip(layer+[0],[0]+layer)]
    assert [k.bit_count() for k in layer]==[comb(n,j) for j in range(n+1)]
    return V,x,layer

def downward(A,x):
    # A set S fails if some violating history matches on at least S.
    for i,col in enumerate(x):
        A|=(A&col)>>(1<<i)
    return A

def measure(n,H,Q,B,forbid=0,extra=False):
    # H contains all admissible histories. Q and B contain agreements
    # with the actual value of each goal. The actual history is all ones.
    V,x,layers=universe(n)
    assert ((H&Q&B)>>mask(n))==1 and not (H&B&~Q)
    allowed=meet((V^x[j] for j in ones(forbid)),V)
    def minimum(f):
        return next(i for i,L in enumerate(layers) if L&f)
    def certs(bad):
        return allowed&~downward(bad,x)
    q=certs(H&~Q)
    basis=certs(H&~B)
    after=certs(H&Q&~B)
    a,b,d=map(minimum,(q,basis,after))
    first=left=q&layers[a]
    dist={}
    for k in range(b,n+1):
        finished=left&downward(basis&layers[k],x)
        if finished: dist[k]=finished.bit_count()
        left^=finished
        if not left:break
    assert not left
    if not extra:return a,b,d,dist
    return a,b,d,dist,first,basis&layers[b],after&layers[d],q.bit_count(),basis.bit_count(),after.bit_count()

def path21():
    # Y in [0,5], X in [6,10], lower events in [11,20].
    V,x,L=universe(21)
    H=V
    for i in range(5):
        H &= x[11+2*i] | ~(x[6+i]|x[i])
        H &= x[12+2*i] | ~(x[6+i]|x[i+1])
    Q=meet(x[11:],V)
    B=Q&meet(x[:6],V)
    ans=measure(21,H,Q,B,extra=True)
    a,b,d,dist,first,T,D,cq,cb,cd=ans
    assert (a,b,d,dist)==(5,6,6,{11:1})
    assert list(ones(first))==[mask(5)<<6]
    assert list(ones(T))==list(ones(D))==[mask(6)]
    # Independent verification of cut count by a path recurrence.
    # For neighboring y values, sum over x and both eligible lower signs.
    ways=[1,1]
    for i in range(5):
        ways=[sum(ways[l]*sum((1 if l or u else 2)*(1 if r or u else 2)
                              for u in (0,1)) for l in (0,1)) for r in (0,1)]
    assert sum(ways)==H.bit_count()
    out["path21"]=dict(masks=1<<21,cuts=H.bit_count(),cuts_Q=(Q&H).bit_count(),
        cuts_B=(B&H).bit_count(),all_cert_Q=cq,all_cert_B=cb,all_cert_B_given_Q=cd,
        a=a,b=b,d=d,total_cost_counts=dist,unique_Q="X",unique_B="Y",unique_B_given_Q="Y")

def regimes():
    count=0
    for b in range(7):
        for a in range(b+1):
            for d in range(b-a,b+1):
                m=a+d-b
                if a<b or not m:
                    n=b+3*m
                    V,x,L=universe(n)
                    H=V
                    for i in range(m):
                        H &= x[b+m+2*i] | ~(x[b+i]|x[b-d+i])
                        H &= x[b+m+2*i+1] | ~(x[b+i]|x[b-d+i+1])
                    Q=meet(x[:b-d]+x[b+m:],V)
                    B=Q&meet(x[:b],V)
                    assert measure(n,H,Q,B)==(a,b,d,{b+m:1})
                    count+=1
    out["path_parameters_b_le_6"]=count
    count=0
    for b in range(7):
        for a in range(b+1):
            for d in range(b-a,b+1):
                m,p=a+d-b,b-d
                for em in range(1,1<<(m+1)):
                    if a==b and not em&1:continue
                    E=list(ones(em))
                    U=max(E)
                    n=b+U+1
                    V,x,L=universe(n)
                    # Here a one means AFTER D. The G comparison is forbidden.
                    G=x[-1]
                    H=G&meet(x[:p]+x[b:-1],V)
                    hits=V^meet(x[:b],V)
                    for j in E:
                        hits&=V^meet(x[:p+m-j]+x[b:b+j],V)
                    H|=(V^G)&hits
                    target={b+j:1 for j in E}
                    assert measure(n,H,G,meet(x,V),1<<(n-1))==(a,b,d,target)
                    count+=1
    out["compact_ii_b_le_6"]=count
    # Two negative controls and a positive one with nonunique first sets.
    V,x,L=universe(11)
    H=meet((x[i]|~x[5+i] for i in range(5)),V)
    r=measure(11,H,meet(x[:5],V),meet(x,V))
    assert r==(5,6,6,{6+i:comb(5,i) for i in range(6)})
    out["same_max_only"]=r
    # H2 dropped. All 11 elements are required, with P empty.
    H=1<<2047
    for j in range(5,11):
        H |= 1<<(2047^(1<<j))
        for i in range(5): H |= 1<<(2047^(1<<j)^(1<<i))
    r=measure(11,H,meet(x[:5],V),meet(x,V))
    assert r==(5,6,6,{11:1})
    out["without_H2"]=r
    V,x,L=universe(6)
    H=V&(x[0]|~(x[2]|x[4]|x[5]))&(x[1]|~(x[3]|x[4]|x[5]))
    r=measure(6,H,x[0]&x[1],meet(x[:4],V))
    assert r==(1,2,2,{3:2})
    out["two_optimal_first_sets"]=r


def structural():
    # D incomparable. Generate all naturally labelled posets (all others
    # are covered up to relabeling). All their ideals can be actual cuts.
    tables=bases=systems=pos=multi=direct=0
    for n in range(1,6):
        V,x,L=universe(n)
        families={V}
        for i,j in combinations(range(n),2):
            families|={H&(x[i]|~x[j]) for H in families}
        assert len(families)==[0,1,2,7,40,357][n]
        tables+=len(families)
        bysize=sorted(range(1<<n),key=int.bit_count)
        for H in families:
            cuts=list(ones(H))
            for actual in cuts:
                diffs=[actual^j for j in cuts]
                compatible=[[d for d in diffs if not d&s] for s in range(1<<n)]
                for R in range(1<<n):
                    bases+=1
                    # beta[s] is a set of projections relative to the actual cut.
                    beta=[sum(1<<v for v in {d&R for d in allowed}) for allowed in compatible]
                    B=[t for t in bysize if beta[t]==1]
                    b=B[0].bit_count()
                    K=[min((t|s).bit_count() for t in B) for s in range(1<<n)]
                    # Enough to test the verdicts with accepting class beta[S].
                    # Any verdict with minimum S can be restricted to this
                    # subclass. The minimum stays the same and L cannot fall.
                    for cls in set(beta):
                        systems+=1
                        ok=[s for s in bysize if beta[s]&cls==beta[s]]
                        a=ok[0].bit_count()
                        gamma=[s for s in ok if s.bit_count()==a]
                        excess=min(K[s] for s in gamma)-b
                        assert b+3*excess<=n
                        E={K[s]-b for s in gamma}
                        j=max(E)
                        while j-1 in E: j-=1
                        assert b+max(E)+2*j<=n
                        if excess>0:
                            pos+=1
                            if len(gamma)>1:multi+=1
                        if R==mask(n):
                            U=B[0]
                            assert all(t&U==U for t in B)
                            assert (a==b)==all(beta[U^(1<<i)]&~cls for i in ones(U))
                            direct+=1
    out["structural_n_le_5"]=dict(orders=tables,triples_P_J_R=bases,
        tested_projection_classes=systems,positive_L=pos,multiple_optima_positive_L=multi,
        direct_tests=direct)


def boolean(table,args,V):
    return sum(meet([x if bitmask>>i&1 else V^x for i,x in enumerate(args)],V)
               for bitmask in ones(table))

def grid():
    # Exhaustively complete the cell matrix. A selected row/column event
    # requires its cells, with all other auxiliary events free to follow D.
    # No marked-row rule is used in constructing the tables of completions.
    count=positive=negative=0
    for n,s in [(1,0),(1,1),(1,2),(2,0),(2,1)]:
        rows=2*n+s
        cols=n+1
        num=rows*cols
        universe_all,cells,_=universe(num)
        r=[meet(cells[i*cols:(i+1)*cols],universe_all) for i in range(rows)]
        c=[meet(cells[j::cols],universe_all) for j in range(cols)]
        signs=cells+r+c
        bycost=[set(meet(sg,universe_all) for sg in combinations(signs,h)) for h in range(n+2)]
        assert min(h for h,cs in enumerate(bycost) if any(v.bit_count()==1 for v in cs))==n+1
        for psi in range(1<<(1<<(n+s))):
            true=any(all(psi>>(u|(v<<n))&1 for v in range(1<<s)) for u in range(1<<n))
            # compute F on all cell assignments
            good=boolean(psi,r[:n]+r[2*n:],universe_all)
            for p,q in zip(r[:n],r[n:2*n]):good|=p&q
            for p,q in zip(r[:n],r[n:2*n]):good&=p|q
            a=next(h for h,cs in enumerate(bycost) if any(not j&~good for j in cs))
            assert a==n+1-int(true)
            count+=1
            positive+=int(true)
            negative+=int(not true)
    out["grid"]=dict(instances=count,true_QBF=positive,false_QBF=negative)

def all_transcripts():
    checked=0
    for q in range(4):
        # Arbitrary full binary reply tree. Bits of oracle store the
        # correct answer at each node. Terminal bits encode acceptance.
        M=1<<q
        bound=2*M-1
        for oracle in range(1<<(M-1)):
            tstar=0
            for _ in range(q):
                tstar=2*tstar+1+((oracle>>tstar)&1)
            tstar-=M-1
            good=[]
            for t in range(M):
                node=0
                for i in reversed(range(q)):
                    reply=t>>i&1
                    if reply and not oracle>>node&1:break
                    node=2*node+1+reply
                else: good.append(t)
            assert max(good)==tstar
            for accept in range(1<<M):
                costs=[]
                for i in range(2):
                    scores=[2*t+(((accept>>t)&1)^i) for t in good]
                    # Include nonconstant common padding for the two sides.
                    costs.append(sum(2+(k%3)-int(any(x>=k for x in scores))
                                     for k in range(1,bound+1)))
                assert abs(costs[0]-costs[1])==1
                assert (costs[0]<=costs[1])==bool(accept>>tstar&1)
                checked+=1
    out["transcript_trees_q_le_3"]=checked

def selector():
    # 3 inputs per factor, then t,x,y,u,v,z
    V,x,L=universe(12)
    t,x1,y,u,v,z=x[6:]
    H=V&(x1|~u)&(y|~v)&(x1|~z)&(y|~z)
    B=meet(x[:11],V)
    def cost(tab):
        return min(s.bit_count() for s in range(8)
                   if all(tab>>k&1 for k in range(8) if k&s==s))
    left=[(cost(f),boolean(f,x[:3],V)) for f in range(128,256)]
    right=[(cost(g),boolean(g,x[3:6],V)) for g in range(128,256)]
    counts=[0]*3
    for (cf,F),(cg,G) in product(left,right):
        a,b,d,dist=measure(12,H,(t&F)|(x1&y&G),B)
        assert a==1+min(cf,cg) and b==9
        assert set(dist)==({b} if cf<cg else {b+1} if cf>cg else {b,b+1})
        counts[0 if cf<cg else 1 if cf==cg else 2]+=1
    out["selector_3bits"]=dict(pairs=sum(counts),less=counts[0],equal=counts[1],greater=counts[2])

def end_to_end():
    # All depth-one oracle machines with a two-bit predicate psi(u,v).
    # For each of three thresholds per side the predicate is either
    # constant (one existential padding bit, no universal bit), or psi.
    # The number of nonconstant slots is 4 over the two sides, so the
    # complete instance has 16 circuit inputs and 6 other signs.
    V,x,L=universe(22)
    t,X,Y,u,v,z=x[16:]
    H=V&(X|~u)&(Y|~v)&(X|~z)&(Y|~z)
    B=meet(x[:21],V)
    # The least set for B omits X, Y, z. Compare minimum
    # costs by testing S and all possible supersets for the two goals.
    count=0
    for accept in range(4):
        for table in range(16):
            answer=int(any(all((table>>(a+2*b))&1 for b in range(2)) for a in range(2)))
            expected=bool((accept>>answer)&1)
            Fs=[]
            idx=0
            for side in range(2):
                low=(accept&1)^side
                high=2+(((accept>>1)&1)^side)
                F=V
                for k in range(1,4):
                    p,q=x[idx:idx+2]
                    idx+=2
                    if low>=k: phi=V
                    elif high<k: phi=0
                    else:
                        phi=boolean(table,[p,x[idx]],V)
                        idx+=1
                    F&=(p|q)&((p&q)|phi)
                Fs.append(F)
            assert idx==16
            Q=(t&Fs[0])|(X&Y&Fs[1])
            qsigns=V^downward(H&~Q,x)
            a=next(i for i,layer in enumerate(L) if layer&qsigns)
            first=qsigns&L[a]
            # B is fixed iff all 19 mandatory signs are present.
            mandatory=meet(x[:16]+[t,u,v],V)
            assert V^downward(H&~B,x)==mandatory
            attainable=bool(first&downward(mandatory&L[19],x))
            assert attainable==expected
            count+=1
    out["complete_depth_one_reductions"]=count


def strict_comparison():
    # Count comparison in Appendix A.8 via Lukasiewicz & Malizia, Theorem 3.2.
    # Each side is a set of two distinct existential-universal predicates.
    # Each predicate has one variable in each block, hence 16 choices.
    # Use one extra independent literal on the LEFT to implement strict >.
    V,x,L=universe(19)
    extra,t,X,Y,u,v,z=x[12:]
    H=V&(X|~u)&(Y|~v)&(X|~z)&(Y|~z)
    B=meet(x[:18],V)
    mandatory=meet(x[:13]+[t,u,v],V)
    assert (V^downward(H&~B,x))==mandatory
    can_extend=downward(mandatory&L[16],x)
    def truth(pred):
        return int(any(all(pred>>(a+2*j)&1 for j in range(2)) for a in range(2)))
    def unit(o,pred):
        a,b,y=x[o:o+3]
        return (a|b)&((a&b)|boolean(pred,[a,y],V))
    def factors(o):
        return [(truth(r)+truth(s),unit(o,r)&unit(o+3,s)) for r,s in combinations(range(16),2)]
    paircount=equal=one_more=accepted=0
    for (r,F),(s,G) in product(factors(0),factors(6)):
        Q=(extra&t&F)|(X&Y&G)
        q=V^downward(H&~Q,x)
        a=next(i for i,layer in enumerate(L) if layer&q)
        first=q&L[a]
        assert a==1+min(5-r,4-s)
        assert bool(first&can_extend)==(r>s)
        assert bool(first&~can_extend)==(r<=s+1)
        paircount+=1
        equal+=int(r==s)
        one_more+=int(r==s+1)
        accepted+=int(r>s)
    out["second_proof"]=dict(pairs=paircount,equal_input_counts=equal,tie_cert_cost=one_more,yes=accepted)

def direct_sat():
    # Every truth table Phi on 1..4 inputs. Actual cut is all ones.
    # y is the only maximal event. When absent, x may be arbitrary.
    count=0
    for k in range(1,5):
        V,cols,layers=universe(k+1)
        y=cols[k]
        B=meet(cols,V)
        H=(V^y)|B
        for phi in range(1<<(1<<k)):
            Q=y|(V^phi)
            a,b,d,dist=measure(k+1,H,Q,B)
            assert b==1 and ((a==b)==bool(phi)) and min(dist)==1
            count+=1
    out["direct_sources_sat_tables"]=count

direct_sat()
path21()
regimes()
structural()
grid()
all_transcripts()
selector()
end_to_end()
strict_comparison()
print(json.dumps(out,indent=2,sort_keys=True))
