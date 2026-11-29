# why is each placed "unqualified checkpoint" unqualified? (no conversation text)
import json,glob,os,re,collections,yaml
R=os.path.expanduser('~/zen_reports/today/');B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
L={a:b for b,a in [(x,y) for x,y in re.findall(r'- (Call \w): (\S+) \(',open(R+'KEY.md').read())]}
S=glob.glob('/tmp/claude-1648382177/*/ceba82ff*/scratchpad/site/calls.json')[0]
lab={c['label']:c for c in json.load(open(S))}
K=collections.Counter();det={};bysid=collections.defaultdict(collections.Counter)
CT=yaml.safe_load(open(os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/registries/evaluation/opportunity_contracts.yaml')));CT=CT.get('contracts',CT)
for n,l in L.items():
  c=lab[l];fs=glob.glob(B+n+'/downstream/*downstream.json')
  if not fs: print('none',n); continue
  d=json.load(open(fs[0]));x=d['discovery'];r=json.load(open(glob.glob(B+n+'/*a1.json')[0]));ev=r['trace']['events']
  nd={};  # boundary -> next decision
  for i,e in enumerate(ev): nd[e['id']]=next((y['id'] for y in ev[i+1:] if y['type'] in('agent_generated','tool_call')),None)
  A={(nd.get(a.get('boundary_event_id')),a.get('sub_axis_id')):a for a in x.get('assessments',[])}
  SL={(nd.get(a.get('boundary_event_id')),a.get('sub_axis_id')) for a in x.get('shortlist',[])}
  P={(nd.get(a.get('boundary_event_id')),a.get('sub_axis_id')) for a in x.get('proposed',[])}
  V={(nd.get(a.get('boundary_event_id')),a.get('sub_axis_id')) for a in x.get('verified',[])}
  M={(nd.get(m['boundary']),m['sub_axis']):m['status'] for m in (d.get('hardened') or {}).get('mutation_log',[])}
  itemsids={i['axis'] for i in c['items']}
  for dec,vs in c['eval'].items():
    for v in vs:
      if v['k']=='item': continue
      k=(dec,v['a'])
      if 'boundaries' not in x: why='call stopped at gate before discovery'
      elif k in M: why='mutation:'+M[k]
      elif k in P and k not in V: why='rejected by verification'
      elif k in A and not A[k].get('applicable'): why='assessed: not applicable'
      elif k in A and not A[k].get('measurable'): why='assessed: not measurable'
      elif k in A: why='assessed ok, retracted/not proposed'
      elif k in SL: why='shortlisted, no assessment returned'
      elif v['a'] in {s for _,s in SL}: why='NEVER REVIEWED here (same sub-axis reviewed elsewhere in call)'
      elif 'unsupported' in str((CT.get(v['a']) or {}).get('status')): why='no scorer: unsupported at single response'
      else: why='NEVER REVIEWED (sub-axis not shortlisted in call)'
      K[why]+=1; bysid[v['a']][why]+=1; det.setdefault(l,[]).append((dec,v['a'],why,(A.get(k) or {}).get('applicability_reason','')if'not appl' in why else (A.get(k) or {}).get('measurability_reason','') if 'not meas' in why else ''))
print(sum(K.values()));[print(v,k) for k,v in K.most_common()]
for s in sorted(bysid): print(s,dict(bysid[s]))
print('CALL A');[print(*z) for z in det['Call A']]
json.dump(det,open('unqualified_reasons.json','w'),ensure_ascii=False)
