"""Admission Semantics M2M 1.25. In-memory controls for ZTES Minimal v0.1.5, f322459a95062d5c5587058584c4009d8eedc51f.
Uses the original examples and the general certificate search in joint_prices.py.
The conditional policy is implemented in an external scheduler, never in the payment criterion.
"""
import sys,json,hashlib,argparse,itertools as it
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from joint_prices import read as rows,write,insist,costs,run

cli=argparse.ArgumentParser()
cli.add_argument('repo',type=Path)
cli.add_argument('--base',type=Path,default=Path(__file__).resolve().parent/'ztes_podaci')
cli.add_argument('--export',type=Path)
cli.add_argument('--compare',type=Path)
arg=cli.parse_args()
repo=arg.repo.resolve()
orig=arg.base.resolve()
sys.path.insert(0,str(repo))
from ztes.system.system import System
from ztes.substrate.store import MemoryStore,read
from ztes.substrate.replay import verify
from ztes.substrate.z0 import ADMITTED,FALSE

def begin(name):
    st=MemoryStore()
    s=System(str(repo/'examples'/name))
    z=s.run(st,log=lambda *args:None,plan=[{'phase':1},{'phase':2}])
    return st,z
def check(st):
    rec=[dict(e) for e in read(st)]
    insist(verify(rec)==[],'failed replay')
    issued=[(i,r['coord']['abstraction'],r['payload']) for i,r in enumerate(rec) if r['coord']['kind']=='exec']
    return rec,issued
def local(items):
    obs=defaultdict(list)
    for pos,name,w in items:obs[name].append(w)
    return dict(obs)
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def compare_price(info,archived):
    for key in 'abdrK':
        if key in archived:
            c=key+'_min' if key in 'rK' else key
            insist(int(archived[key])==info[c],(key,archived,info))
    insist(info['nQ']==info['nB']==1,'unexpected tie')

# Filter all 9! permutations with explicit index inequalities.
def orders():
    for perm in it.permutations('R1 R2 R3 F1 F2 F3 T D O'.split()):
        a,b,c,f,g,h,t,d,o=[perm.index(k) for k in 'R1 R2 R3 F1 F2 F3 T D O'.split()]
        if a<b<c and f<g<h and a<f<t<d and b<g<o and g<d and c<h:
            yield perm

