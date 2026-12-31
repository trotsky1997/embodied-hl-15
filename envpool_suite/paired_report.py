from pathlib import Path
import json,sys,csv,statistics,hashlib
import numpy as np
from engine import ROOT
def get(tag):
 p=ROOT/'jobs'/tag;rows=[json.loads(x) for x in (p/'rows.jsonl').read_text().splitlines()];m={(x['task'],x['seed']):x for x in rows};assert len(m)==len(rows);return m,json.loads((p/'summary.json').read_text()),json.loads((p/'manifest.json').read_text())
s=json.loads((ROOT/'PREREGISTERED.json').read_text());A,sa,ma=get(sys.argv[1]);B,sb,mb=get(sys.argv[2]);out=ROOT/sys.argv[3];out.mkdir(exist_ok=True,parents=True)
ts=s['tasks'];S=ma['seeds'];assert ma['split']==mb['split'] and ma['seeds']==mb['seeds'] and ma['mode']==mb['mode']=='full' and S==s[ma['split']]
assert set(A)==set(B)=={(t,i) for t in ts for i in S};assert all(v['steps']==500 for d in (A,B) for v in d.values());bs=np.random.default_rng(1733).integers(0,len(S),(20000,len(S)))
def stats(d,keys):
 r=[d[x] for x in keys];f=[x['first'] for x in r if x['first']];ret=[x['return_'] for x in r]
 return dict(n=len(r),any=len(f),final=sum(x['last'] for x in r),by200=sum(f0<=200 for f0 in f),median_first_among_successes=statistics.median(f) if f else None,median_first_censor501=statistics.median(x['first'] or 501 for x in r),mean_first_censor501=round(statistics.mean(x['first'] or 501 for x in r),3),mean_return=round(statistics.mean(ret),3),actor_errors=sum(bool(x['error']) for x in r))
result=[]
for t in ts:
 keys=[(t,z) for z in S];u,v=stats(A,keys),stats(B,keys)
 result.append(dict(task=t,**{'v1_'+k:x for k,x in u.items()},**{'v2_'+k:x for k,x in v.items()},new_wins=sum(B[k]['any'] and not A[k]['any'] for k in keys),new_losses=sum(A[k]['any'] and not B[k]['any'] for k in keys)))
def ci(x):
 arr=np.array(x);return [round(float(y),6) for y in np.quantile(arr[bs].mean(1),[.025,.975])]
keys=list(A);u=stats(A,keys);v=stats(B,keys);u.pop('mean_return');v.pop('mean_return')
allout={'v1':u,'v2':v,'any_rate_difference':(v['any']-u['any'])/len(keys),'paired_seed_block_bootstrap95_any_rate_difference':ci([np.mean([int(B[t,z]['any'])-int(A[t,z]['any']) for t in ts]) for z in S]),'v2_any_rate_bootstrap95':ci([np.mean([B[t,z]['any'] for t in ts]) for z in S]),'v1_any_rate_bootstrap95':ci([np.mean([A[t,z]['any'] for t in ts]) for z in S]),'first_step_ratio_median_successes':u['median_first_among_successes']/v['median_first_among_successes'],'mean_censored_ratio':u['mean_first_censor501']/v['mean_first_censor501'],'v1_harness_timing':sa,'v2_harness_timing':sb,'v1_tag':sys.argv[1],'v2_tag':sys.argv[2],'per_task':result,'protocol':'Fixed ten tasks; per task equal n. 20,000 bootstrap samples of shared seed blocks; intervals descriptive to this simulator distribution, not arbitrary tasks. mean first censored at 501; medians among successes have differing failed episode sets.'}
(out/'summary.json').write_text(json.dumps(allout,indent=2)+'\n')
with (out/'per-task.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
print(json.dumps({k:v for k,v in allout.items() if k not in ('v1_harness_timing','v2_harness_timing','per_task')},indent=2))
