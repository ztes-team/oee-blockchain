"""Independent grid and schedule audit. The grid is a receiver's information set.
No ZTES code or code from v1.25 is used here. Optional data comparison.
"""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations,product
import csv,argparse,math
def require(v,msg):
    if not v:raise AssertionError(msg)
def read(folder,name):
    with (folder/'porodice'/(name+'.csv')).open(encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def labels(n):
    return [(i,s)for i in range(n)for s in (0,1)]
def word(cell):return 'LMH'[cell[0]]+'-+'[cell[1]]
def grid(n,base,out):
    # Bit 0 = O, others are the n-1 ordered threshold tests.
    cells=labels(n)
    signs=[((1<<i)-1)*2+s for i,s in cells]
    per=defaultdict(Counter); extremes=0; directrows=[]
    for index,(i,s) in enumerate(cells):
        mask0=1<<index
        opposite=sum(1<<idx for idx,(j,t)in enumerate(cells)if t!=s)
        same=((1<<(2*n))-1)^opposite^mask0
        masks=sorted(range(1<<n),key=int.bit_count)
        fixed=[sum(1<<k for k in range(2*n)if k!=index and not (v&(signs[k]^signs[index])))
               for v in range(1<<n)]
        def best(others):
            return next(v.bit_count()for v in masks if not fixed[v]&others)
        totals=Counter()
        for pool in range(1<<(2*n)):
            if not pool&mask0:continue
            a=best(pool&opposite)
            b=best(pool)
            d=best(pool&same)
            first=[v for v in masks if v.bit_count()==a and not fixed[v]&opposite&pool]
            # Search all completed masks keeping the entire first message.
            K=[next(v.bit_count()for v in masks if v&t==t and not fixed[v]&pool) for t in first]
            K0,K1=min(K),max(K)
            opp_here=bool((1<<(index^1))&pool)
            sides=[{t for idx,(j,t)in enumerate(cells)if (j-i)*direction>0 and pool>>idx&1}
                    for direction in (-1,1)]
            pred_min=not opp_here and all(len(c)==2 for c in sides)
            pred_max=not opp_here and any(1-s in c for c in sides) and all(not c or s in c for c in sides)
            require((K0>b)==pred_min and (K1>b)==pred_max,(pool,i,s,K))
            require(K1==a+d and K1<=b+1,(pool,i,s,a,b,d,K))
            ty=2 if K0>b else 1 if K1>b else 0
            totals[ty]+=1
            per[pool.bit_count()][ty]+=1
            if n==3:
                fam=frozenset(word(c)for k,c in enumerate(cells)if pool>>k&1)
                nb=sum(v.bit_count()==b and not fixed[v]&pool for v in masks)
                directrows.append((fam,word(cells[index]),a,b,d,len(first),nb,K0-a,K1-a,K0,K1))
        l=i;r=n-1-i
        C=lambda k:1+((1<<k)-1)*(1<<k)
        require(totals[2]==((1<<l)-1)**2*((1<<r)-1)**2,totals)
        require(totals[1]+totals[2]==C(l)*C(r)-(1<<(n-1)),totals)
    if n==3:
        with (out/'T10_grid.csv').open('w',encoding='utf8',newline='')as f:
            w=csv.writer(f)
            w.writerow('family cell a b d nQ nB r_min r_max K_min K_max'.split())
            for family,*data in directrows:w.writerow([' '.join(sorted(family))]+data)
        if base:
            ext=read(base,'sve_potporodice')
            original={(frozenset(r['family'].split()),r['cell'],*(int(r[k])for k in
                   'a b d nQ nB r_min r_max K_min K_max'.split()))for r in ext}
            require(len(ext)==len(original)==192 and original==set(directrows),'192')
    return [[n,k,math.comb(2*n,k),sum(v.values()),v[0],v[1],v[2]]for k,v in sorted(per.items())]

def payment(base):
    # Exhaustive permutations. Only use the relations from the paper.
    events='R1 R2 R3 F1 F2 F3 T O D'.split()
    edges='R1:R2 R2:R3 F1:F2 F2:F3 R1:F1 R2:F2 R3:F3 F1:T T:D F2:O F2:D'
    rel=[q.split(':') for q in edges.split()]
    valid={}
    for p in permutations(events):
        if any(p.index(t)>p.index(u) for t,u in rel):continue
        pre=p[:p.index('D')]
        cell=word((int('R3'in pre)+int('F3'in pre),int('O'in pre)))
        valid[' '.join(p)]=cell
    filtered={k:v for k,v in valid.items()if v!='M-'}
    def common(words):
        return {(u,v)for u,v in permutations(events,2)
                if all(k.split().index(u)<k.split().index(v) for k in words)}
    require(len(valid)==168 and len(filtered)==136 and len(common(valid))==23 and common(filtered)==common(valid),'orders')
    print('Orders',Counter(valid.values()))
    if base:
        ext=read(base,'provera_prenosa')
        require(len(ext)==304 and all(r['replay']=='OK' for r in ext),'run count')
        for i,pool in enumerate([valid,filtered]):
            require({r['order']:r['cell'] for r in ext if int(r['guarded'])==i}==pool,'order membership')
        rr=read(base,'vracanje')
        require(len(rr)==32 and {r['reinstated'] for r in rr}==set(valid)-set(filtered),'restore')
        for r in rr:
            plus=dict(filtered);plus[r['reinstated']]=valid[r['reinstated']]
            require(set(plus.values())==set(valid.values())and len(plus)==int(r['orders'])==137
                and r['cell']=='M+' and r['b']==r['K_min']==r['K_max']=='3','restore data')
        for row in read(base,'sve_potporodice'):
            family=row['family'].split()
            words=[x for x,v in valid.items()if v in family]
            require(int(row['orders'])==len(words)and int(row['common'])==len(common(words)),family)
def main(out,base):
    payment(base)
    with (out/'T10_counts.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow('positions cells families pairs no_extra avoidable unavoidable'.split())
        for n in range(1,8):
            rows=grid(n,base,out)
            w.writerows(rows)
            totals=[sum(r[i]for r in rows)for i in range(2,7)]
            require(totals[1]==2*n*(1<<(2*n-1)),n)
            print('Grid',n,totals)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--paper',type=Path)
    ap.add_argument('output',type=Path)
    opt=ap.parse_args()
    opt.output.mkdir(parents=True,exist_ok=False)
    main(opt.output,opt.paper)
