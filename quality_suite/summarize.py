"""Paired heldout report, all native horizons and exact cohort validation."""
from pathlib import Path
import sys,math,json,csv,statistics
import numpy as np
ROOT=Path(__file__).resolve().parent
p=json.loads((ROOT/'PREREGISTERED.json').read_text())
TS=p['tasks'];SS=p['test'];keys={(t,s) for t in TS for s in SS};N=len(keys)
def get(tag):
 path=ROOT/'jobs'/tag
 conf=json.loads((path/'manifest.json').read_text());assert conf['split']=='test' and conf['seeds']==SS and conf['tasks']==TS and conf['mode']=='full500'
 rows={}
 for l in (path/'rows.jsonl').open():
  r=json.loads(l);k=(r['task'],r['seed']);assert k not in rows and k in keys and r['steps']==500
  assert r['any']==(r['first'] is not None) and (not r['last'] or r['any'])
  rows[k]=r
 assert set(rows)==keys and json.loads((path/'summary.json').read_text())['n']==N
 return rows
def wilson(x,n):
 z=1.959964;p=x/n;cen=(p+z*z/(2*n))/(1+z*z/n);off=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n);return [max(0,cen-off),min(1,cen+off)]
def stat(rows):
 n=len(rows);a=sum(r['any'] for r in rows);f=sum(r['last'] for r in rows);first=[r['first'] for r in rows if r['any']]
 return dict(n=n,any=a,fail=n-a,any_rate=a/n,any_wilson95=wilson(a,n),final=f,final_rate=f/n,final_wilson95=wilson(f,n),by200=sum(x<=200 for x in first),median_first=statistics.median(first) if first else None,mean_censored=statistics.mean(r['first'] or 501 for r in rows),mean_return=statistics.mean(r['return_'] for r in rows),errors=sum(bool(r['error']) for r in rows))
def pair(b,c):
 out={}
 for field in ('any','last'):
  x=np.array([[int(b[t,s][field]) for t in TS] for s in SS]);y=np.array([[int(c[t,s][field]) for t in TS] for s in SS]);d=y-x
  rng=np.random.default_rng(258761);boot=[]
  for j in range(200):
   ix=rng.integers(0,len(SS),(100,len(SS)))
   boot.extend(d.mean(axis=1)[ix].mean(axis=1))
  losses=int(np.sum(d==-1));wins=int(np.sum(d==1));out[field]=dict(wins=wins,losses=losses,ties=N-wins-losses,delta_pp=100*float(d.mean()),delta95_pp=(100*np.quantile(boot,[.025,.975])).tolist(),baseline_fail=int((1-x).sum()),candidate_fail=int((1-y).sum()),failure_reduction_ratio=float((1-x).sum()/(1-y).sum()) if int((1-y).sum()) else None,target10_pass=bool((1-y).sum()*10<=(1-x).sum()))
 return out
def main():
 labels=['v1','v2','v3'];tags=sys.argv[1:];assert len(tags)==3
 models={m:get(t) for m,t in zip(labels,tags)}
 table={m:{t:stat([rows[t,s] for s in SS]) for t in TS} for m,rows in models.items()}
 total={m:stat(list(rows.values())) for m,rows in models.items()}
 comparisons={m:pair(models[m],models['v3']) for m in ('v1','v2')}
 report=dict(protocol='500 seeds x 10 tasks, paired fresh starts, 500 native simulation steps; all groups same denominator',table=table,total=total,comparisons=comparisons)
 (ROOT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
 with (ROOT/'summary.csv').open('w') as f:
  fields=['actor','task','n','any','fail','final','by200','median_first','mean_censored','mean_return','errors'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
  for m in labels:
   for t,v in [('TOTAL',total[m]),*table[m].items()]:w.writerow(dict(actor=m,task=t,**v))
 print(json.dumps({'total':total,'comparisons':comparisons},indent=2))
if __name__=='__main__':main()
