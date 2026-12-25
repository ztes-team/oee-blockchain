"""ZTES Minimal v0.1.5. Independent M2M checks, separate from upstream results.
Run with Python 3.12+ and numpy. Pass the unmodified tag directory as first argument.
Only the local in-memory cases are executed. No connection to a payment service.
"""
from pathlib import Path
from itertools import combinations,permutations
from collections import Counter,defaultdict
import sys, json, csv, hashlib, argparse, importlib.util
if not __debug__:raise SystemExit("Do not use -O")
PIN='f322459a95062d5c5587058584c4009d8eedc51f'
p=argparse.ArgumentParser()
p.add_argument('repo',type=Path)
p.add_argument('--out',type=Path)
p.add_argument('--workers',action='store_true')
p.add_argument('--compare',type=Path)
args=p.parse_args()
zr=args.repo.resolve()
if (zr/'.git'/'HEAD').is_file():
    ref=(zr/'.git'/'HEAD').read_text().strip()
    if not ref.startswith('ref:'):assert ref==PIN
for topic in ('passage','inheritance'):
    dr=zr/'experiments'/topic/'results'
    for line in (dr/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        h,f=line.split()
        assert hashlib.sha256((dr/f).read_bytes()).hexdigest()==h
sys.path[:0]=[str(zr),str(zr/'experiments/inheritance')]
def runner(topic):
    s=importlib.util.spec_from_file_location('test_'+topic,zr/'experiments'/topic/'run.py')
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
import corpus,inherit
from ztes.system.system import System
from ztes.substrate.store import MemoryStore,read
from ztes.substrate.replay import verify
from ztes.substrate.z0 import ADMITTED,FALSE
ih=runner('inheritance')
pg=runner('passage')
def src(name,topic='inheritance'):
    return json.loads((zr/'experiments'/topic/'results'/(name+'.json')).read_bytes())
def results():
    orig=src('summary')
    rs,ts=src('records'),src('targets')
    assert len(rs)==47 and len(ts)==114
    assert sum(t['H3_deletions'] for t in ts)==1612
    assert sum(len(t['H3_naive_accepts']) for t in ts)==5
    assert all(not t['H3_skeleton_accepts'] for t in ts)
    h=ih.h4()
    assert h==src('h4')
    assert ih.summarize(rs,ts,h)==orig
    K=corpus.run_system('examples/payment')
    assert not verify(K)
    t=inherit.final_result(K)
    assert t==17
    r=ih.study_target('payment',K,t,inherit.spec_from(K),inherit.kinds(K))
    assert r==next(tg for tg in ts if tg['record']=='payment')
    assert r['H3_naive_accepts']==[11,15] and r['H3_skeleton_accepts']==[]
    return dict(target=r,h4=h)
N={'R1':'requests','R2':'requests','R3':'requests','F1':'fraud_check','F2':'fraud_check','F3':'fraud_check','O':'override','T':'transfer','D':'transfer'}
edges='R1:R2 R2:R3 R1:F1 R2:F2 R3:F3 F1:F2 F2:F3 F1:T F2:O T:D F2:D'
pred={n:set() for n in N}
for a,b in (e.split(':') for e in edges.split()):pred[b].add(a)
def extensions(s=()):
    if len(s)==len(N):
        yield s
        return
    for n in N:
        if n not in s and pred[n]<=set(s):
            yield from extensions(s+(n,))
def start(d):
    s,st=System(zr/'examples'/d),MemoryStore()
    z=s.run(st,log=lambda *a:None,plan=[{'phase':1},{'phase':2}])
    return st,z
def exercise(order):
    st,z=start('payment')
    result={};streams=defaultdict(list)
    for i,n in enumerate(order):
        r,w=z.execute(N[n])
        if n=='D':
            assert w=={'amount':50,'from':'a','to':'b'}
            assert r==(ADMITTED if 'O' in order[:i] else FALSE)
            result=dict(order=' '.join(order),candidate=json.dumps(w,sort_keys=True),decision=r,cut=' '.join(sorted(order[:i])))
        else:
            assert r==ADMITTED,(order,n,r)
            streams[N[n]].append(w)
    rec=[dict(e) for e in read(st)]
    assert not verify(rec)
    assert len(rec)==17+(result['decision']==ADMITTED)
    assert [e['payload'] for e in rec if e['coord']['kind']=='exec' and e['coord']['abstraction']=='transfer']==[{'from':'a','to':'b','amount':50}]*(1+(result['decision']==ADMITTED))
    return result,json.dumps(streams,sort_keys=True)
def parts(A):
    for n in range(len(A)+1):
        for t in combinations(A,n):yield frozenset(t)
def textset(s):return ' '.join(sorted(s)) or '-'
def profile(rows,signs):
    H={frozenset(r['cut'].split()):r['decision'] for r in rows}
    freq=Counter(frozenset(r['cut'].split()) for r in rows)
    domain=list(parts(sorted(signs)))
    lines=[]
    for j in sorted(H,key=lambda x:(len(x),sorted(x))):
        def minimum(others,pre=frozenset()):
            diffs=[j^k for k in others]
            ok=[t for t in domain if not(t&pre) and all((t|pre)&d for d in diffs)]
            return [t for t in ok if len(t)==len(ok[0])]
        B=[k for k in H if k!=j]
        Q=[k for k in H if H[k]!=H[j]]
        known=[k for k in B if H[k]==H[j]]
        S=minimum(Q);T=minimum(B);U=minimum(known)
        assert S==[{'O'}]
        a,b,d=map(lambda l:len(l[0]),(S,T,U))
        r=len(minimum(B,S[0])[0])
        assert b==a+r and r==d==1+int(('R3' in j) and ('F3' not in j))
        assert len(T)==1
        lines.append(dict(cut=textset(j),orders=freq[j],outcome=H[j],Q_evidence=textset(S[0]),B_evidence=textset(T[0]),a=a,b=b,d=d,r=r,K=a+r))
    assert len(lines)==6
    return lines
def snapshot_test():
    # Only member payloads and merge payloads are disclosed, not the global addresses.
    h0=pg.streams(pg.run_agenda('snapshot'))
    assert len(h0['merge'])==12 and h0['passage']==[{'at':[],'round':3}]
    out=[]
    for moment in range(3,13):
        st,z=start('passage/snapshot')
        for i in range(1,13):
            for member in pg.MEMBERS:
                v=h0[member][i-1]
                assert z.execute(member,occurrence=v)==(ADMITTED,v)
            assert z.execute('merge')==(ADMITTED,h0['merge'][i-1])
            if i==moment:assert z.execute('passage')==(ADMITTED,h0['passage'][0])
        record=[dict(e) for e in read(st)]
        assert verify(record)==[]
        h=pg.streams(record)
        assert all(h[n]==h0[n] for n in (*pg.MEMBERS,'merge','passage'))
        s=next(n for n,e in enumerate(record) if e['coord'].get('abstraction')=='passage' and e['coord']['kind']=='exec')
        merge_count=sum(e['coord'].get('abstraction')=='merge' and e['coord']['kind']=='exec' for e in record[:s])
        assert moment==merge_count
        # Full merge chain, fixed candidate, constant activation and positive Q.
        # Among the ten controlled histories, compute certificates independently.
        enough=[e for e in parts(range(1,13)) if all(
            i==moment or any((j<=i)!=(j<=moment) for j in e) for i in range(3,13))]
        b=len(enough[0])
        assert [e for e in enough if len(e)==b]==[{k for k in (moment,moment+1) if 4<=k<=12}]
        out.append(dict(before_D=merge_count,position=s,admitted_round=h['passage'][0]['round'],a=0,b=b,r=b,K=b,
               required=' '.join(f'M{j}' for j in sorted(enough[0]))))
    return out
def checked_workers():
    a=pg.part_a(True,log=pg.quiet)
    for k,x in a.items():assert x['agenda']==src('ztes','passage')[k]['agenda']
    return a
def save(directory,data):
    for n,rows in data.items():
        if n.endswith('.json'):
            (directory/n).write_text(json.dumps(rows,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')
        else:
            with (directory/n).open('w',newline='',encoding='utf-8-sig') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]))
                w.writeheader();w.writerows(rows)
