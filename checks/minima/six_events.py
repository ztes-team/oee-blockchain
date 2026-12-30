"""Full truth-table census by compressed counting on the six-event example.
Standard Python 3.10+. Each mask is a set of events before a free D.
0,1 denote x1,x2 and 2,3,4,5 denote y1,y2,y3,y4. All are required.
"""
from collections import Counter
from math import comb
if not __debug__: raise SystemExit('Enable assertions')
cuts=[i for i in range(64) if (i>>2)&3 & ~i == 0]
assert len(cuts)==36
# Independent audit check. For each S, compute K(S) directly.
audits=[s for s in range(64) if not any(not s&~i for i in cuts[:-1])]
b=min(s.bit_count() for s in audits)
cost=[min(t.bit_count() for t in audits if not s&~t) for s in range(64)]
assert b==4
pairs=[s for s in range(64) if s.bit_count()==2]
triples=[s for s in range(64) if s.bit_count()==3]
def compatible(i,sets):
    return sum(1<<j for j,s in enumerate(sets) if not s&~i)
mask2=(1<<len(pairs))-1
mask3=(1<<len(triples))-1
# Count all normalized tables, actual accepted. Merge partial assignments
# with the same surviving Q-candidates of sizes 2 and 3 and the same
# surviving conditional B-candidates of size 3. Each rejection destroys
# all compatible Q-candidates. Each nonactual acceptance destroys all
# compatible conditional B-candidates. No condition on monotonicity.
states={(mask2,mask3,mask3):1}
for cut in cuts[-2::-1]:
    c2=compatible(cut,pairs)
    c3=compatible(cut,triples)
    new=Counter()
    for (p,t,d),v in states.items():
        new[p&~c2,t&~c3,d]+=v
        new[p,t,d&~c3]+=v
    states=new
assert sum(states.values())==2**35
sizes=Counter()
profiles=Counter()
for (p,t,d),v in states.items():
    if p or not t or d: continue  # require a=3,d=b=4
    count=Counter(cost[s]-b for j,s in enumerate(triples) if t>>j&1)
    if max(count)!=2: continue
    assert set(count)=={0,1,2}
    profile=tuple(count[i] for i in range(3))
    assert all(lo<=obs<=hi for lo,obs,hi in zip((2,2,1),profile,(4,6,2)))
    assert 2*profile[2]<=profile[1]<=profile[0]+2
    assert profile[1]<=2*profile[0] and profile[2]<=profile[0]
    sizes[sum(profile)]+=v
    profiles[profile]+=v
assert set(sizes)==set(range(5,13))
print('Legal cuts:',len(cuts),'Normalized truth tables:',sum(states.values()))
print('Distinct terminal states:',len(states))
print('Cases a=3, b=d=4, U=2:',sum(sizes.values()))
print('g histogram:',sorted(sizes.items()))
print('Distinct profiles:',len(profiles))
for pr,amount in sorted(profiles.items()):print(pr,amount)
print('PASS')
