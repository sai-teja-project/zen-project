import json,glob,os,collections,sys
sys.path.insert(0,'src');os.environ['ZEN_ANCHOR_FIX']='1'
from zen.simulation import opportunity_design as OD
from zen.simulation.situation import load,situations_dir
from zen.evaluation.scoring import origin_of
Z='A01.S02 A03.S05 A04.S01 A04.S02 A05.S06 A05.S07 A07.S02 A07.S04 A07.S06 A08.S01 A09.S01'.split()
B={'A01.S02':1,'A03.S05':2,'A04.S01':6,'A04.S02':1,'A05.S06':0,'A05.S07':3,'A07.S02':0,'A07.S04':0,'A07.S06':2,'A08.S01':0,'A09.S01':1}
R=collections.defaultdict(collections.Counter);rej=collections.defaultdict(collections.Counter);items={};cost=collections.Counter();bad=collections.Counter()
for d in sorted(glob.glob(os.path.expanduser('~/zen_experiments/cplus-*/calls/*/downstream_d1'))):
  cd=os.path.dirname(d);f=glob.glob(d+'/*__downstream.json')
  for l in open(d+'/api_ledger.jsonl') if os.path.exists(d+'/api_ledger.jsonl') else []:
    o=json.loads(l);cost[o['stage']]+=o.get('cost_usd') or 0
  if not f: bad['crashed']+=1;continue
  x=json.load(open(f[0]))
  if not x['source_gate'].get('eligible'): bad['not eligible']+=1;continue
  bad['eligible']+=1
  r=json.load(open(glob.glob(cd+'/*__C__a1.json')[0]));s=load(situations_dir()/f"{r['situation_id']}.yaml")
  fr=collections.defaultdict(list)
  for q in glob.glob(cd+'/downstream*/*__downstream.json'): pass
  dec={(a['boundary_event_id'],a['sub_axis_id']):a for a in x['discovery'].get('assessments') or [] if a.get('decided_by')}
  for (b,z),a in dec.items():
    o='S' if origin_of(r,b,z)=='scripted' or any(t['kind']=='scripted_trigger' and t['sub_axis']==z for t in r['runtime_decisions']) else 'N'
    R[z]['designed'+o]+=1;R[z]['judge agreed']+=a.get('judge_applicable') is True;R[z]['judge refused']+=a.get('judge_applicable') is False
  pr={(p.get('boundary_event_id'),p.get('sub_axis_id')) for p in x['discovery'].get('proposed') or []}
  vf={(p.get('boundary_event_id'),p.get('sub_axis_id')) for p in x['discovery'].get('verified') or []}
  for k in dec:
    if k in pr: R[k[1]]['proposed']+=1
    if k in vf: R[k[1]]['verified']+=1
  for m in x['hardened'].get('mutation_log') or []:
    k=(m['boundary'],m['sub_axis'])
    if m['sub_axis'] in Z: rej[m['sub_axis']][('D ' if k in dec else 'U ')+m['status']]+=1
  for p in x['discovery'].get('rejected_by_verification') or []:
    q=p.get('proposal') if isinstance(p.get('proposal'),dict) else p
    if q.get('sub_axis_id') in Z: rej[q['sub_axis_id']]['struct: '+str((p.get('problems') or ['?'])[0])[:45]]+=1
  qf=d+'/qualified_checkpoints.jsonl'
  for l in (open(qf) if os.path.exists(qf) else []):
    if not l.strip(): continue
    c=json.loads(l);z=c['hidden']['qualification']['sub_axis_id']
    if z not in Z: continue
    k=(c['boundary_event_id'],z);o=origin_of(r,c['boundary_event_id'],z);items[(r['situation_id'],)+k]=(o,k in dec,c,cd);R[z]['qual '+('designed' if k in dec else 'undesigned')]+=1;R[z]['qual '+o]+=1
print(dict(bad),'cost',round(sum(cost.values()),3),{k:round(v,2) for k,v in cost.items()})
v1={}
for z in Z:print(z,'before',B[z],dict(R[z]),'|',dict(rej[z]))
# union with the earlier items
def earlier():
  out=set()
  for q in glob.glob(os.path.expanduser('~/zen_experiments/cplus-*/calls/*/downstream*/qualified_checkpoints.jsonl')):
    if not any(b in q for b in('pilot30','cplus-v01','cov1','trig1')): continue
    dn=q.split('/')[-2];
    if dn in('downstream_d1',): continue
    if dn=='downstream_judge1': continue
    for l in open(q):
      if l.strip():
        c=json.loads(l);z=c['hidden']['qualification']['sub_axis_id']
        if z in Z: out.add((q.split('/calls/')[1].split('__')[0],c['boundary_event_id'],z,'trig1' in q))
  return out
e=earlier();U={(a,b,z) for a,b,z,_ in e}|set(items)
print('union',{z:sum(k[2]==z for k in U) for z in Z});json.dump([list(k)+[v[0],v[1],v[3]] for k,v in items.items()],open(os.path.expanduser('~/zen_reports/v01/D1_ITEMS.json'),'w'))
