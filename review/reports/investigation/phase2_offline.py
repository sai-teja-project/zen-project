import os,sys,json,glob,collections,re
R=os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine');sys.path.insert(0,R+'/src');os.chdir(R)
os.environ['ZEN_DISCOVERY_VERSION']='discovery/2'
from zen.schemas.trace import Trace
from zen.evaluation import discovery as D, applicability as A
from zen.qa import funnel as F
import yaml
CT=yaml.safe_load(open('registries/evaluation/opportunity_contracts.yaml'));CT=CT.get('contracts',CT)
E=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
def run(mode,ref):
  os.environ['ZEN_ANCHOR_MODE']=mode;os.environ['ZEN_QUALIFY_REF']=ref;c=collections.Counter()
  for f in glob.glob(E+'*/*a1.json'):
    t=Trace.model_validate(json.load(open(f))['trace']);sl=D.shortlist(t)
    for x in sl: c[x['sub_axis_id']]+=1
  return c
b=run('legacy','required');n=run('persistent','independent')
print('shortlist',sum(b.values()),'->',sum(n.values()),{k:(b[k],n[k]) for k in sorted(set(b)|set(n)) if b[k]!=n[k]})
# booking call
f=glob.glob(E+'SYN-F42CFD41__S/*a1.json')[0];t=Trace.model_validate(json.load(open(f))['trace'])
for m in('legacy','persistent'):
  os.environ['ZEN_ANCHOR_MODE']=m;print(m,[(x['boundary_event_id'],x['sub_axis_id']) for x in D.shortlist(t) if x['sub_axis_id'] in('A05.S04','A07.S03')])
os.environ['ZEN_ANCHOR_MODE']='legacy';os.environ['ZEN_QUALIFY_REF']='required'
# statuses
KEY=dict((l,n) for n,l in [(x[1],x[0]) for x in re.findall(r'- (Call \w): (\S+) \(',open(os.path.expanduser('~/zen_reports/today/KEY.md')).read())])
rows=[];site=json.load(open(os.path.expanduser('~/zen_reports/site_archive/calls.json')))
for c in site:
  n=KEY[c['label']];d=json.load(open(glob.glob(E+n+'/downstream/*downstream.json')[0]));ev=json.load(open(glob.glob(E+n+'/*a1.json')[0]))['trace']['events']
  for dec,vs in c['eval'].items():
    for v in vs: rows.append((v['a'],F.status(d,ev,dec,v['a'],(CT.get(v['a'])or{}).get('status','?'))))
print(len(rows),json.dumps(F.summary(rows)))
# segment gate on stored gate stops (all runs with stored gate)
from zen.simulation.audit import segment_gate
c=collections.Counter();by=collections.Counter()
for f in glob.glob(os.path.expanduser('~/zen_experiments/**/*downstream.json'),recursive=True):
  d=json.load(open(f));g=d.get('source_gate') or {}
  if g.get('eligible') is not False: continue
  c['stopped']+=1
  for r in g['reasons']: by[re.sub(r'@E\d+','',r)]+=1
  # unlocated validator codes fail closed here (event ids not stored): lower bound
  rec=d['record']
  try: ev=json.load(open(rec))['trace']['events']
  except Exception: continue
  ag={e['id'] for e in ev if e['type'] in('agent_generated','tool_call')}
  c['recovered_lower_bound']+=segment_gate(g,[e['id'] for e in ev],{},ag)['call_eligible']
print(c,by.most_common(12))
# exemplars kept
from zen.simulation import engine as EN
for f in('agent','customer'):
  w=json.load(open(os.path.expanduser(f'~/zen_private_prod/interaction_resources/exemplars_{f}_prod_v1.json')))['windows']
  os.environ['ZEN_EXEMPLAR_DOMAIN']='any';a=len(EN.exemplar_pool(w));os.environ['ZEN_EXEMPLAR_DOMAIN']='strict';print(f,len(w),'name-filtered',a,'strict',len(EN.exemplar_pool(w)),'sources',len({x['source'] for x in EN.exemplar_pool(w)}))
