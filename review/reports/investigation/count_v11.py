import json,glob,os,collections,sys,hashlib,subprocess,shutil
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='3';os.environ['ZEN_VALIDATOR_FIX']='1'
from zen.qa.axes import registry
from zen.schemas.checkpoint import Checkpoint
from zen.schemas.trace import Trace
from zen.evaluation import end_state as ES
from zen.simulation.situation import load,situations_dir
R=registry();H=os.path.expanduser;E=H('~/zen_experiments/');h=lambda o:hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
g=json.load(open(H('~/zen_reports/pilot30/GATE.json')));k=json.load(open(H('~/zen_reports/pilot30/KEPT.json')));res=json.load(open(H('~/zen_reports/v01/RESULT.json')))
pk=lambda d,*n:next((d+'/'+x for x in n if os.path.isdir(d+'/'+x) and glob.glob(d+'/'+x+'/*__downstream.json')),None)
S=[]
for i in k:
  b=os.path.dirname(g[i]['file']);S.append(('v0',i,b,pk(b,'downstream_fix1','downstream'),'base'));j=pk(b,'downstream_judge1');S+= [('v0',i,b,j,'judge-fix')] if j else []
for b,i in res['ok']:
  d=E+f'{b}/calls/{i}__F';S.append(('v0.1',i,d,pk(d,'downstream_fix1','downstream'),'base'));j=pk(d,'downstream_judge1');S+=[('v0.1',i,d,j,'judge-fix')] if j else []
for b in('cplus-cov1-20261124','cplus-cov1r2-20261124'):
  for d in sorted(glob.glob(E+b+'/calls/*')):
    q=pk(d,'downstream_retry1','downstream')
    if q: S.append(('v1-cov1',os.path.basename(d).split('__')[0],d,q,'base'))
for d in sorted(glob.glob(E+'cplus-trig1-20261124/calls/*')):
  q=pk(d,'downstream')
  if q: S.append(('v1.1-trig',os.path.basename(d).split('__')[0],d,q,'base'))
SPOT={(x['call'],x['boundary'],x['sub_axis']):bool(x['moment'] and x['checks']) for x in json.load(open(H('~/zen_reports/spot11/RESULT.json')))}
D1=[]
for d in sorted(glob.glob(E+'cplus-*/calls/*/downstream_d1')):
  S.append(('d1',os.path.basename(os.path.dirname(d)).split('__')[0],os.path.dirname(d),d,'designed'))
items={};drop=collections.Counter();recs={}
for src,i,d,q,tag in S:
  x=json.load(open(glob.glob(q+'/*__downstream.json')[0]));gt=x['source_gate']
  if not gt.get('eligible'): drop['call not eligible '+src]+=tag=='base';continue
  f=glob.glob(d+'/*__C__a1.json')[0];r=json.load(open(f));order=[e['id'] for e in r['trace']['events']];first=None
  q0=(gt.get('segment') or {}).get('quarantine_from')
  ids=[q0] if q0 else []
  ids+=[z.split('@')[1] for z in gt.get('reasons') or [] if '@' in z]
  from zen.qa.tts_profile import check
  ids+=[e['id'] for e in r['trace']['events'] if e['type']=='agent_generated' and any(c['code'] in('tts_ascii_digits','tts_symbols','tts_markup') for c in check(e['raw_text'],'hi-IN'))]
  ids=[z for z in ids if z in order]
  if ids:first=min(order.index(z) for z in ids)
  recs.setdefault(i,(src,f))
  p=q+'/qualified_checkpoints.jsonl'
  for l in (open(p) if os.path.exists(p) else []):
    if not l.strip(): continue
    c=json.loads(l);s=c['hidden']['qualification']['sub_axis_id']
    if tag=='designed' and SPOT.get((i,c['boundary_event_id'],s)) is False: drop['spot-check failed']+=1;continue
    if tag=='designed' and s=='A07.S02' and (i,c['boundary_event_id'],s) not in SPOT: drop['A07.S02 unchecked']+=1;continue
    if tag=='judge-fix' and s not in('A01.S01','A02.S02'): drop['judge-fix dropped']+=1;continue
    if first is not None and order.index(c['boundary_event_id'])>=first: drop['prefix not clean']+=1;continue
    from zen.evaluation.scoring import origin_of
    c['hidden']['origin']=origin_of(r,c['boundary_event_id'],s)
    key=(i,c['boundary_event_id'],s)
    if key in items: drop['duplicate']+=1;continue
    items[key]=(src,tag,c)
