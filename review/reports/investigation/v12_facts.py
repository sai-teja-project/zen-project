import json,glob,os,collections,sys
sys.path.insert(0,'src')
H=os.path.expanduser
# 1b: designed points lost
L=collections.defaultdict(collections.Counter);N=0;Q=0
for d in sorted(glob.glob(H('~/zen_experiments/cplus-*/calls/*/downstream_d1'))):
  f=glob.glob(d+'/*__downstream.json')
  if not f: continue
  x=json.load(open(f[0]))
  if not x['source_gate'].get('eligible'): continue
  dec={(a['boundary_event_id'],a['sub_axis_id']):a for a in x['discovery'].get('assessments') or [] if a.get('decided_by')}
  pr={(p.get('boundary_event_id'),p.get('sub_axis_id')) for p in x['discovery'].get('proposed') or []}
  rv={}
  for p in x['discovery'].get('rejected_by_verification') or []:
    q=p.get('proposal') if isinstance(p.get('proposal'),dict) else p; rv[(q.get('boundary_event_id'),q.get('sub_axis_id'))]=str((p.get('problems') or ['?'])[0])[:60]
  mut={}
  for m in x['hardened'].get('mutation_log') or []: mut[(m['boundary'],m['sub_axis'])]=m
  qual=set()
  qf=d+'/qualified_checkpoints.jsonl'
  for l in (open(qf) if os.path.exists(qf) else []):
    if l.strip(): c=json.loads(l);qual.add((c['boundary_event_id'],c['hidden']['qualification']['sub_axis_id']))
  for k,a in dec.items():
    N+=1;z=k[1]
    if k in qual: Q+=1;L[z]['QUALIFIED']+=1;continue
    if a.get('judge_applicable') is False: r='judge rejected (not applicable)'
    elif k in rv: r='structural verification failed: '+rv[k]
    elif k in mut:
      h=(mut[k].get('history') or [{}])[-1] or {}
      bits=[b for b,c in (('reference fails',h.get('reference_passes') is False),('false accept',bool(h.get('false_accepts'))),('false reject',bool(h.get('false_rejects'))),('do-nothing passes',h.get('do_nothing_fails') is False)) if c]
      r='failed qualification: '+(', '.join(bits) or mut[k]['status'])
    elif a.get('measurable') is False: r='no check written (unmeasurable)'
    elif k not in pr: r='no check written (never proposed)'
    else: r='other'
    L[z][r]+=1
print('designed',N,'qualified',Q,'lost',N-Q)
for z in sorted(L): print(z,dict(L[z]))
# 1c: cost per stage per call
C=collections.defaultdict(float);calls=set();per=collections.defaultdict(set)
for l_ in glob.glob(H('~/zen_experiments/cplus-*/calls/*/**/api_ledger.jsonl'),recursive=True)+glob.glob(H('~/zen_experiments/cplus-*/calls/*/api_ledger.jsonl')):
  cid=l_.split('/calls/')[1].split('/')[0]
  for l in open(l_):
    o=json.loads(l);C[o.get('stage','?')]+=o.get('cost_usd') or 0;per[o.get('stage','?')].add(cid);calls.add(cid)
tot=sum(C.values());print('ledger calls',len(calls),'total $',round(tot,2))
for s,v in sorted(C.items(),key=lambda x:-x[1]): print(f'{s:30s} ${v:7.2f}  calls {len(per[s]):4d}  per-call ${v/max(1,len(per[s])):.3f}')
