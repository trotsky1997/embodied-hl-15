"""Policy-only entry point; neither envpool nor the scorer are imported here.
Overrides become active only after their dev validation and explicit activation."""
from pathlib import Path
from importlib import import_module
import json
import numpy as np
from policy import Policy
class Override:
 def __init__(self,task,fn):self.task,self.fn,self.last_error=task,fn,None
 def actions(self,image):return self.fn(self.task,image)
class Guarded:
 def __init__(self,inner):self.inner=inner;self.failure=None
 @property
 def last_error(self):return self.failure or self.inner.last_error
 def actions(self,image):
  gen=self.inner.actions(image)
  try:
   while True:
    a=np.asarray(next(gen),dtype=np.float32)
    if a.shape!=(4,) or not np.isfinite(a).all() or np.any(abs(a)>1.00001):raise ValueError('invalid action')
    yield a
  except (ValueError,IndexError,KeyError,StopIteration,RuntimeError) as exc:
   self.failure=f'{type(exc).__name__}: {exc}'
   while True:yield np.zeros(4,dtype=np.float32)
def make_policy(task):
 p=Path(__file__).with_name('enabled_overrides.json')
 names=json.loads(p.read_text()) if p.exists() else {}
 return Guarded(Override(task,import_module(names[task]).actions) if task in names else Policy(task))
