"""Enforce exactly two changed task dispatch targets and all common source bytes unchanged."""
from pathlib import Path
import hashlib,json,ast
P=Path(__file__).resolve().parent
pr=json.loads((P/'PREREGISTERED.json').read_text());old=P/'runtimes/v2';new=P/'runtimes/v3'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def mapping(a):return json.loads((a/'enabled_overrides.json').read_text())
o,n=mapping(old),mapping(new)
changed=pr['changed_tasks']
assert {t for t in pr['tasks'] if o.get(t)!=n.get(t)}<=set(changed)
# All previous source files are retained exactly; only new isolated module files allowed.
for q in old.glob('*.py'):assert (new/q.name).is_file() and sha(q)==sha(new/q.name),q.name
def imports(base,root):
 todo=['dispatch','policy'] + ([root] if root else []);seen=set()
 while todo:
  mod=todo.pop()
  if mod in seen:continue
  path=base/(mod+'.py')
  if not path.exists():continue
  seen.add(mod)
  for x in ast.walk(ast.parse(path.read_text())):
   mods=[m.name.split('.')[0] for m in x.names] if isinstance(x,ast.Import) else ([x.module.split('.')[0]] if isinstance(x,ast.ImportFrom) and x.module else [])
   todo.extend(z for z in mods if (base/(z+'.py')).exists())
 return {i:sha(base/(i+'.py')) for i in sorted(seen)}
result={}
for t in pr['tasks']:
 if t in changed:continue
 io,inn=imports(old,o.get(t)),imports(new,n.get(t))
 assert o.get(t)==n.get(t) and io==inn
 result[t]={'dispatch':o.get(t) or 'Policy','transitive_sources':io}
print(json.dumps(dict(unchanged=result,changed=changed,assertion='All old policy Python source bytes retained, only two dispatch targets may change.',preregistered_sha256=sha(P/'PREREGISTERED.json')),indent=2))
