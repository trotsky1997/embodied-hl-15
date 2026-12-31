#!/usr/bin/env python3
"""Strict summary of a frozen, paired MetaWorld JSONL experiment.

Example (after all held-out runs are complete):
python summarize_pairs.py --reference final --run final=RUN_A --run random=RUN_B \
 --run noop=RUN_C --run v0=RUN_D --out comparison.json

Inputs are directories containing manifest.json and rows.jsonl. The expected task
and seed list comes from this script's independent copy of the preregistered tasks.py.
No rollout or policy code is executed.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import random
import statistics as st

Z95 = 1.959963984540054
HORIZON = 500
FIELDS = ('success', 'last_success')

def wilson(k, n, z=Z95):
    if not n: raise ValueError('no observations')
    p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d
    m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0.,c-m),min(1.,c+m)]

def exact_mcnemar(wins, losses):
    m=wins+losses
    return min(1.,2*sum(math.comb(m,k) for k in range(min(wins,losses)+1))/2**m) if m else 1.

def percentile(values, q):
    ordered=sorted(values)
    j=(len(ordered)-1)*q
    i=int(j); a=j-i
    return ordered[i]*(1-a)+ordered[min(i+1,len(ordered)-1)]*a

def bootstrap_mean_ci(values, rng, draws):
    n=len(values)
    means=[sum(values[rng.randrange(n)] for _ in range(n))/n for _ in range(draws)]
    return [percentile(means,.025),percentile(means,.975)]

def check_unique_list(name, values):
    if not values or len(set(values))!=len(values):
        raise ValueError(f'{name}: expected nonempty list without duplicates')

def load_run(path, tasks, seeds, split='test'):
    """Strict validation against predeclared tasks/seeds, not just run manifests."""
    path=Path(path)
    m=json.loads((path/'manifest.json').read_text())
    if m.get('split')!=split:
        raise ValueError(f'{path}: manifest split {m.get("split")!r} != {split!r}')
    for field, expected in [('tasks',tasks),('seeds',seeds)]:
        observed=m[field]
        check_unique_list(f'{path}: manifest {field}', observed)
        if set(observed)!=set(expected):
            raise ValueError(f'{path}: manifest {field} mismatch; missing={set(expected)-set(observed)} unexpected={set(observed)-set(expected)}')
    if m.get('mode') not in ('hl','random','noop'):
        raise ValueError(f'{path}: invalid manifest mode {m.get("mode")!r}')
    expected={(t,s) for t in tasks for s in seeds}
    rows={}; duplicates=[]; extras=[]
    for n,line in enumerate((path/'rows.jsonl').read_text().splitlines(),1):
        if not line.strip(): continue
        try:
            r=json.loads(line)
            key=(r['task'],r['seed'])
            if type(r['seed']) is not int: raise ValueError('seed must be int')
            if key not in expected: extras.append(key); continue
            if key in rows: duplicates.append(key); continue
            if r['mode']!=m['mode']: raise ValueError('row mode differs from manifest')
            if any(type(r[f]) is not bool for f in FIELDS):
                raise ValueError('success fields must be boolean')
            if r['last_success'] and not r['success']: raise ValueError('last_success implies success')
            if type(r['steps']) is not int or not 1<=r['steps']<=HORIZON: raise ValueError('invalid steps')
            first=r['first_success']
            if r['success']:
                if type(first) is not int or not 1<=first<=r['steps']: raise ValueError('invalid first_success')
            elif first is not None: raise ValueError('failed episode has first_success')
            if not math.isfinite(r['return_']): raise ValueError('nonfinite return')
            rows[key]=r
        except (KeyError,TypeError,ValueError) as exc:
            raise ValueError(f'{path}/rows.jsonl:{n}: {exc}') from exc
    missing=expected-set(rows)
    if missing or duplicates or extras:
        raise ValueError(f'{path}: missing={sorted(missing)} duplicates={duplicates} unexpected={extras}')
    return m,rows

def rate(v):
    n=len(v); k=sum(v)
    return {'count':k,'n':n,'rate':k/n,'wilson95':wilson(k,n)}

def row_stats(rows):
    successes=[r['first_success'] for r in rows if r['success']]
    out={f:rate([r[f] for r in rows]) for f in FIELDS}
    out['success_by_200']=rate([r['first_success'] is not None and r['first_success']<=200 for r in rows])
    out.update(mean_return=st.mean(r['return_'] for r in rows),
               first_success_median_conditional=st.median(successes) if successes else None,
               early_termination_count=sum(r['steps']<HORIZON for r in rows),
               policy_error_count=sum(bool(r.get('error')) for r in rows))
    return out

def paired(a,b):
    diff=[int(x)-int(y) for x,y in zip(a,b,strict=True)]
    wins=diff.count(1); losses=diff.count(-1)
    return dict(wins=wins,losses=losses,ties=diff.count(0),
                n=len(diff),delta=st.mean(diff),exact_mcnemar_p=exact_mcnemar(wins,losses))

def summary(runs,tasks,seeds,reference,draws=10000,bootstrap_seed=804581):
    rng=random.Random(bootstrap_seed)
    out={'tasks':list(tasks),'seeds':list(seeds),'reference':reference,
         'horizon':HORIZON,'bootstrap_draws':draws,'bootstrap_seed':bootstrap_seed,
         'interpretation':'Success is any-step; final-step and by-200 are auxiliary. Per-task Wilson intervals and exact paired McNemar p values are descriptive, unadjusted. Macro means weight tasks equally and bootstrap complete seed blocks across tasks to preserve shared-seed dependence; tasks and frozen policies are fixed. No inference over other tasks, policies, or development random seeds. Bootstrap may be degenerate at boundaries.',
         'methods':{},'comparisons':{}}
    for label,(manifest,rows) in runs.items():
        result={'manifest':manifest, 'per_task':{},'macro':{}}
        for t in tasks:
            result['per_task'][t]=row_stats([rows[t,s] for s in seeds])
        for f in (*FIELDS,'success_by_200'):
            if f=='success_by_200':
                value=lambda r:r['first_success'] is not None and r['first_success']<=200
            else:
                value=lambda r:r[f]
            blocks=[st.mean(value(rows[t,s]) for t in tasks) for s in seeds]
            result['macro'][f]={'rate':st.mean(blocks),'count':sum(value(rows[t,s]) for t in tasks for s in seeds),
                'n':len(tasks)*len(seeds),'seed_block_bootstrap95':bootstrap_mean_ci(blocks,rng,draws)}
        out['methods'][label]=result
    a=runs[reference][1]
    for label,(_,b) in runs.items():
        if label==reference:continue
        cmp={'per_task':{},'macro':{}}
        for t in tasks:
            cmp['per_task'][t]={f:paired([a[t,s][f] for s in seeds],[b[t,s][f] for s in seeds]) for f in FIELDS}
        for f in FIELDS:
            blocks=[st.mean(int(a[t,s][f])-int(b[t,s][f]) for t in tasks) for s in seeds]
            tuples=[cmp['per_task'][t][f] for t in tasks]
            cmp['macro'][f]={'delta':st.mean(blocks),'seed_block_bootstrap95':bootstrap_mean_ci(blocks,rng,draws),
                 'wins':sum(q['wins'] for q in tuples),'losses':sum(q['losses'] for q in tuples),'ties':sum(q['ties'] for q in tuples)}
        out['comparisons'][label]=cmp
    return out

def main(argv=None):
    from tasks import TASKS, DEV, TEST
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',action='append',required=True,help='label=/path/to/run_dir; repeat')
    p.add_argument('--reference',default='final')
    p.add_argument('--split',choices=['dev','test'],default='test')
    p.add_argument('--draws',type=int,default=10000)
    p.add_argument('--bootstrap-seed',type=int,default=804581)
    p.add_argument('--out',type=Path)
    args=p.parse_args(argv)
    if args.draws<200: p.error('--draws must be at least 200')
    seeds=TEST if args.split=='test' else DEV
    check_unique_list('expected tasks',TASKS);check_unique_list('expected seeds',seeds)
    runs={}
    for spec in args.run:
        label,sep,path=spec.partition('=')
        if not sep or not label or not path or label in runs: p.error(f'invalid or duplicate --run {spec!r}')
        runs[label]=load_run(path,TASKS,seeds,args.split)
    if args.reference not in runs:p.error('reference not in runs')
    envs={m['envpool'] for m,_ in runs.values()}
    if len(envs)!=1:p.error(f'EnvPool version mismatch: {envs}')
    platforms={m['platform'] for m,_ in runs.values()}
    if len(platforms)!=1:p.error(f'platform mismatch: {platforms}')
    out=summary(runs,TASKS,seeds,args.reference,args.draws,args.bootstrap_seed)
    if args.out:
        with args.out.open('x') as f: json.dump(out,f,indent=2,allow_nan=False);f.write('\n')
    else:print(json.dumps(out,indent=2,allow_nan=False))

if __name__=='__main__':main()
