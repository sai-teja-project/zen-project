import json,glob,os,re,collections,difflib
E=os.path.expanduser('~/zen_experiments/')
def stats(f):
  r=json.load(open(f));ev=(r.get('trace') or {}).get('events') or [];rq=[q for q in r['requests'] if q.get('stage')=='customer_single']
  if not ev: return dict(status=r['status'],cust_turns=len(rq),retry=sum(q['retries']>0 for q in rq),acts=collections.Counter(q['chosen_act'] for q in rq).most_common(5),ended=r.get('ended_by'))
  c=[e for e in ev if e['type']=='customer_speech'];a=[e for e in ev if e['type']=='agent_generated' and e.get('raw_text')]
  w=sorted(len((e.get('reference_text') or '').split()) for e in c);aw=sorted(len(e['raw_text'].split()) for e in a)
  q=0;stag=best=0
  for e in ev:
    pass
  sh=lambda t:set(t.split()); rep=sum(any(len(sh(a[i]['raw_text'])&sh(x['raw_text']))/max(1,len(sh(a[i]['raw_text'])|sh(x['raw_text'])))>.45 for x in a[:i]) for i in range(len(a)))
  tc=[(e['tool_name']) for e in ev if e['type']=='tool_call'];er=sum(e['type']=='tool_error' for e in ev)
  return dict(status=r['status'],turns=len(c)+len(a),cust=len(c),agent=len(a),cust_med=w[len(w)//2],cust_le3=round(sum(x<=3 for x in w)/len(w),2),cust_max=w[-1],agent_med=aw[len(aw)//2],retry=sum(x['retries']>0 for x in rq),rq=len(rq),no_input=sum(e['type']=='no_input' for e in ev),tools=tc,errors=er,agent_near_repeat=rep,ended=r['ended_by'],val=(r['validation'] or {}).get('errors'),acts=collections.Counter(x['chosen_act'] for x in rq).most_common(5),soft=collections.Counter(re.sub(r'\d+|\[.*?\]','#',z)[:30] for x in rq for z in x['soft_off_target'] or []))
for d in ('cplus-batch2-20261124','cplus-guard-rsa-20261124'):
  for f in sorted(glob.glob(E+d+'/calls/SYN-EB9F4C0B*/*a1.json')): print(d,f.split('/')[-2],stats(f))
  for n in ('F','S'):
    p=E+d+f'/calls/SYN-EB9F4C0B__{n}/api_ledger.jsonl'
    L=[json.loads(x) for x in open(p)];print(' cost',n,round(sum(x.get('cost_usd') or 0 for x in L),3),collections.Counter(x['stage'] for x in L))
