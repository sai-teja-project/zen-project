import os,sys,json,glob,collections
os.environ['ZEN_QUALIFY_REF']='independent'
sys.path.insert(0,os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/src'))
from zen.evaluation import mutation as M
c=collections.Counter()
for f in glob.glob(os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/*/downstream/*downstream.json')):
  for m in (json.load(open(f)).get('hardened') or {}).get('mutation_log',[]):
    h=(m['history'] or [{}])[-1]; rows=h.get('rows')
    if not rows: continue
    fa=[r for r in rows if r['outcome']=='FALSE_ACCEPT'];fr=[r for r in rows if r['outcome']=='FALSE_REJECT']
    q=M.qualifies(h['reference_passes'],h['do_nothing_fails'],fa,fr,rows)
    c[(m['status'],q)]+=1
    if (m['status']=='verified')!=q: print(f.split('/')[-3],m['boundary'],m['sub_axis'],m['status'],'->',q,sorted({(r['kind'],r['outcome']) for r in rows if r['outcome']!='correct'}),'alts',sum(r['expected']=='PASS' and r['kind']!='reference' for r in rows))
print(c)
