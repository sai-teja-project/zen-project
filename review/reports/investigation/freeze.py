import json,glob,os,collections,sys,hashlib,subprocess,shutil
sys.path.insert(0,'src')
from zen.qa.axes import registry
R=registry();RP=os.path.expanduser('~/zen_reports/pilot30/');g=json.load(open(RP+'GATE.json'));k29=sorted(json.load(open(RP+'KEPT_pre_fullgate_29.json')));lab={i:f'P{n:02d}' for n,i in enumerate(k29,1)}
H=lambda o:hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
D={};rej={}
for i in k29:
  b=os.path.dirname(g[i]['file']);d=b+('/downstream_fix1' if os.path.isdir(b+'/downstream_fix1') else '/downstream')
  x=json.load(open(glob.glob(d+'/*__downstream.json')[0]));s=json.load(open(d+'/DOWNSTREAM_SUMMARY.json'));s=s[0] if isinstance(s,list) else s
  if x['source_gate']['eligible']:D[i]=(d,s,x)
  else:rej[i]=x['source_gate']['reasons']
kept=sorted(D);json.dump(kept,open(RP+'KEPT.json','w'))
print('kept',len(kept),'rejected',rej)
QC=collections.defaultdict(set);GC=collections.defaultdict(set);IT=collections.Counter();items=[];calls=[];gc=0
for i in kept:
  d,s,x=D[i];r=json.load(open(g[i]['file']))
  for l in open(d+'/qualified_checkpoints.jsonl'):
    if not l.strip():continue
    c=json.loads(l);q=c['hidden']['qualification'];sa=q.get('sub_axis_id');IT[sa]+=1;QC[sa].add(i)
    items.append({'checkpoint_id':c['checkpoint_id'],'sub_axis':sa,'boundary':c['boundary_event_id'],'situation':i,'trace_id':c['parent_trace_id'],'trace_sha256':H(r['trace']),'candidate_input_sha256':H(c['candidate_input']),'item_sha256':H(c),'scoring_version':q.get('scoring_version'),'contract_sha256':q.get('contract_sha256')})
  gg=json.load(open(RP+lab[i]+'/golden.json'));gc+=len(gg['checkpoints'])
  for c in gg['checkpoints']:
    for z in c['sub_axes']:GC[z].add(i)
  calls.append({'situation':i,'golden_label':lab[i],'package':g[i]['package'],'planned_targets':g[i]['targets'],'record_sha256':hashlib.sha256(open(g[i]['file'],'rb').read()).hexdigest(),'qualified_items':s['qualified'],'restored_by_validator_fix':i in('SYN-91E392F1','SYN-A5F5C6D5')})
rows=[{'sub_axis':z,'name':R[z]['name'],'planned_calls':sum(z in g[i]['targets'] for i in kept),'witnessed_calls':len(QC[z]),'items':IT[z],'golden_calls_experimental':len(GC[z]),'status':'covered' if QC[z] else 'NOT COVERED'} for z in sorted(R)]
print('items',len(items),'golden cps',gc,'covered',sum(x['status']=='covered' for x in rows),'of',len(rows),'calls with items',sum(c['qualified_items']>0 for c in calls))
for x in rows:print(x['sub_axis'],x['planned_calls'],x['witnessed_calls'],x['items'],x['golden_calls_experimental'],x['status'] if x['items']==0 else '')
tot=collections.Counter()
def add(f,grp=None):
  for l in open(f):
    o=json.loads(l);m=str(o.get('model') or o.get('model_requested') or '');m='sonnet' if 'sonnet' in m else 'flash';s=o.get('stage')
    tot[(grp or ('situation' if s=='situation_synthesis' else 'generation' if s in('agent_turn','customer_single','agent_view_verification','logic_review') and '/downstream' not in f else 'qualification'),m)]+=o.get('cost_usd') or 0
for b in('cplus-pilot30-20261124','cplus-pilot30r2-20261124'):
  for f in glob.glob(os.path.expanduser(f'~/zen_experiments/{b}/**/api_ledger.jsonl'),recursive=True):add(f)
for f in glob.glob(RP+'P*/api_ledger.jsonl'):add(f,'golden')
n=len(kept);T=sum(tot.values());print({f'{a}/{b}':round(v,3) for (a,b),v in tot.items()},'total',round(T,3))
for a in('situation','generation','qualification','golden'):
  v=sum(x for (p,_),x in tot.items() if p==a)/n;print(f'{a} ${v:.4f} Rs{v*88:.2f}')
print(f'per kept ${T/n:.4f} Rs{T/n*88:.2f}')
gs=sum(x for (p,_),x in tot.items() if p=='golden');fl=sum(x for (_,m),x in tot.items() if m=='flash');gf=tot[('golden','flash')]
for nm,v in(('golden batch 50%',T-gs/2),('flash x2',T+fl),('both',T+fl-(gs+gf)/2)):print(nm,f'${v/n:.4f} Rs{v/n*88:.2f}')
V=os.path.expanduser('~/zen_reports/zenvoice_bench_v0/')
if '--freeze' in sys.argv:
  os.makedirs(V+'items',mode=0o700,exist_ok=False);os.makedirs(V+'traces');os.makedirs(V+'golden_experimental')
  with open(V+'items/qualified_checkpoints.jsonl','w') as w:
    for i in kept:w.writelines(l for l in open(D[i][0]+'/qualified_checkpoints.jsonl') if l.strip())
  for i in kept:
    shutil.copy(g[i]['file'],V+'traces/');os.makedirs(V+'golden_experimental/'+lab[i]);[shutil.copy(RP+lab[i]+'/'+x,V+'golden_experimental/'+lab[i]) for x in('golden.md','golden.json','trace.md')]
  items.sort(key=lambda x:x['checkpoint_id'])
  man={'version':'manifest/3','label':'ZenVoice-Bench v0 (preview, text channel, AI-reviewed, accepted by owner; not human-validated)','manifest_id':'MAN-'+H([items,calls])[:16],'frozen':'2026-11-24','code_commit':subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip(),
   'review':{'gate_calls':'H01-H05 (grounded set, not the pilot calls)','rater':'claude-ai-not-human','human_validated':False,'pilot_calls_individually_rated':False},
   'n_calls':n,'n_items':len(items),'attempts':33,'excluded':{**rej,'SYN-E4A2B546':g['SYN-E4A2B546']['gate_fixed'],'SYN-B6D12084':g['SYN-B6D12084']['gate_fixed'],'SYN-220E21AD':['replaced by regenerated call (amendment 1)'],'SYN-24C70BC3':['replaced by regenerated call (amendment 1)']},
   'calls':calls,'items':items,'coverage':rows,'leaderboard':'not run (owner stop)','known_limits':['language switch and social engineering not covered','golden layer is experimental (77% of 64 reference checkpoints) and not used for scoring or coverage','family split not computed'],
   'files':{os.path.relpath(p,V):hashlib.sha256(open(p,'rb').read()).hexdigest() for p in sorted(glob.glob(V+'**/*',recursive=True)) if os.path.isfile(p)}}
  json.dump(man,open(V+'MANIFEST.json','w'),indent=1,ensure_ascii=False);json.dump(rows,open(V+'COVERAGE.json','w'),indent=1);print(man['manifest_id'])
  subprocess.run(['chmod','-R','go-rwx,a-w',V])
