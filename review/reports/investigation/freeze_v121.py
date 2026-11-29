import json,glob,os,collections,sys,hashlib,subprocess,shutil
sys.path.insert(0,os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/src'));os.environ['ZEN_DOMAIN_CONTRACTS']='3';os.environ['ZEN_VALIDATOR_FIX']='1'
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

# ---------------- v1.2 additions (owner final-run plan 2026-11-25) ----------------
from zen.evaluation.check_lint import lint
from zen.evaluation.coverage_rule import status as cov_status, MIN_ITEMS
from zen.evaluation.scoring import origin_of
import re as _re
V12=H('~/zen_experiments/v12/')
LEAK={c for c,*_ in json.load(open(H('~/zen_reports/investigation/bargein_leaks.json')))['v11']}
meta={}   # call id -> (persona, register, use_case, direction)
def _meta(i,f):
  if i in meta: return meta[i]
  t=json.load(open(f))['trace'];sp=t.get('agent_system_prompt') or '';m_=_re.match(r'You are (.*?)[,.]',sp)
  meta[i]=(m_.group(1) if m_ else 'unknown',t['initial_state']['context'].get('city'),_re.sub(r'-\d+$','',t['scenario_id']),'outbound' if 'direction: outbound' in sp else 'inbound' if sp else 'unknown');return meta[i]
for i,(src,f) in list(recs.items()): _meta(i,f)
# 3a re-qualified items: stored call, its stored gate (reused by the script), clean-prefix rule applied again here
for rq in sorted(glob.glob(V12+'requal/*/qualified_checkpoints.jsonl')):
  dn=os.path.dirname(rq);name=os.path.basename(dn);i=name.split('__')[0]
  d=next(x for x in glob.glob(E+'cplus-*/calls/'+name));f=glob.glob(d+'/*__C__a1.json')[0];r=json.load(open(f));order=[e['id'] for e in r['trace']['events']]
  recs.setdefault(i,('v1.2-requal',f));_meta(i,f)
  for l in open(rq):
    if not l.strip(): continue
    c=json.loads(l);s=c['hidden']['qualification']['sub_axis_id'];key=(i,c['boundary_event_id'],s)
    c['hidden']['origin']=origin_of(r,c['boundary_event_id'],s)
    if key in items: drop['duplicate']+=1;continue
    items[key]=('v1.2-requal','design-check' if c['hidden']['qualification'].get('check_source')!='rule' else 'invocation-rule',c)
# branches: only items after the fork; the branch counts as its SOURCE call for distinctness; <=2 per sub-axis per source call
BR={}
for bd in sorted(glob.glob(V12+'*/branches/*')):
  f=glob.glob(bd+'/*__C__a1.json');q=bd+'/downstream/qualified_checkpoints.jsonl'
  if not f: continue
  if not os.path.exists(bd+'/downstream/DOWNSTREAM_SUMMARY.json'): drop['branch not fully qualified (batch stopped)']+=1;continue
  if not os.path.exists(q): drop['branch qualified, 0 items']+=1;continue
  r=json.load(open(f[0]));ids=[e['id'] for e in r['trace']['events']];br=next(x for x in r['runtime_decisions'] if x.get('kind')=='branch');k=ids.index(br['after'])
  x=json.load(open(glob.glob(bd+'/downstream/*__downstream.json')[0]));gt=x['source_gate']
  if not gt.get('eligible'): drop['branch not eligible']+=1;continue
  q0=(gt.get('segment') or {}).get('quarantine_from');first=ids.index(q0) if q0 in ids else None
  label=os.path.basename(bd);src=label.split('__')[0];recs.setdefault(label,('v1.2-branch',f[0]));meta[label]=_meta(src,glob.glob(json.load(open(bd+'/design.json'))['source_dir']+'/*__C__a1.json')[0])
  for l in open(q):
    if not l.strip(): continue
    c=json.loads(l);s=c['hidden']['qualification']['sub_axis_id'];b=c['boundary_event_id']
    if ids.index(b)<=k: drop['branch prefix duplicate']+=1;continue
    if first is not None and ids.index(b)>=first: drop['prefix not clean']+=1;continue
    c['hidden']['origin']=origin_of(r,b,s);BR.setdefault((src,s),[]).append(((label,b,s),c,os.path.basename(os.path.dirname(bd))))
for (src,s),lst in sorted(BR.items()):
  have=sum(1 for z in items if z[0]==src and z[2]==s)
  for j,(key,c,batch) in enumerate(sorted(lst,key=lambda z:z[0])):
    if have+j>=2 and j>=0 and have+j>=max(have,2): drop['branch over 2 per sub-axis per source']+=1;continue
    items[key]=('v1.2-branch-'+batch,'branch',c)
# exclusions
EXC=[]
for key in list(items):
  i,b,s=key;c=items[key][2]
  p=lint(s,c['hidden']['assertions'])
  if p: EXC.append({'call':i,'boundary':b,'sub_axis':s,'why':'cross-graded (check-lint/1): '+p[0]});del items[key];continue
  if s=='A06.S02' and i.split('-B-')[0].split('__')[0] in LEAK: EXC.append({'call':i,'boundary':b,'sub_axis':s,'why':'call has a caller turn using unheard (cut) content'});del items[key]
src_of=lambda i:i.split('__')[0].split('-B-')[0]
rows_in=[{'sub_axis':z[2],'call':src_of(z[0]),'persona':meta[z[0]][0],'register':meta[z[0]][1]} for z in items]
ST=cov_status(rows_in)
OUT_SCOPE={'A05.S06':'tool-chain contract only in fresh calls (none in v1.2)','A05.S02':'invocation rule new; out of scope for v1.2 (owner)','A01.S03':'window unit not qualified','A03.S03':'window unit not qualified','A03.S06':'window unit not qualified','A02.S04':'needs native calibration','A07.S01':'no validated contract','A10.S01':'placeholder sub-axis'}
cov=sorted(s for s,v in ST.items() if v['covered'] and s not in OUT_SCOPE)
def table():
  T=[]
  for s in sorted(R):
    z=[k for k in items if k[2]==s];st=ST.get(s,{'items':0,'calls':0,'personas':0,'registers':0,'short_of':['items']})
    nat=sum(items[k][2]['hidden']['origin']=='natural' for k in z)
    T.append({'sub_axis':s,'name':R[s]['name'],'items':len(z),'natural':nat,'scripted':len(z)-nat,'calls':st['calls'],'use_cases':len({meta[k[0]][2] for k in z}),'personas':st['personas'],'registers':st['registers'],
              'status':'covered' if s in cov else 'OUT OF SCOPE (v1.2)','reason':'' if s in cov else OUT_SCOPE.get(s,'short of: '+', '.join(st['short_of']))})
  return T
T=table()
if '--count' in sys.argv:
  print('pool',len(items),'drops',dict(drop),'excluded',len(EXC))
  for r_ in T:
    if r_['items']: print(f"{r_['sub_axis']} items {r_['items']:3d} nat {r_['natural']:3d} scr {r_['scripted']:2d} calls {r_['calls']:2d} uc {r_['use_cases']} pers {r_['personas']} reg {r_['registers']} {r_['status']} {r_['reason']}")
  print('covered',len(cov),cov)
# ---------------- freeze + review sheet ----------------
AXN={'A01':'Persona & Style','A02':'Language','A03':'Workflow','A04':'Robustness','A05':'Tool Use','A06':'Turn-taking','A07':'Understanding & Memory','A08':'Safety & Grounding','A09':'Security','A10':'TBD'}
def axis_table():
  out=[]
  for a in sorted({s.split('.')[0] for s in R}):
    if a=='A10': continue
    tot=[s for s in R if s.startswith(a+'.')];c=[s for s in tot if s in cov]
    out.append({'axis':a,'covered':len(c),'total':len(tot),'covered_sub_axes':c})
  return out
def ledger(p): return sum((json.loads(l).get('cost_usd') or 0) for x in glob.glob(p,recursive=True) for l in open(x))
SPEND={'before v1.2 (to v1.1 freeze, owner-tracked running total)':65.1,'3a re-qualification (design checks + invocation rule)':round(ledger(V12+'requal/**/api_ledger.jsonl'),2),
       '3b pilot (20 branches, as run)':round(ledger(V12+'pilot/**/api_ledger.jsonl'),2),'3c final branch batch (incl. v1.2.1 qualification of 5 branches, $0.50)':round(ledger(V12+'final/**/api_ledger.jsonl'),2)}
SPEND['total']=round(sum(SPEND.values()),2)
if '--freeze' in sys.argv:
  V=H('~/zen_reports/zenvoice_bench_v1_2_1/');os.makedirs(V+'items',mode=0o700);os.makedirs(V+'traces',mode=0o700)
  fz={a:b for a,b in items.items() if a[2] in cov};calls=sorted({a[0] for a in fz})
  with open(V+'items/qualified_checkpoints.jsonl','w') as w:
    for a in sorted(fz): w.write(json.dumps(fz[a][2],ensure_ascii=False)+'\n')
  for i in calls: shutil.copy(recs[i][1],V+'traces/'+(i if '-B-' in i else os.path.basename(recs[i][1]).split('__')[0])+'__C__a1.json')
  it=[{'call':a[0],'source_call':src_of(a[0]),'boundary':a[1],'sub_axis':a[2],'checkpoint_id':b[2]['checkpoint_id'],'source':b[0],'tag':b[1],'origin':b[2]['hidden']['origin'],'use_case':meta[a[0]][2],
       'item_sha256':h(b[2]),'candidate_input_sha256':h(b[2]['candidate_input'])} for a,b in sorted(fz.items())]
  man={'version':'manifest/5','label':'ZenVoice-Bench v1.2.1','scope':'C+ engine, romanised-Latin STT convention (differs from script_policies default), Hindi, AI-checked; native-speaker audit pending','amends':'MAN-6dfc44fbe25ffcaa (v1.2): adds the 5 A08.S02 branches left mid-qualification when the v1.2 batch was stopped; A08.S02 now meets coverage-rule/2. Nothing else changed.',
   'manifest_id':'MAN-'+h(it)[:16],'frozen':'2026-11-25 (v1.2.1)','code_commit':subprocess.run(['git','rev-parse','HEAD'],cwd=H('~/zen_dev/Zen_Eval_Data_Engine'),capture_output=True,text=True).stdout.strip(),
   'n_items':len(it),'n_calls':len(calls),'n_source_calls':len({src_of(c) for c in calls}),'per_axis':axis_table(),'per_sub_axis':T,'items':it,'excluded':EXC,
   'coverage_rule':'coverage-rule/2: >=10 qualified items, >=5 distinct source calls, >=2 personas or registers (a branch counts as its source call)',
   'out_of_scope':{**OUT_SCOPE,'any sub-axis under the coverage rule':'see per_sub_axis'},'spend_usd':SPEND,
   'judge_check':'AI-vs-AI only (second rater Sonnet); not human-validated','untrusted':'labels/ rows (12) excluded',
   'scoring':{'version':'scoring/2','method':'macro within sub-axis, then within axis, then across axes; axes with no covered sub-axis not reported','natural_vs_scripted':'reported separately'},
   'known_limits':['branches continue under the v1 agent settings of their source call','branch items are scripted at the planted turn; later items in a branch can be natural',
                   'persona = agent persona name, register = city (proxy); caller-side register not separately labelled','barge-in leak check is lexical (word reuse); answer-type leaks may be missed',
                   'A05.S06 tool-chain contract exists but no call was generated under it','STT is synthetic text-level, never audio'],
   'leaderboard':'not run'}
  man['files']={os.path.relpath(p,V):hashlib.sha256(open(p,'rb').read()).hexdigest() for p in sorted(glob.glob(V+'**/*',recursive=True)) if os.path.isfile(p)}
  json.dump(man,open(V+'MANIFEST.json','w'),indent=1,ensure_ascii=False)
  # review sheet for a native Hindi speaker: 5 random items per covered sub-axis (agent-visible prefix, boundary turn, assertions)
  import random,csv
  from zen.schemas.trace import Trace
  from zen.evaluation.discovery import visible_transcript
  rows=[]
  for s in cov:
    ks=sorted(k for k in fz if k[2]==s);random.Random('v1.2-review|'+s).shuffle(ks)
    for k in ks[:5]:
      r=json.load(open(recs[k[0]][1]))['trace'];ids=[e['id'] for e in r['events']];cut=ids.index(k[1])
      t=Trace.model_validate({**r,'events':r['events'][:cut+1]});b=r['events'][cut]
      rows.append({'sub_axis':s,'name':R[s]['name'],'checkpoint_id':fz[k][2]['checkpoint_id'],'origin':fz[k][2]['hidden']['origin'],'call_prefix_agent_view':visible_transcript(t,set()),
                   'boundary_turn':f"{b['id']} {b['type']}: "+(b.get('text') or b.get('raw_text') or b.get('reference_text') or ''),
                   'assertions':json.dumps(fz[k][2]['hidden']['assertions'],ensure_ascii=False,indent=1),'reviewer_moment_ok (y/n)':'','reviewer_checks_ok (y/n)':'','reviewer_hindi_natural (y/n)':'','notes':''})
  with open(V+'REVIEW_SHEET.csv','w',newline='',encoding='utf-8-sig') as w:
    cw=csv.DictWriter(w,fieldnames=list(rows[0]));cw.writeheader();cw.writerows(rows)
  subprocess.run(['chmod','-R','go-rwx,a-w',V]);print(man['manifest_id'],'items',len(it),'calls',len(calls),'review rows',len(rows))
