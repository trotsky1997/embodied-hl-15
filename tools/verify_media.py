"""Source-checkout-only verification of generated media hashes and exact replay provenance."""
from pathlib import Path
import csv, gzip, hashlib, json
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def records(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return {(r['task'],r['seed']):r for r in csv.DictReader(f)}
def main():
    media=R/'media';data=json.loads((media/'PROVENANCE.json').read_text())
    for name,info in data['assets'].items():
        f=media/name;assert f.stat().st_size==info['bytes'] and sha(f)==info['sha256'],name
    demo=json.loads((media/'demo-provenance.json').read_text())['episodes']
    O=records(R/'data/original-quality/rgb-heuristic.csv.gz')
    N=records(R/'data/latest-quality-episodes/heuristic.csv.gz')
    seed=str(json.loads((R/'quality_latest/PREREGISTERED.json').read_text())['test'][0])
    assert len(demo)==15 and len({(r['family'],r['task']) for r in demo})==15
    assert sum(r['family']=='five-workcell' for r in demo)==5
    assert sum(r['family']=='native-MetaWorld' for r in demo)==9
    assert sum(r['family']=='optional-terminal' for r in demo)==1
    term=json.loads((R/'data/basketball-terminal/demo-evidence.json').read_text())
    with gzip.open(R/'data/basketball-terminal/candidate.jsonl.gz','rt') as stream:
        tr=next(x for x in map(json.loads,stream) if x['seed']==term['seed'])
    for d in demo:
        assert d['exact_frozen_result_verified']
        if d['family']=='five-workcell':
            r=O[d['task'],d['seed']]
            assert float(r['terminal_seconds'])==d['actual_native_terminal_seconds']
            assert (r['success']=='True')==d['success']
        elif d['family']=='optional-terminal':
            assert d['task']=='Basketball' and d['seed']==str(term['seed']) and d['action_sha256']==tr['actions_sha256']
            assert d['release_action']==tr['release'] and d['terminal_open_streak']==tr['terminal_open_streak'] and d['open_final']==tr['open_final'] and d['final_success']==tr['final'] and d['success']==tr['any']
            continue
        else:
            assert d['family']=='native-MetaWorld' and d['seed']==seed
            r=N[d['task'],d['seed']]
            assert (r['any']=='True')==d['success'] and (r['last']=='True')==d['final_success']
            assert (int(r['first']) if r['first'] else None)==d['first_success_step'] and int(r['steps'])==d['native_steps']
        assert r['actions_sha256']==d['action_sha256']
    print('PASS: generated video/preview/provenance hashes and all 15 actual replay action digests against measured heldout numeric records.')
if __name__=='__main__':main()
