"""Offline numeric verification of five external workcell tasks; no external source included."""
from pathlib import Path
import csv, gzip, hashlib, json

R=Path(__file__).resolve().parents[1]
D=R/'data/original-quality'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    data=json.loads((D/'scorecard.json').read_text())
    assert data['nonpolicy_hashes_equal'] and data['reference_dependency_commit']=='e95d4ab2b841a7b1eec80c48d42be0c1657407fc'
    runs={}
    for method,info in data['raw'].items():
        path=D/(method+'.csv.gz')
        assert sha(path)==info['sha256']
        with gzip.open(path,'rt',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
        by={(x['task'],x['seed']):x for x in rows}
        assert len(rows)==len(by)==info['rows']==25000
        assert len({x['seed'] for x in rows})==25000
        assert all(len(x['actions_sha256'])==64 and x['success'] in ('True','False') for x in rows)
        assert sum(x['success']=='True' for x in rows)==info['success']
        runs[method]=by
    ref=runs['pinned-reference'];candidate=runs['rgb-heuristic']
    assert set(ref)==set(candidate)
    for task,m in data['metrics'].items():
        keys=[k for k in ref if task=='ALL' or k[0]==task]
        assert len(keys)==m['n']
        a=sum(ref[k]['success']=='True' for k in keys);b=sum(candidate[k]['success']=='True' for k in keys)
        wins=sum(ref[k]['success']=='False' and candidate[k]['success']=='True' for k in keys)
        losses=sum(ref[k]['success']=='True' and candidate[k]['success']=='False' for k in keys)
        assert (a,b,wins,losses)==(m['reference_success'],m['heuristic_success'],m['fixed'],m['regressed'])
    assert data['metrics']['ALL']['reference_success']==24985 and data['metrics']['ALL']['heuristic_success']==25000
    assert data['metrics']['ALL']['fixed']==15 and data['metrics']['ALL']['regressed']==0
    print('PASS: original five workcell tasks, 50,000 actual paired numeric rows; 24,985/25,000 pinned reference, 25,000/25,000 heuristic, 15 corrected, 0 regressions. External modified policy source not distributed.')
if __name__=='__main__':main()
