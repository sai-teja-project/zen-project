"""120 judged replies for human labels (one reply per qualified item), stratified by axis, split by call family into 60 dev / 60 held-out. The page file
carries no verdict, expected label, reply kind, split or judge-fix tag."""
import json,glob,os,random,collections,sys
sys.path.insert(0,'src')
from zen.qa.axes import registry
from zen.schemas.trace import Trace
from zen.schemas.checkpoint import Checkpoint
R=registry();rng=random.Random('label120|1');H=os.path.expanduser
g=json.load(open(H('~/zen_reports/pilot30/GATE.json')));k=json.load(open(H('~/zen_reports/pilot30/KEPT.json')));res=json.load(open(H('~/zen_reports/v01/RESULT.json')))
P=[]
for i in k:
  b=os.path.dirname(g[i]['file']);P.append((b+('/downstream_fix1' if os.path.isdir(b+'/downstream_fix1') else '/downstream'),'v0',i))
for b,i in res['ok']:
  d=H(f'~/zen_experiments/{b}/calls/{i}__F/');P.append((d+('downstream_fix1' if os.path.isdir(d+'downstream_fix1') else 'downstream'),'v0.1',i))
P+=[(d,'judge-fix',os.path.basename(os.path.dirname(d)).split('__')[0]) for d in sorted(glob.glob(H('~/zen_experiments/cplus-*/calls/*/downstream_judge1')))]
pool=collections.defaultdict(list);skip=collections.Counter()
for d,src,i in P:
  fs=glob.glob(d+'/*__downstream.json');q=d+'/qualified_checkpoints.jsonl'
  if not fs or not os.path.exists(q): continue
  log=json.load(open(fs[0]))['hardened']['mutation_log']
  for l in open(q):
    if not l.strip(): continue
    cp=json.loads(l);z=cp['hidden']['qualification'];s=z['sub_axis_id']
    if src!='judge-fix' or True:
      m=[x for x in log if x['boundary']==cp['boundary_event_id'] and x['sub_axis']==s and x['history'] and x['history'][-1].get('qualifies')]
      if not m: skip['no log']+=1;continue
      last=m[-1]['history'][-1];sem=[(n,a) for n,a in enumerate(cp['hidden']['assertions'],1) if a['type']=='semantic']
      if not sem: skip['no judge criterion']+=1;continue
      opts=[]
      C_=last['candidates'];kk=len(last['rows'])//len(C_) if len(last['rows'])%len(C_)==0 else 0
      if not kk: skip['rows not aligned']+=1;continue
      for j,r in enumerate(last['rows']):
        cd=C_[j//kk]
        if r['kind']=='do_nothing' or r['kind']!=cd['kind'] or r['expected']!=cd['expected'] or r.get('sub_axis')!=s: continue
        for n,a in sem:
          ar=next((x for x in r.get('assertion_results') or [] if x.get('id')==f'A{n}' and x.get('verdict') in('PASS','FAIL') and x.get('method')=='semantic'),None)
          if ar: opts.append((ar['verdict'],r,cd,a,n))
      if not opts: skip['no judged reply']+=1;continue
      pool[s[:3]].append({'src':src,'call':i,'cp':cp,'sub':s,'opts':opts})
print('items with a judged reply',{a:len(v) for a,v in sorted(pool.items())},dict(skip))
# equal shares per axis, as far as each axis has items; round-robin over sub-axes inside an axis
want=120;quota={a:0 for a in pool};
while sum(quota.values())<min(want,sum(map(len,pool.values()))):
  for a in sorted(pool,key=lambda a:quota[a]):
    if quota[a]<len(pool[a]): quota[a]+=1
    if sum(quota.values())>=want: break
pick=[]
for a,n in quota.items():
  by=collections.defaultdict(list)
  for x in pool[a]: by[x['sub']].append(x)
  for v in by.values(): rng.shuffle(v)
  while n:
    for s in sorted(by):
      if by[s] and n: pick.append(by[s].pop());n-=1
rng.shuffle(pick);out=[];key=[];cnt=collections.Counter()
for n,x in enumerate(pick,1):
  w='PASS' if cnt['PASS']<=cnt['FAIL'] else 'FAIL';o=[z for z in x['opts'] if z[0]==w] or x['opts'];v,row,cand,a,an=rng.choice(o);cnt[v]+=1
  cp=x['cp'];ci=cp['candidate_input'];ctx=[]
  for m in ci['messages'][-10:]:
    ctx.append({'who':m['role'],'text':m.get('content') or '','tools':[f"{t.get('name')} {json.dumps(t.get('arguments'),ensure_ascii=False)}" for t in m.get('tool_calls') or []]})
  out.append({'id':f'M{n:03d}','sub':x['sub'],'name':R[x['sub']]['name'],'call':x['call'],'context':ctx,'criterion':a['params'].get('criterion',''),'pass_if':a['params'].get('pass',''),'fail_if':a['params'].get('fail',''),
              'reply':cand.get('text') or '','tools':[f"{t.get('name')} {json.dumps(t.get('arguments'),ensure_ascii=False)}" for t in cand.get('tool_calls') or []]})
  key.append({'id':f'M{n:03d}','sub_axis':x['sub'],'axis':x['sub'][:3],'family':x['call'],'source':x['src'],'judge':v,'kind':row['kind'],'expected':row['expected'],'assertion':an,'checkpoint_id':cp['checkpoint_id']})
# split whole families; balance 60/60 per axis greedily
fam=collections.defaultdict(list)
for z in key: fam[z['family']].append(z)
best=None
for t in range(4000):
  r2=random.Random(t);F=list(fam);r2.shuffle(F);A=[];
  for f in F:
    if len(A)+len(fam[f])<=60: A+=fam[f]
  ca=collections.Counter(z['axis'] for z in A);ct=collections.Counter(z['axis'] for z in key);c=abs(len(A)-60)*10+sum(abs(ca[a]-ct[a]/2) for a in ct)
  if best is None or c<best[0]: best=(c,{z['id'] for z in A})
old={z['family']:z['split'] for z in json.load(open(H('~/zen_reports/labels/KEY_DO_NOT_OPEN.json')))}
for z in key: z['split']=old.get(z['family'],'dev')      # same family split as the first sample
sysd={x['call']:x['cp']['candidate_input']['system_prompt'] for x in pick}
O=H('~/zen_reports/labels/');json.dump({'items':out,'rules':sysd},open(O+'page_data_v2.json','w'),ensure_ascii=False);json.dump(key,open(O+'KEY_V2_DO_NOT_OPEN.json','w'),indent=1);[os.chmod(O+f,0o600) for f in os.listdir(O)]
print(len(out),'axes',dict(collections.Counter(z['axis'] for z in key)),'sub-axes',len({z['sub_axis'] for z in key}),'src',dict(collections.Counter(z['source'] for z in key)),'judge',dict(cnt),'split',dict(collections.Counter(z['split'] for z in key)),'kinds',dict(collections.Counter(z['kind'] for z in key)),'agree expected',sum((z['judge']==z['expected']) for z in key))
print({a:(sum(z['axis']==a and z['split']=='dev' for z in key),sum(z['axis']==a and z['split']!='dev' for z in key)) for a in quota},os.path.getsize(O+'page_data_v2.json'),len(sysd))
