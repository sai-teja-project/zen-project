import os,sys,json,glob,collections
R=os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine');sys.path.insert(0,R+'/src');os.chdir(R)
for k,v in{'ZEN_ANCHOR_MODE':'persistent','ZEN_QUALIFY_REF':'independent','ZEN_EVAL_CONTRACTS':'2'}.items(): os.environ[k]=v
from zen.schemas.trace import Trace
from zen.evaluation import discovery as D
tot=0;c=collections.Counter()
for f in glob.glob(os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/*/*a1.json')):
  t=Trace.model_validate(json.load(open(f))['trace']);cs=D.candidates(t);sl=D.shortlist(t,cs);tot+=len(sl);bm={x['boundary_event_id']:x for x in cs}
  for x in sl:
    if x['sub_axis_id']=='A05.S04':c['short']+=1;c['structural']+='A05.S04' in bm[x['boundary_event_id']]['candidates']+bm[x['boundary_event_id']]['rollout_only']
  if 'F42CFD41__S' in f: print([b['boundary_event_id'] for b in cs if 'A05.S04' in b['candidates']])
print(tot,c)
