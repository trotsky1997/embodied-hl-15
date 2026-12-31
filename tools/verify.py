"""Offline, stdlib-only verification of release hashes, 15 tasks and published evidence."""
from pathlib import Path
import csv,gzip,json,hashlib,math
R=Path(__file__).resolve().parents[1];D=R/'data';E=R/'envpool_suite'
def records(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 m=json.loads((E/'FROZEN.json').read_text());assert sha(E/'engine.py')==m['engine'] and sha(E/'PREREGISTERED.json')==m['preregistered']
 for name,h in m['runtime'].items():
  for f,v in h.items():assert sha(E/'runtimes'/name/f)==v,(name,f)
 a=records(D/'original-five.csv');assert len(a)==5 and sum(int(x['success']) for x in a)==24980 and sum(int(x['episodes']) for x in a)==25000
 expected={'v1-hl':(500,492),'v1-random':(500,0),'v1-noop':(500,0),'v1-initial':(500,370),'v2-v1':(1000,979),'v2-candidate':(1000,968),'v2-vision':(1000,979)}
 runs={}
 for k,(n,ok) in expected.items():
  v=gz(D/'episodes'/(k+'.csv.gz'));keys={(x['task'],x['seed']) for x in v};assert len(keys)==len(v)==n and len({x['task'] for x in v})==10
  assert all(int(x['steps'])==500 and len(x['action_sha256'])==64 for x in v) and sum(int(x['success']) for x in v)==ok
  runs[k]={(x['task'],x['seed']):x for x in v}
 assert runs['v2-v1']==runs['v2-vision'];assert set(runs['v2-v1'])==set(runs['v2-candidate'])
 by200=lambda z:sum(bool(x['first_success_step']) and int(x['first_success_step'])<=200 for x in z.values())
 assert by200(runs['v1-hl'])==1 and by200(runs['v2-v1'])==0 and by200(runs['v2-candidate'])==447
 t={v['config']:v for v in records(D/'throughput-320.csv')};b=float(t['v1-cold-serial']['median_successful_eps']);q=float(t['v2-warm-matched']['median_successful_eps'])/b;v=float(t['v1-warm-matched']['median_successful_eps'])/b
 assert 12.04<q<12.06 and 11.80<v<11.83 and all(int(x['n'])==320 and int(x['reps'])==3 for x in t.values())
 print('PASS: 15 tasks; 5,000 EnvPool episode rows; 1,000/1,000 vision-only action/score matches; four frozen actor manifests; throughput tables verified.')
if __name__=='__main__':main()
