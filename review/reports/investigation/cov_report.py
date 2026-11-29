import json,glob,os,collections,sys
sys.path.insert(0,'src')
from zen.qa.axes import registry
R=registry();E=os.path.expanduser('~/zen_experiments/');It=collections.Counter();new=collections.Counter();bad={};ok=[];pl=collections.Counter();src=collections.Counter();cost=collections.Counter()
for b in('cplus-cov1-20261124','cplus-cov1r2-20261124'):
  ch={c['id']:c for c in json.load(open(E+b+'/situations.json'))['chosen'] if c.get('id')}
  for d in sorted(glob.glob(E+b+'/calls/*')):
    i=os.path.basename(d).split('__')[0];f=glob.glob(d+('/downstream_retry1' if os.path.isdir(d+'/downstream_retry1') else '/downstream')+'/*__downstream.json')
    x=json.load(open(f[0])) if f else None
    if not x or not x['source_gate'].get('eligible'): bad[i]=(ch[i]['package'],(x or {}).get('source_gate',{}).get('reasons','no downstream'));continue
    ok.append(i)
    for t in ch[i]['targets']:pl[t]+=1
    q=d+('/downstream_retry1' if os.path.isdir(d+'/downstream_retry1') else '/downstream')+'/qualified_checkpoints.jsonl'
    for l in (open(q) if os.path.exists(q) else []):
      if l.strip():new[json.loads(l)['hidden']['qualification']['sub_axis_id']]+=1
  es=json.load(open(E+b+'/END_STATE.json'));print(b,'end state',[(k,v['end_state']['pass'],v['end_state']['source'],v['end_state']['problems']) for k,v in es.items()])
  for f in glob.glob(E+b+'/**/api_ledger.jsonl',recursive=True):
    for l in open(f):
      o=json.loads(l);m='sonnet' if 'sonnet' in o['model'] else 'deepseek' if 'deepseek' in o['model'] else 'flash';cost['situation' if o['stage']=='situation_synthesis' else 'golden' if '/golden/' in f else 'qualification' if '/downstream' in f else 'generation',m,b]+=o.get('cost_usd') or 0
print('kept',len(ok),'failed',bad);print('items',sum(new.values()),dict(new));print('planned',dict(pl))
print({str(k):round(v,3) for k,v in cost.items()})
old=collections.Counter({x['sub_axis']:x['items'] for x in json.load(open(os.path.expanduser('~/zen_reports/zenvoice_bench_v0/COVERAGE.json')))});v=json.load(open(os.path.expanduser('~/zen_reports/v01/RESULT.json')))['items']
for s,n in v.items():old[s]+=n
jf=collections.Counter()
for f in glob.glob(E+'cplus-*/calls/*/downstream_judge1/qualified_checkpoints.jsonl'):
  for l in open(f):
    if l.strip():jf[json.loads(l)['hidden']['qualification']['sub_axis_id']]+=1
NC={'A02.S04':'needs native calibration','A07.S01':'no validated contract','A01.S03':'window unit not qualified','A03.S03':'window unit not qualified','A03.S06':'window unit not qualified','A10.S01':'placeholder'}
short=0
for s in sorted(R):
  t=old[s]+jf[s]+new[s];short+=0 if s in NC else max(0,10-t);print(s,'before',old[s],'+jf',jf[s],'batch',new[s],'planned',pl[s],'total',t,NC.get(s,'' if t>=10 else f'needs {10-t}'))
print('shortfall',short,'sub-axes >=10',sum(old[s]+jf[s]+new[s]>=10 for s in R if s not in NC),'of',len(R)-len(NC))
