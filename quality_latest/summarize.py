"""Strict full paired next-quality report, with shared unchanged-eight actor rows."""
from pathlib import Path
import json,csv,sys,statistics,math
import numpy as np
P=Path(__file__).resolve().parent
pr=json.loads((P/'PREREGISTERED.json').read_text());ts=pr['tasks'];ss=pr['test'];changed=pr['changed_tasks'];N=len(ts)*len(ss)
def read(tag,scope):
 d=P/'jobs'/tag;m=json.loads((d/'manifest.json').read_text());assert m['split']=='test' and m['mode']=='full500' and m['tasks']==scope and m['seeds']==ss
 rows={}
 for r in map(json.loads,(d/'rows.jsonl').open()):
  k=(r['task'],r['seed']);assert k not in rows and r['steps']==500 and r['any']==(r['first'] is not None) and (not r['last'] or r['any']);rows[k]=r
 assert set(rows)=={(t,s) for t in scope for s in ss} and json.loads((d/'summary.json').read_text())['n']==len(rows)
 return rows
base=read('test-v1-500',ts);new=read('test-v3-500',ts);old_measured=read('test-v2-500',changed)
equiv=json.loads((P/'unchanged-parity.json').read_text());assert equiv['exact'] and set(equiv['task_scope'])==set(ts)-set(changed)
old={k:(old_measured[k] if k[0] in changed else v) for k,v in new.items()}
def stat(rr):
 f=[r['first'] for r in rr if r['any']];n=len(rr);a=sum(r['any'] for r in rr)
 return dict(n=n,any=a,fail=n-a,any_rate=a/n,final=sum(r['last'] for r in rr),by200=sum(k<=200 for k in f),median_first=statistics.median(f) if f else None,mean_censored=statistics.mean(r['first'] or 501 for r in rr),mean_return=statistics.mean(r['return_'] for r in rr),errors=sum(bool(r['error']) for r in rr))
def compare(a,b,field):
 A=np.array([[int(a[t,s][field]) for t in ts]for s in ss]);B=np.array([[int(b[t,s][field]) for t in ts]for s in ss]);D=B-A
 f0=(1-A).sum();f1=(1-B).sum()
 rng=np.random.default_rng(818220);boot=[];ratio=[]
 for _ in range(100):
  i=rng.integers(0,len(ss),(100,len(ss)));aa=(1-A).sum(axis=1)[i].sum(axis=1);bb=(1-B).sum(axis=1)[i].sum(axis=1)
  boot.extend((100*D.mean(axis=1)[i].mean(axis=1)).tolist());ratio.extend([float(a/b) if b else math.inf for a,b in zip(aa,bb)])
 return dict(wins=int((D==1).sum()),losses=int((D==-1).sum()),delta_pp=100*float(D.mean()),delta95=np.quantile(boot,[.025,.975]).tolist(),base_fail=int(f0),candidate_fail=int(f1),failure_ratio=float(f0/f1) if f1 else None,tenfold_point=bool(f1*10<=f0),failure_ratio_bootstrap95=[float(x) if math.isfinite(x) else None for x in (sorted(ratio)[int(.025*len(ratio))],sorted(ratio)[min(len(ratio)-1,int(.975*len(ratio)))])],bootstrap_zero_candidate_fail=sum(not math.isfinite(x) for x in ratio))
models={'v1':base,'v2':old,'v3':new};result={'note':'v2 rows for eight byte-identical unchanged actors shared with v3, not separate simulated episodes. Changed two actors independently simulated. 11,000 actual episodes. All models same fresh seed cohort.', 'total':{m:stat(list(rows.values())) for m,rows in models.items()},'per_task':{m:{t:stat([rows[t,s] for s in ss]) for t in ts} for m,rows in models.items()},'paired':{m:{f:compare(rows,new,f) for f in ('any','last')} for m,rows in {'v1':base,'v2':old}.items()}}
(P/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
with (P/'summary.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=['actor','task','n','any','fail','final','by200','median_first','mean_censored','mean_return','errors'],extrasaction='ignore');w.writeheader()
 for m in models:
  for t,r in [('ALL',result['total'][m]),*result['per_task'][m].items()]:w.writerow(dict(actor=m,task=t,**r))
print(json.dumps({'total':result['total'],'paired':result['paired']},indent=2))
