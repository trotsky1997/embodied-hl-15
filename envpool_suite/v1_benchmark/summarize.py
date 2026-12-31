"""Only run after all methods finish; validates each preregistered episode exactly once."""
from pathlib import Path
import argparse,collections,csv,json,math,statistics
from tasks import TASKS,TEST
def load(p):
 m=json.loads((p/'manifest.json').read_text());v=[json.loads(x) for x in (p/'rows.jsonl').read_text().splitlines()]
 assert m['seeds']==TEST and m['tasks']==TASKS and len(v)==len(TEST)*len(TASKS)
 assert {(x['task'],x['seed']) for x in v}=={(t,s) for t in TASKS for s in TEST}
 assert all(x['steps']==500 for x in v)
 return v,m
def wilson(k,n):
 z=1.959963984540054;p=k/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return max(0,c-w),min(1,c+w)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--hl',required=True,type=Path);ap.add_argument('--random',required=True,type=Path);ap.add_argument('--noop',type=Path);ap.add_argument('--v0',type=Path);ap.add_argument('--out',type=Path,default=Path('report'));a=ap.parse_args()
 runs={m:load(getattr(a,m))[0] for m in ('hl','random','noop','v0') if getattr(a,m)}
 results=[]
 for t in TASKS:
  entry={'task':t,'n':len(TEST)}
  for m,rows in runs.items():
   v=[x for x in rows if x['task']==t];k=sum(x['success'] for x in v);lo,hi=wilson(k,len(v));entry.update({m+'_success':k,m+'_success_by_200':sum(x['first_success'] is not None and x['first_success']<=200 for x in v),m+'_final_success':sum(x['last_success'] for x in v),m+'_ci95_low':round(lo,5),m+'_ci95_high':round(hi,5),m+'_mean_return':round(statistics.mean(x['return_'] for x in v),4),m+'_sd_return':round(statistics.stdev(x['return_'] for x in v),4),m+'_vision_errors':sum(bool(x['error']) for x in v)})
  results.append(entry)
 a.out.mkdir(exist_ok=True,parents=True)
 with (a.out/'per-task.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
 (a.out/'summary.json').write_text(json.dumps({'criterion':'official success at any of 500 steps','tasks':results,'n_test_per_task':len(TEST),'totals':{m:sum(x[m+'_success'] for x in results) for m in runs}},indent=2))
 print((a.out/'summary.json').read_text())
if __name__=='__main__':main()
