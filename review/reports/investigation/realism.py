import json,glob,os,sys
sys.path.insert(0,'src')
from zen.qa import production_grounding as P
L=[json.loads(x) for x in open(os.path.expanduser('~/zen_private_prod/auto_sample.jsonl'))]
u=lambda c:P.spoken(c['chat_history'])
H=[t for c in L if P.half(c['agent_id'])=='heldout' and len(u(c))>=4 for t in u(c)];G=[t for c in L if P.half(c['agent_id'])=='generation' and len(u(c))>=4 for t in u(c)]
def syn(g):
  o=[]
  for f in glob.glob(os.path.expanduser(g)):
    ev=json.load(open(f))['trace']['events'];d={}
    for e in ev:
      if e['type']=='stt_final':d.setdefault(e['source_event_id'],[]).append(e['text'])
    o+=[' '.join(v) for v in d.values()]
  return o
S='~/zen_experiments/cplus-%s-20261124/calls/*/*__C__a1.json'
for n,t in(('generation half (real vs real)',G),('batch2',syn(S%'batch2')),('stage1-A',syn(S%'stage1-A')),('stage1-B',syn(S%'stage1-B')),('part-A golden5',syn(S%'golden5'))):print(n,json.dumps(P.distance(H,t)))

Q=lambda v,p:sorted(v)[int(p*len(v))]
for h in('generation','heldout'):
  C=[c for c in L if P.half(c['agent_id'])==h and len(u(c))>=4]
  for r in('user','assistant'):
    t=[x for c in C for x in P.spoken(c['chat_history'],r)];w=[len(x.split()) for x in t];raw=sum(m['role']==r and isinstance(m['content'],str) and bool(m['content'].strip()) for c in C for m in c['chat_history'])
    print(h,r,'calls',len(C),'turns',len(t),'of raw',raw,[Q(w,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in w)/len(w),2),'q',round(sum(x.strip().endswith('?') for x in t)/len(t),2))
