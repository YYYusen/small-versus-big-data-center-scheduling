from barrier import solve
from validate import dispatch
import json,sys
extra=[174,186,187,215,224,225,239,273,274]
if '--from-start' in sys.argv:extra=[]
for iteration in range(10):
 failed=set()
 for case in ['BAU','FLEX']:
  solve(case,extra)
  bad=dispatch(case)
  failed.update(bad)
 if not failed:break
 assert failed-set(extra)
 extra=sorted(failed|set(extra))
else: raise RuntimeError('Failed to find feasible solutions')
print('Both cases feasible',extra)