def main():
    first=results()
    orders=list(extensions())
    assert len(orders)==len(set(orders))==168
    # Cross-check the generator against all permutations, with independent rank tests.
    assert set(orders)=={o for o in permutations(N) if all(o.index(a)<o.index(b) for b in N for a in pred[b])}
    data=[exercise(o) for o in orders]
    assert len({s for _,s in data})==1
    rows=[r for r,_ in data]
    assert len({r['candidate'] for r in rows})==1
    labels=Counter(r['decision'] for r in rows)
    assert labels=={ADMITTED:100,FALSE:68}
    costs=profile(rows,set(N)-{'D'})
    snap=snapshot_test()
    stable={'kontrola.json':dict(pin=PIN,inheritance=first,count=labels,other_streams=json.loads(data[0][1]),edges=edges,
                                candidate=json.loads(rows[0]['candidate'])),
            'payment_168.csv':rows,'payment_6.csv':costs,'snapshot_10.csv':snap}
    if args.compare:
        for n,r in stable.items():
            if n.endswith('.json'): assert r==json.loads((args.compare/n).read_bytes())
            else:
                with (args.compare/n).open(encoding='utf-8-sig',newline='') as f:
                    assert list(csv.DictReader(f))==[{k:str(v) for k,v in t.items()} for t in r]
        print('Deterministic controls agree.')
    if args.workers:
        a=checked_workers()
        stable['ponovljeni_rasporedi.json']=a
        for k,v in a.items():print(k,v['runs'],v['R2_all'],v['member_streams_distinct'],v['merge_streams_distinct'],v['passages_distinct'])
    if args.out:
        args.out.mkdir()
        save(args.out,stable)
    print('Payment:',dict(labels),'cuts:',len(costs),'snapshot:',len(snap),'H3 deletions:',first['target']['H3_deletions'])
if __name__=='__main__':main()