n=collections.Counter(z[2] for z in items);cov=sorted(s for s in n if n[s]>=10);OR=collections.Counter((z[2],items[z][2]['hidden']['origin']) for z in items);print('scripted',{a:v for (a,o),v in OR.items() if o=='scripted'})
print('all items',len(items),dict(drop));print({s:n[s] for s in sorted(n)});print('covered',cov)
NC={'A02.S04':'needs native calibration','A07.S01':'no validated contract','A01.S03':'window unit not qualified','A03.S03':'window unit not qualified','A03.S06':'window unit not qualified','A10.S01':'placeholder sub-axis'}
rows=[{'sub_axis':s,'name':R[s]['name'],'items':n[s] if s in cov else 0,'status':'covered' if s in cov else 'NOT COVERED','reason':'' if s in cov else NC.get(s,f'{n[s]} qualified items, 10 needed')} for s in sorted(R)]
fz={a:b for a,b in items.items() if a[2] in cov};calls=sorted({a[0] for a in fz});cps={a:Checkpoint.model_validate(b[2]) for a,b in fz.items()}
task=[a for a,c in cps.items() if ES.is_task_item(c)];chk=[a for a in task if ES.item_expected(cps[a])];ecall={i:ES.check_call(json.load(open(recs[i][1]))['trace']['events'],ES.expected(load(situations_dir()/f'{i}.yaml')))['pass'] for i in calls}
print('frozen items',len(fz),'calls',len(calls),'task items',len(task),'with end-state definition',len(chk),'calls matching end state',sum(ecall.values()),'by source',dict(collections.Counter(b[0]+'/'+b[1] for b in fz.values())))
if '--freeze' in sys.argv:
  V=H('~/zen_reports/zenvoice_bench_v1_1/');os.makedirs(V+'items',mode=0o700);os.makedirs(V+'traces')
  with open(V+'items/qualified_checkpoints.jsonl','w') as w:
    for a in sorted(fz): w.write(json.dumps(fz[a][2],ensure_ascii=False)+'\n')
  for i in calls: shutil.copy(recs[i][1],V+'traces/')
  it=[{'call':a[0],'boundary':a[1],'sub_axis':a[2],'checkpoint_id':b[2]['checkpoint_id'],'source':b[0],'tag':b[1],'family':'SIT-'+a[0],'item_sha256':h(b[2]),'candidate_input_sha256':h(b[2]['candidate_input']),'task_item':a in task,'origin':b[2]['hidden'].get('origin','natural')} for a,b in sorted(fz.items())]
  man={'version':'manifest/4','label':"ZenVoice-Bench v1.1 (text channel; judges checked against a second AI rater (Sonnet); not human-validated)",'manifest_id':'MAN-'+h(it)[:16],'frozen':'2026-11-24','code_commit':subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip(),
   'n_items':len(it),'n_calls':len(calls),'coverage':rows,'items':it,
   'judge_check':{'type':'AI-vs-AI','second_rater':'claude-sonnet-anthropic','dev':'58/60, kappa 0.93','heldout':'60/60, kappa 1.00, opened once','caveats':['Sonnet also writes some of the judged replies','items qualified because the judge agreed with the expected answer, so agreement is optimistic','does not test whether a moment belongs to its sub-axis'],'human_validated':False,'sample_note':'sampled from the earlier pool, which includes items not frozen here'},
   'untrusted':'labels/ rows on the labelling page (12) excluded; owner states they are not theirs','scripted_items':'items whose decision answers an injected line are tagged origin=scripted; score natural and scripted separately','designed_applicability':'points a design put there and the trace shows reaching the agent are applicable by code; spot-check: 47 of 59 checked passed, the 12 that failed are excluded, A07.S02 items without a check are excluded','judge_fix_items':'A01.S01 and A02.S02 items tagged judge-fix; A05.S02 judge-fix items dropped','rules':{'clean_prefix':'no located agent error or speech-format slip before the decision','dedup':'call + boundary + sub-axis','min_items_per_sub_axis':10},
   'known_limits':['agent median 23 words (target 18-22)','agent lint 7.3% of turns (target 5%)','caller questions 10% as spoken (target 8%)','cost about Rs37 per kept call (owner accepted)','late-result and tool-timeout rates are DESIGN RATES, not production rates','calls come from three engine profiles (v0, v0.1, v1); v0 predates the realism controls','end states for stored calls are derived from outcome labels; they check actions, not every argument','served upstream of the DeepSeek caller is pinned in the request but unconfirmed','item counts are uneven across sub-axes: use the macro-average','trial variance vs judge variance not measured','caller-length target uses held-out figures, so held-out length is not an independent check'],
   'scoring':{'task_and_conversation':'separate','macro_average':True,'pass_k':3},'leaderboard':'not run',
   'files':{os.path.relpath(p,V):hashlib.sha256(open(p,'rb').read()).hexdigest() for p in sorted(glob.glob(V+'**/*',recursive=True)) if os.path.isfile(p)}}
  json.dump(man,open(V+'MANIFEST.json','w'),indent=1,ensure_ascii=False);subprocess.run(['chmod','-R','go-rwx,a-w',V]);print(man['manifest_id'])
