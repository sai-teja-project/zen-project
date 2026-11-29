import json,glob,os,sys,re,collections
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='2'
from zen.simulation.audit import trace_gate
from zen.qa import production_grounding as P
O=os.path.expanduser('~/zen_experiments/cplus-pilot30-20261124/');H=os.path.expanduser('~/zen_private_prod/')
ch={c["id"]:c for b in ("pilot30","pilot30r2") for c in json.load(open(os.path.expanduser(f"~/zen_experiments/cplus-{b}-20261124/situations.json")))["chosen"]};KEPT=set(json.load(open(os.path.expanduser("~/zen_reports/pilot30/KEPT.json"))));GATE=json.load(open(os.path.expanduser("~/zen_reports/pilot30/GATE.json")))
Q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
C=[];A=[];qe=[];recv=[];rw=n=0;D=[0,0,0,0];dig=wd=0;gate={}
for f in sorted(v["file"] for k,v in GATE.items() if k in KEPT):
  r=json.load(open(f));ev=r['trace']['events'];i=r['situation_id']
  C+=[len(e['reference_text'].split()) for e in ev if e['type']=='customer_speech']
  a=[e['raw_text'].replace('<end_call/>','').strip() for e in ev if e['type']=='agent_generated'];A+=[len(x.split()) for x in a];qe+=[x.endswith('?') for x in a]
  d={}
  for e in ev:
    if e['type']=='stt_final':d.setdefault(e['source_event_id'],[]).append(e['text'])
  t=[' '.join(v) for v in d.values()];recv+=t
  for x in t:
    if re.search(r'\d',x):dig+=1
    elif re.search(r'\b(teen|chaar|char|paanch|panch|saat|aath|nau|gyarah|barah|bees|tees|pachas|hazaar|hazar|lakh|zero|two|three|four|five|six|seven|eight|nine|ten)\b',x):wd+=1
  rq=[q for q in r['requests'] if q.get('stage')=='customer_single'];rw+=sum(q['retries']>0 for q in rq);n+=len(rq)
  for q in rq:
    dr=q['draws']
    if dr.get('ack'):D[0]+=1;D[1]+=q['chosen_act']=='acknowledge'
    if dr['length']['hi']<=3:D[2]+=1
  g=trace_gate(r,None)['reasons'];gate[i]=g;tg=ch[i]['targets']
  if any(x.startswith('PX') for x in tg) or tg==['A04.S03'] : print('SPECIAL',tg,[q['intention_acted'] for q in rq if q.get('intention_acted')],dict(collections.Counter(q['chosen_act'] for q in rq)),'tool errors',[(e['error']or{}).get('code') for e in ev if e['type']=='tool_error'],'gate',g,'latin-only turns',sum(not re.search('[ऀ-ॿ]',e['reference_text']) and len(e['reference_text'].split())>2 for e in ev if e['type']=='customer_speech'))
print('traces',len(gate),'pass',sum(not g for g in gate.values()),[(k,g) for k,g in gate.items() if g]);print('missing',set(ch)-set(gate))
print('agent',len(A),[Q(A,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in A)/len(A),2),'q',round(sum(qe)/len(qe),2));print('caller',len(C),[Q(C,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in C)/len(C),2),'rewrites',rw,n,'draws',D,'digits',dig,'words',wd)
L=[json.loads(x) for x in open(H+'call_labels_v1.jsonl') if '"auto358"' in x];B=[json.loads(x) for x in open(H+'auto_sample.jsonl')]
h=[t for x in L if x['heldout'] and x['domain']=='automotive' and x['user_turns']>=4 for t in P.spoken(B[x['row']]['chat_history'])]
print(json.dumps(P.distance(h,recv)))