def payment(out):
    old={r['order']:r for r in rows(orig/'payment_168.csv')}
    six={r['cut']:r for r in rows(orig/'payment_6.csv')}
    table=[]
    active={}
    names='R1 R2 R3 F1 F2 F3 T O'.split()
    histogram=Counter()
    expected=json.loads((repo/'examples/payment/system.json').read_bytes())['expect']['values']
    lookup=dict(R='requests',F='fraud_check',T='transfer',D='transfer',O='override')
    for perm in orders():
        row=old.pop(' '.join(perm))
        st,z=begin('payment')
        n=perm.index('D')
        left=perm[:n]
        mask=sum(1<<names.index(u) for u in left)
        for label in perm:
            answer,payload=z.execute(lookup[label[0]])
            if label=='D':
                outcome=answer
                insist(answer==row['decision']==(ADMITTED if 'O' in left else FALSE),perm)
                insist(payload==json.loads(row['candidate'])==expected['transfer'][1],row)
            else:insist(answer==ADMITTED,perm)
        rec,written=check(st)
        obs=local(written)
        insist(obs['fraud_check']==expected['fraud_check'] and obs['override']==expected['override'],row)
        insist(len(rec)==17+int(outcome==ADMITTED) and len(written)==len(rec)-9,row)
        if outcome==ADMITTED:
            insist(obs['transfer'].pop()==expected['transfer'][1],perm)
        insist(obs['transfer']==expected['transfer'][:1],perm)
        key=' '.join(sorted(left))
        insist(key==row['cut'],row)
        info=(outcome,key,len(rec),n)
        insist(active.setdefault(mask,info)==info,perm)
        histogram[key]+=1
        table.append(dict(order=row['order'],cut=key,answer=outcome,record_length=len(rec),
                          events_before=n,local_projection=digest(obs),replay='OK'))
    insist(len(table)==168 and not old and len(active)==6 and len({e['local_projection'] for e in table})==1,'payment inventory')
    write(out/'payment_orders.csv',table)
    summary=[]
    for j,(answer,key,N,n) in active.items():
        old6=six.pop(key)
        insist(histogram[key]==int(old6['orders']) and answer==old6['outcome'],old6)
        for view,ind in [('base',()),('length',(2,)),('rank',(3,)),('both',(2,3))]:
            possible=[k for k in active if all(active[k][i]==active[j][i] for i in ind)]
            price=costs(names,possible,j,lambda k:active[k][0]==answer,lambda k:k==j)
            if view=='base':
                compare_price(price,old6)
                insist(price['S']==old6['Q_evidence']=='O' and set(price['T'].split('+'))==set(old6['B_evidence'].split()),price)
            elif view=='length':insist(price['a']==0 and price['b']==int(old6['b'])-1,price)
            elif view=='rank':insist(price['a']==price['b']==int(n in (6,7)),price)
            else:insist(price['a']==price['b']==0,price)
            summary.append(dict(view=view,cut=key,orders=histogram[key],answer=answer,
                               record_length=N,events_before=n,**price))
    insist(not six,'payment archive')
    write(out/'payment_views.csv',summary)
    # Counterfactual subfamily. External scheduling rule, known to the recipient:
    # R3 < D < F3 implies O < D. This is not an enforcement claim about ZTES.
    def allowed(k):
        return not ('R3' in k and 'F3' not in k and 'O' not in k)
    retained=[e for e in table if allowed(e['cut'].split())]
    # Independent constructive generation. Only consult the current prefix
    # before D. Never use a decision outcome or an event from the future.
    needs=dict(R1=(),R2=('R1',),R3=('R2',),F1=('R1',),F2=('F1','R2'),
               F3=('F2','R3'),T=('F1',),O=('F2',),D=('T','F2'))
    def guarded(prefix=()):
        if len(prefix)==len(needs):
            yield prefix
            return
        for key,req in needs.items():
            if key in prefix or not set(req).issubset(prefix):continue
            if key=='D' and ('R3' in prefix and 'F3' not in prefix and 'O' not in prefix):
                continue
            yield from guarded(prefix+(key,))
    by_order={r['order']:r for r in retained}
    controlled=[]
    for order in guarded():
        st,z=begin('payment')
        observed=[]
        rowsame=by_order.pop(' '.join(order))
        for label in order:
            if label=='D':
                insist('R3' not in observed or 'F3' in observed or 'O' in observed,order)
            answer,payload=z.execute(lookup[label[0]])
            if label=='D':
                state=answer
                insist(state==rowsame['answer'] and payload==expected['transfer'][1],order)
            else:insist(answer==ADMITTED,(label,order))
            observed.append(label)
        rec,written=check(st)
        obs=local(written)
        if state==ADMITTED:insist(obs['transfer'].pop()==expected['transfer'][1],order)
        insist(digest(obs)==rowsame['local_projection'] and len(rec)==rowsame['record_length'],order)
        controlled.append(dict(order=' '.join(order),cut=rowsame['cut'],answer=state,local_projection=digest(obs),replay='OK'))
    insist(not by_order and len(controlled)==136 and sum(r['answer']==ADMITTED for r in controlled)==100,'guarded schedules')
    write(out/'payment_guarded_136.csv',controlled)
    def pairs(items):
        orders=[e['order'].split() for e in items]
        return sorted(f'{x}<{y}' for x,y in it.permutations(names+['D'],2)
                      if all(order.index(x)<order.index(y) for order in orders))
    insist(pairs(retained)==pairs(table) and len(pairs(table))==23 and len(retained)==136,'pair comparisons changed')
    controlled_cuts={c['cut'] for c in controlled}
    restricted=[j for j in active if active[j][1] in controlled_cuts]
    extra=[]
    for j in restricted:
        answer,key,N,n=active[j]
        price=costs(names,restricted,j,lambda k:active[k][0]==answer,lambda k:k==j)
        if 'R3' in key and 'F3' not in key:
            insist(histogram[key]==30 and price['S']=='O' and price['T']=='R3+F3' and
                   [price[i] for i in ('a','b','d','r_min','K_min','K_max')]==[1,2,2,2,3,3],price)
        extra.append(dict(cut=key,orders=histogram[key],answer=answer,**price))
    insist(len(extra)==5 and sum(int(r['orders']) for r in extra if r['K_min']>r['b'])==30,extra)
    write(out/'payment_conditional.csv',extra)
    (out/'common_pairs.json').write_text(json.dumps({'base':pairs(table),'conditional':pairs(retained)},indent=2),encoding='utf8')
    return dict(conditional=len(controlled),conditional_admitted=sum(r['answer']==ADMITTED for r in controlled),common_pairs=len(pairs(table)),runs=len(table),admitted=sum(e['answer']==ADMITTED for e in table),cuts=len(active))

