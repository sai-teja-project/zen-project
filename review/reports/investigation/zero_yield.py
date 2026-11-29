import json,glob,os,collections,sys
sys.path.insert(0,'src');os.environ.update(ZEN_ANCHOR_FIX='1',ZEN_DOMAIN_CONTRACTS='3',ZEN_EVAL_CONTRACTS='2',ZEN_ANCHOR_MODE='persistent',ZEN_QUALIFY_REF='independent')
from zen.schemas.trace import Trace
from zen.evaluation import discovery as D
from zen.evaluation.contracts import contracts
H=os.path.expanduser;E=H('~/zen_experiments/')
Z='A01.S02 A03.S05 A04.S01 A04.S02 A05.S06 A05.S07 A07.S02 A07.S04 A07.S06 A08.S01 A09.S01'.split()
C=contracts();g=json.load(open(H('~/zen_reports/pilot30/GATE.json')));k=json.load(open(H('~/zen_reports/pilot30/KEPT.json')));res=json.load(open(H('~/zen_reports/v01/RESULT.json')))
dirs=[os.path.dirname(g[i]['file']) for i in k]+[E+f'{b}/calls/{i}__F' for b,i in res['ok']]+sorted(glob.glob(E+'cplus-cov1*/calls/*'))
T=collections.defaultdict(collections.Counter);why=collections.defaultdict(collections.Counter);mut=collections.defaultdict(collections.Counter);n=0
for d in dirs:
  f=glob.glob(d+'/*__C__a1.json')[0];r=json.load(open(f));t=Trace.model_validate(r['trace']);seen=False
  cand=D.candidates(t);trig=collections.Counter()
  pairs={}
  for q in glob.glob(d+'/downstream*/*__downstream.json'):
    x=json.load(open(q))
    if not x['source_gate'].get('eligible'): continue
    seen=True
    for a in x['discovery'].get('assessments') or []:
      s=a.get('sub_axis_id')
      if s in Z and a.get('boundary_event_id'):
        p=pairs.setdefault((s,a['boundary_event_id']),collections.Counter());p['applicable' if a.get('applicable') else 'not_applicable']+=1;p['unmeasurable']+=a.get('applicable') is True and a.get('measurable') is False
    for a in x['discovery'].get('proposed') or []:
      s=a.get('sub_axis_id')
      if s in Z: pairs.setdefault((s,a.get('boundary_event_id')),collections.Counter())['proposed']+=1
    for a in x['discovery'].get('rejected_by_verification') or []:
      p=a.get('proposal') if isinstance(a,dict) and 'proposal' in a else a;s=(p or {}).get('sub_axis_id')
      if s in Z: T[s]['rejected: structure']+=1
    for m in x['hardened'].get('mutation_log') or []:
      if m['sub_axis'] in Z: mut[m['sub_axis']][m['status']]+=1;h=(m.get('history') or [None])[-1] or {};why[m['sub_axis']].update(f'{z}' for z in (['reference_fails'] if h.get('reference_passes') is False else [])+(['false_accept'] if h.get('false_accepts') else [])+(['false_reject'] if h.get('false_rejects') else [])+(['do_nothing_passes'] if h.get('do_nothing_fails') is False else [])) if not h.get('qualifies') else None
    q2=os.path.dirname(q)+'/qualified_checkpoints.jsonl'
    for l in (open(q2) if os.path.exists(q2) else []):
      if l.strip():
        c=json.loads(l);s=c['hidden']['qualification']['sub_axis_id']
        if s in Z: pairs.setdefault((s,c['boundary_event_id']),collections.Counter())['qualified']+=1
  if not seen: continue
  n+=1
  for s in Z:
    P=[v for (a,_),v in pairs.items() if a==s];want=set((C[s].get('shortlist') or {}).get('triggers') or [])
    has=any(set(b['triggers'])&want for b in cand);T[s]['calls with trigger']+=has;T[s]['calls assessed']+=bool(P)
    T[s]['calls applicable']+=any(v['applicable'] or v['proposed'] for v in P);T[s]['calls qualified']+=any(v['qualified'] for v in P);T[s]['points assessed']+=len(P);T[s]['points not applicable']+=sum(not(v['applicable'] or v['proposed']) for v in P);T[s]['points proposed']+=sum(bool(v['proposed']) for v in P);T[s]['points unmeasurable']+=sum(bool(v['unmeasurable']) for v in P);T[s]['points qualified']+=sum(bool(v['qualified']) for v in P)
print('calls',n)
for s in Z:print(s,dict(T[s]),'| mutation',dict(mut[s]),dict(why[s]))
