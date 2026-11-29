import json,glob,os,collections,sys
sys.path.insert(0,'src')
from zen.evaluation.scoring import kappa
H=os.path.expanduser;lab=sys.argv[1];O=H('~/zen_reports/labels/')
K=json.load(open(O+'KEY_DO_NOT_OPEN.json'));IT={x['id']:x for x in json.load(open(O+'page_data.json'))['items']}
L={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(lab+'/ai_labels/*.json')};V=lambda i:str((L[i].get('data') or L[i])['verdict']).upper()
logs=collections.defaultdict(list)
for f in glob.glob(H('~/zen_experiments/cplus-*/calls/*/downstream*/*__downstream.json')):
  call=f.split('/calls/')[1].split('__')[0];dn=f.split('/')[-2]
  for m in json.load(open(f))['hardened'].get('mutation_log') or []:
    h=m.get('history') or []
    if h and h[-1] and h[-1].get('qualifies') and h[-1].get('candidates'): logs[call].append((dn,m['sub_axis'],m['boundary'],h[-1]))
CP=collections.defaultdict(list)
for f in glob.glob(H('~/zen_experiments/cplus-*/calls/*/downstream*/qualified_checkpoints.jsonl')):
  for l in open(f):
    if l.strip():
      c=json.loads(l);CP[f.split('/calls/')[1].split('__')[0]].append((c['checkpoint_id'],c['boundary_event_id']))
out=[];st=collections.Counter()
for z in K:
  tl=lambda c:[f"{t.get('name')} {json.dumps(t.get('arguments'),ensure_ascii=False)}" for t in c.get('tool_calls') or []]
  want=(IT[z['id']]['reply'],tuple(IT[z['id']]['tools']));hit=None;hits=[]
  bd=next((b for (cid,b) in CP.get(z['family'],[]) if cid==z['checkpoint_id']),None)
  for dn,s,b,h in logs[z['family']]:
    if s!=z['sub_axis'] or (bd and b!=bd) or ((dn=='downstream_judge1')!=(z['source']=='judge-fix')): continue
    c=h['candidates'];r=h['rows'];k=len(r)//len(c) if len(r)%len(c)==0 else 0
    idx=[j for j,x in enumerate(c) if ((x.get('text') or ''),tuple(tl(x)))==want]
    if k and idx:
      rows=r[idx[-1]*k:(idx[-1]+1)*k];row=next((x for x in rows if x.get('sub_axis')==z['sub_axis']),rows[0])
      if row['kind']!=c[idx[-1]]['kind']: st['misaligned']+=1;continue
      ar=next((a for a in row.get('assertion_results') or [] if a.get('id')==f"A{z['assertion']}"),None)
      hits.append((row,ar,c[idx[-1]]['kind']))
  hit=hits[0] if hits else None;st['several logs']+=len(hits)>1
  if not hit: st['no match']+=1;continue
  row,ar,kind=hit;j=(ar or {}).get('verdict');sem=(ar or {}).get('method')=='semantic'
  st['shown same reply as key']+=kind==z['kind']
  out.append({**z,'shown_kind':kind,'judge_shown':j,'semantic':sem,'overall':row['got'],'expected_shown':row['expected'],'ai':V(z['id'])})
print(dict(st),'linked',len(out),'shown kinds',dict(collections.Counter(x['shown_kind'] for x in out)),'criterion verdicts',dict(collections.Counter(x['judge_shown'] for x in out)))
json.dump(out,open(O+'RELINKED.json','w'),indent=1);os.chmod(O+'RELINKED.json',0o600)
def rep(n,X,key='judge_shown'):
  X=[x for x in X if x[key] in('PASS','FAIL')];a=[x[key]=='PASS' for x in X];b=[x['ai']=='PASS' for x in X];k=kappa(a,b) if X else None
  print(n,len(X),'agree',round(sum(p==q for p,q in zip(a,b))/max(1,len(X)),3),'kappa',None if k is None else round(k,3),'judge PASS',sum(a),'AI PASS',sum(b),'J+A-',sum(p and not q for p,q in zip(a,b)),'J-A+',sum(q and not p for p,q in zip(a,b)))
for s in('dev','heldout'):
  X=[x for x in out if x['split']==s];rep(s+' criterion',X);rep(s+' criterion, excl. empty',[x for x in X if x['shown_kind']!='do_nothing']);rep(s+' overall item verdict',X,'overall')
print('dev disagreements',[(x['id'],x['sub_axis'],x['judge_shown'],x['ai'],x['shown_kind'],x['source']) for x in out if x['split']=='dev' and x['judge_shown'] in('PASS','FAIL') and x['judge_shown']!=x['ai']])