def snapshot(out):
    name='passage/snapshot'
    baseline=MemoryStore()
    System(str(repo/'examples'/name)).run(baseline,log=lambda *a:None)
    ref=local(check(baseline)[1])
    members=['m1','m2','m3','m4']
    insist(len(ref['merge'])==12 and ref['passage']==[{'at':[],'round':3}],'agenda')
    sequence=[(key,i) for i in range(12) for key in members+['merge']]
    old={int(r['before_D']):r for r in rows(orig/'snapshot_10.csv')}
    data=[]
    for rank in range(15,61):
        st,z=begin(name)
        for i,(key,k) in enumerate(sequence,1):
            value=ref[key][k]
            outcome=z.execute(key,**({'occurrence':value} if key!='merge' else {}))
            insist(outcome==(ADMITTED,value),(i,key,outcome))
            if i==rank:
                decision=z.execute('passage')
                insist(decision==(ADMITTED,ref['passage'][0]),decision)
        rec,written=check(st)
        same=local(written)
        insist(same==ref,'different local history')
        idx=next(i for i,key,v in written if key=='passage')
        merges=sum(key=='merge' and i<idx for i,key,v in written)
        insist(merges==rank//5 and idx==rank+13,(merges,rank,idx))
        data.append(dict(rank=rank,before_D=merges,position=idx,primary=int(rank%5==0),
                         local_projection=digest(same),accepted_round=decision[1]['round'],replay='OK'))
    write(out/'snapshot_positions.csv',data)
    signs=[f'M{i}' for i in range(1,13)]
    summary=[]
    for mode in ('primary','expanded'):
        sample=[r for r in data if mode=='expanded' or r['primary']]
        insist(len({r['accepted_round'] for r in sample})==len({r['local_projection'] for r in sample})==1,mode)
        for vis in (False,True):
            for entry in sample:
                m=entry['before_D']
                worlds=[(1<<r['before_D'])-1 for r in sample if not vis or entry['position']==r['position']]
                j=(1<<m)-1
                c=costs(signs,worlds,j,lambda w:True,lambda w:w==j)
                insist(c['a']==0 and c['b']==c['d']==c['K_max']==(0 if vis else 1+int(3<m<12)),c)
                if mode=='primary' and not vis:
                    prior=old.pop(m)
                    compare_price(c,prior)
                    insist(int(prior['position'])==entry['position'] and int(prior['admitted_round'])==entry['accepted_round'],prior)
                    insist(set(prior['required'].split())==set(c['T'].split('+')),prior)
                summary.append(dict(mode=mode,position_visible=int(vis),position=entry['position'],before_D=m,**c))
    insist(not old and len(data)==46,'snapshot inventory')
    write(out/'snapshot_views.csv',summary)
    return dict(positions=len(data),primary=sum(e['primary'] for e in data),cuts=len(set(e['before_D'] for e in data)))

def calculate(out):
    return dict(payment=payment(out),snapshot=snapshot(out))
run(calculate,arg.export,arg.compare)
