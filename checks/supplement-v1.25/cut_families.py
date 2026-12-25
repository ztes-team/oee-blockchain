"""Admission Semantics v1.25. Proposition 10 and independent execution for B.10.
Run with an unmodified ZTES Minimal v0.1.5 working tree.
The additional rule is external to ZTES. The 63 subfamilies are a finite
calculation over six distinct cuts, not 63 deployed scheduling policies.
"""
import sys,itertools as it,collections,json,csv,hashlib,argparse,tempfile,shutil
from pathlib import Path
def check(x,reason):
    if not x: raise ValueError(str(reason))

def save(folder,name,rows):
    with (folder/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def add_args(cli):
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--compare',type=Path,metavar='DIR',help='Compare every CSV cell with DIR')
    group.add_argument('--write',type=Path,metavar='NEW_DIR',help='Export CSVs to a new folder')

def run(args,fn):
    with tempfile.TemporaryDirectory(prefix='adm125-') as tmp:
        out=Path(tmp)
        fn(out)
        files=sorted(out.glob('*.csv'))
        check(files,'empty result')
        if args.compare:
            def parsed(p):
                with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
            for f in files:
                got=parsed(f)
                expected=parsed(args.compare/f.name)
                check(len(got)==len(expected),(f.name,len(got),len(expected)))
                for i,(a,b) in enumerate(zip(got,expected),1):
                    check(a==b,(f.name,i,a,b))
                print(f.name,len(got)-1,'OK')
        if args.write:
            args.write.mkdir(parents=True,exist_ok=False)
            for f in files:shutil.copyfile(f,args.write/f.name)

names='R1 R2 R3 F1 F2 F3 T O'.split()
lookup={'T':'transfer','R':'requests','F':'fraud_check','O':'override','D':'transfer'}
req=[dict(id=i,amount=50,**{'from':'a','to':'b'}) for i in (1,2,3)]
w={'from':'a','to':'b','amount':50}
cash={'requests':req,'fraud_check':[dict(id=i,passed=(i==1)) for i in (1,2,3)],
      'override':[{'id':2,'by':'supervisor-1'}],'transfer':[w]}
def digest(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()
def shuffle():
    # Pick the 5 valid request/check words, then place T,O,D in 3 of 9 slots.
    for x in it.combinations(range(6),3):
        y=[i for i in range(6) if i not in x]
        if not all(a<b for a,b in zip(x,y)):continue
        core=['']*6
        for j,(a,b) in enumerate(zip(x,y),1):
            core[a]=f'R{j}';core[b]=f'F{j}'
        for loc in it.combinations(range(9),3):
            for letters in ('TOD','OTD','TDO'):
                v=core.copy()
                for i,c in zip(loc,letters):v.insert(i,c)
                if v.index('F1')<v.index('T') and v.index('F2')<min(v.index('D'),v.index('O')):
                    yield tuple(v)
def code(c):
    return ('M' if 'R3'in c else 'L') if 'F3'not in c else 'H'
def test(order,guarded):
    seq=list(order);st=MemoryStore()
    impl=System(str(base)).run(st,plan=[{'phase':1},{'phase':2}],log=lambda *a:None)
    initial=len(list(read(st)));check(initial==9,initial)
    prefix=set()
    for a in seq:
        if a=='D':
            if guarded:check('R3'not in prefix or 'F3'in prefix or 'O'in prefix,seq)
            c=prefix.copy()
            before=list(read(st))
            decision,payload=impl.execute('transfer')
            entered=decision==ADMITTED
            check(decision==(ADMITTED if 'O'in c else FALSE) and payload==w,(seq,decision,payload))
            after=list(read(st))
            check(after[:len(before)]==before and len(after)-len(before)==int(entered),seq)
        else:
            status,r=impl.execute(lookup[a[0]])
            check(status==ADMITTED and r==cash[lookup[a[0]]][int(a[1])-1 if len(a)>1 else 0],seq)
            prefix.add(a)
    data=[dict(d)for d in read(st)]
    check(len(data)==17+int(entered) and verify(data)==[],seq)
    obs=collections.defaultdict(list)
    for j,t in enumerate(data):
        if t['coord']['kind']=='exec' and (not entered or j!=len(before)):
            obs[t['coord']['abstraction']].append(t['payload'])
    check(obs==cash,seq)
    return dict(order=' '.join(seq),cut=' '.join(sorted(c)),cell=code(c)+('+' if entered else '-'),
                answer=decision,record_length=len(data),events_before=len(c),
                local_projection=digest(obs),replay='OK',guarded=int(guarded))
def calc(c,cells,signs):
    # Exhaustive search over the 256 subsets of all 8 signs.
    mask=signs[c]
    def proofs(pool):
        return [s for s in range(256) if all((mask^signs[x])&s for x in pool)]
    def least(lst):
        k=min(x.bit_count()for x in lst)
        return [x for x in lst if x.bit_count()==k]
    sq=least(proofs([x for x in cells if x[-1]!=c[-1]]))
    bs=proofs([x for x in cells if x!=c])
    bd=least(bs)
    d=least(proofs([x for x in cells if x!=c and x[-1]==c[-1]]))[0].bit_count()
    a=sq[0].bit_count();b=bd[0].bit_count()
    K=[min(t.bit_count()for t in bs if s&t==s)for s in sq]
    fmt=lambda lst:'/'.join('+'.join(key for i,key in enumerate(names) if v&(1<<i)) or '-' for v in lst)
    return dict(cell=c,a=a,b=b,d=d,nQ=len(sq),nB=len(bd),proofQ=fmt(sq),proofB=fmt(bd),
                r_min=min(K)-a,r_max=max(K)-a,K_min=min(K),K_max=max(K))
def pairs(fam):
    return sorted(f'{a}<{b}' for a,b in it.permutations(names+['D'],2)
                  if all(order.index(a)<order.index(b) for order in fam))

def main(out):
    orders=list(shuffle())
    check(len(set(orders))==len(orders)==168,'not 168')
    grouped=collections.defaultdict(list)
    for order in orders:
        cut=order[:order.index('D')]
        grouped[code(cut)+('+' if 'O'in cut else '-')].append(order)
    allow=[v for v in orders if not v in grouped['M-']]
    check(len(allow)==136 and pairs(allow)==pairs(orders) and len(pairs(orders))==23,'guard')
    testrows=[test(v,g) for g,oset in [(False,orders),(True,allow)] for v in oset]
    save(out,'provera_prenosa.csv',testrows)
    signs={}
    for r in testrows:
        s=sum(1<<names.index(x)for x in r['cut'].split())
        check(signs.setdefault(r['cell'],s)==s,r)
    labs='L+ L- M+ M- H+ H-'.split()
    records=[]
    for n in range(1,7):
        for cells in it.combinations(labs,n):
            family=[t for x in cells for t in grouped[x]]
            paircount=len(pairs(family))
            for c in cells:
                records.append(dict(family=' '.join(cells),orders=len(family),common=paircount,**calc(c,cells,signs)))
    save(out,'sve_potporodice.csv',records)
    big=[r for r in records if r['K_min']>r['b']]
    check(len(records)==192 and len(big)==2 and all(r['cell'][0]=='M' and len(r['family'].split())==5 and r['common']==23 for r in big),big)
    expected={('L+ L- M+ H+ H-','M+',136), ('L+ L- M- H+ H-','M-',138)}
    check({(t['family'],t['cell'],t['orders']) for t in big}==expected, 'two exceptional pairs')
    check(all((t['a'],t['b'],t['d'],t['K_min'],t['K_max'])==(1,2,2,3,3) for t in big), big)
    check(len(set(t['family'] for t in records))==63 and sum(t['K_max']>t['b'] for t in records)==46,'families')
    # Insert each excluded execution individually into the 136 allowed orders.
    restored=[]
    for order in grouped['M-']:
        new=allow+[order]
        cuts={code(o[:o.index('D')])+('+' if o.index('O')<o.index('D') else '-') for o in new}
        val=calc('M+',cuts,signs)
        check((len(new),len(cuts),val['b'],val['K_min'],val['K_max'])==(137,6,3,3,3),val)
        restored.append(dict(reinstated=' '.join(order),orders=len(new),**val))
    save(out,'vracanje.csv',restored)
    print('Kmin>b',[(t['family'],t['cell'],t['orders']) for t in big],'Kmax>b',sum(t['K_max']>t['b']for t in records))
    cost=[]
    for g in (0,1):
        cells=tuple(t for t in labs if not(g and t=='M-'))
        for c in cells:
            cost.append(dict(guarded=g,orders=len(grouped[c]),**calc(c,cells,signs)))
    save(out,'cene_prenosa.csv',cost)
    # The inputs distributed with the paper are consulted only now.
    root=Path(__file__).resolve().parent/'nove_provere'
    for g,pth in enumerate(('payment_orders.csv','payment_guarded_136.csv')):
        old={r['order']:r for r in rows(root/pth)}
        for row in [r for r in testrows if r['guarded']==g]:
            r=old.pop(row['order'])
            check(all(str(row[k])==v for k,v in r.items()),r)
        check(not old,old)
    cp=json.loads((root/'common_pairs.json').read_bytes())
    check(cp['base']==pairs(orders)==cp['conditional'],'common pairs')
    for g,pth in enumerate(('payment_views.csv','payment_conditional.csv')):
        old=[x for x in rows(root/pth)if x.get('view','base')=='base']
        lookup_cost={r['cell']:r for r in cost if r['guarded']==g}
        for x in old:
            y=lookup_cost.pop(code(x['cut'].split())+('+' if x['answer']==ADMITTED else '-'))
            check(all(str(y[k])==x[k]for k in ['orders','a','b','d','nQ','nB','K_min','K_max','r_min','r_max']),x)
            check(y['proofQ']==x['S'] and (x['T']=='*' or set(y['proofB'].split('+'))==set(x['T'].split('+'))),x)
        check(not lookup_cost,pth)
    print('Matches',len(testrows),len(cost),len(records),len(big))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('repo',type=Path,help='ZTES Minimal v0.1.5 root')
    add_args(cli)
    args=cli.parse_args()
    z=args.repo.resolve()
    base=z/'examples'/'payment'
    check((base/'system.json').is_file(),'No payment example at the specified path')
    sys.path.insert(0,str(z))
    from ztes.system.system import System
    from ztes.substrate.store import MemoryStore,read
    from ztes.substrate.replay import verify
    from ztes.substrate.z0 import FALSE,ADMITTED
    run(args,main)
