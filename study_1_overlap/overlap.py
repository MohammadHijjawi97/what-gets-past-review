import csv,itertools,random,sys,statistics as st
d=sys.argv[1]
lab={(r['instance_id'],r['agent_id']):r['label'] for r in csv.DictReader(open(d+'/labels.csv',encoding='utf-8')) if r['set']=='main'}
R=list(csv.DictReader(open(d+'/cross.csv',encoding='utf-8'))); M=sorted({r['model'] for r in R})
V={(r['model'],r['instance_id'],r['agent_id']):r['verdict'] for r in R}
W=[p for p in lab if lab[p]=='wrong']; iss=sorted({p[0] for p in W}); print('wrong patches',len(W),'from issues',len(iss))
print('blank verdicts on wrong patches',[(m,p) for m in M for p in W if V[(m,)+p]==''])
def table(blank_as_miss=True): return {m:[(V[(m,)+p]=='pass') or (blank_as_miss and V[(m,)+p]=='') for p in W] for m in M}
C=list(itertools.combinations(range(11),5)); C2=list(itertools.combinations(range(11),2))
def stat(rows,comb):
    n=len(rows); mr=[sum(r[j] for r in rows)/n for j in range(11)]
    act=0
    from math import comb as c
    k=len(comb[0])
    for r in rows: act+=c(sum(r),k)
    act/=n*len(comb); e=0
    for s in comb:
        x=1
        for j in s: x*=mr[j]
        e+=x
    return act,e/len(comb)
for b in (True,False):
    T=table(b); rows=[tuple(T[m][i] for m in M) for i in range(len(W))]; by={}
    for p,r in zip(W,rows): by.setdefault(p[0],[]).append(r)
    for nm,comb in(('5 reviewers',C),('2 reviewers',C2)):
        a,e=stat(rows,comb); rng=random.Random(3); o=[]
        for _ in range(1000):
            s=[r for i in (rng.choice(iss) for _ in iss) for r in by[i]]; x,y=stat(s,comb); o.append((x/y if y else 0,x))
        q=sorted(x for x,_ in o); u=sorted(x for _,x in o)
        print('blank=miss' if b else 'blank=catch',nm,'escape',round(a,4),'95%',round(u[25],3),round(u[974],3),'independent',round(e,4),'ratio',round(a/e,1),'95% by issue',round(q[25],1),round(q[974],1))
