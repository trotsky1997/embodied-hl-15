"""Verify separately frozen physical terminal-release option, paired native scoring and RGB proxy."""
from pathlib import Path
import gzip,hashlib,json,collections
R=Path(__file__).resolve().parents[1];Q=R/'basketball_terminal_suite';D=R/'data/basketball-terminal'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(p):return {x.name:sha(x) for x in sorted(p.iterdir()) if x.is_file() and x.suffix in ('.py','.json')}
def main():
 f=json.loads((Q/'FROZEN.json').read_text());pr=json.loads((Q/'PREREGISTERED.json').read_text());assert sha(Q/'PREREGISTERED.json')==f['prereg'] and sha(Q/'terminal_eval.py')==f['evaluator']
 for n,d in f['dev_evidence'].items():assert sha(Q/n)==d
 prior=h(R/'quality_suite/runtimes/v3')|h(R/'quality_latest/overlay')
 assert prior==f['actor']['reference'] and prior|h(Q/'overlay')==f['actor']['candidate']
 assert set(h(Q/'overlay'))=={'basketball_terminal.py','enabled_overrides.json'}
 ss=pr['test'];assert len(ss)==len(set(ss))==500 and not set(ss)&set(pr['dev'])
 prior_pr=json.loads((R/'quality_latest/PREREGISTERED.json').read_text());assert not set(ss)&(set(prior_pr['test'])|set(prior_pr['dev']))
 e=json.loads((Q/'EVIDENCE.json').read_text());runs={}
 for m,ent in e.items():
  p=D/f'{m}.jsonl.gz';assert sha(p)==ent['sha256']
  with gzip.open(p,'rt') as z:rr=list(map(json.loads,z))
  assert len(rr)==500 and {r['seed'] for r in rr}==set(ss) and all(r['steps']==500 and len(r['actions_sha256'])==64 and r['error'] is None for r in rr)
  meta=ent['manifest'];assert meta['split']=='test' and meta['seeds']==ss and meta['actor']==m and meta['runtime_sha']==f['actor'][m] and meta['prereg_sha']==f['prereg'] and meta['evaluator']==f['evaluator']
  for k in ('any','final','open_final'):assert sum(bool(r[k]) for r in rr)==ent['summary'][k]
  assert sum(bool(r['rgb_separation_proxy']) for r in rr)==ent['summary']['visual_separation_proxy']
  runs[m]=rr
 a,b=(runs[k] for k in ('reference','candidate'))
 assert all(x['any'] and not x['final'] for x in a)
 assert all(x['any'] and x['final'] and x['open_final'] and x['release']==489 and x['rgb_separation_proxy'] and x['rgb_gap_change_pixels']>=8 for x in b)
 assert collections.Counter(x['terminal_open_streak'] for x in b)=={4:493,5:7}
 out=json.loads((D/'scorecard.json').read_text())
 assert out['terminal_option']['final']==500 and out['reference']['final']==0
 demo=json.loads((D/'demo-evidence.json').read_text());row=next(x for x in b if x['seed']==ss[0]);assert demo['seed']==ss[0] and demo['matches_official'] and demo['action_sha256']==row['actions_sha256'] and demo['official_success_steps']==row['success_steps'] and demo['release_action']==row['release'] and demo['native_steps']==500
 print('PASS: separate Basketball terminal study, 1,000 actual full500 paired episodes; ordinary 500/500 any,0 final; timed physical open-jaw drop 500/500 any+final, 500 visual separation proxies, 4–5 observed open-success steps through step500.')
if __name__=='__main__':main()
