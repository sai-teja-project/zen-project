import json,glob,os,re,collections,random,html,csv,sys
E=os.path.expanduser('~/zen_experiments/');O=os.path.expanduser('~/zen_reports/stage1/');os.makedirs(O,mode=0o700,exist_ok=True)
sys.path.insert(0,os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/src'));os.chdir(os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine'));os.environ['ZEN_DOMAIN_CONTRACTS']='2'
from zen.simulation.audit import trace_gate
import hashlib
Q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))] if v else None
def dist(v): return dict(n=len(v),**{f'p{int(p*100)}':Q(v,p) for p in(.1,.25,.5,.75,.9)},le3=round(sum(x<=3 for x in v)/len(v),2) if v else None)
L=[json.loads(x) for x in open(os.path.expanduser('~/zen_private_prod/auto_sample.jsonl'))]
held=[c for c in L if int(hashlib.sha256(f"split1|{c['agent_id']}".encode()).hexdigest(),16)%2 and sum(m['role']=='user' for m in c['chat_history'])>=4]
W=lambda r:[len(m['content'].split()) for c in held for m in c['chat_history'] if m['role']==r and isinstance(m['content'],str) and m['content'].strip()]
qe=[m['content'].strip().endswith('?') for c in held for m in c['chat_history'] if m['role']=='assistant' and isinstance(m['content'],str) and m['content'].strip()]
out={'heldout':{'calls':len(held),'caller':dist(W('user')),'agent':dist(W('assistant')),'agent_q':round(sum(qe)/len(qe),2)}};pack=[]
J=lambda s:__import__('zen.simulation.engine',fromlist=['x'])._json(s)
for arm in 'AB':
  a=collections.Counter();cw=[];aw=[];qq=[];cost=[];calls=[]
  for d in sorted(glob.glob(E+f'cplus-stage1-{arm}-20261124/calls/*')):
    L2=[json.loads(x) for x in open(d+'/api_ledger.jsonl')] if os.path.exists(d+'/api_ledger.jsonl') else [];k=sum(x.get('cost_usd') or 0 for x in L2);cost.append(round(k,3))
    fs=glob.glob(d+'/*__C__a1.json')
    if not fs: a['missing']+=1;continue
    r=json.load(open(fs[0]));sid=r['situation_id'];a[r['status']]+=1
    if not (r.get('trace') or {}).get('events') or r['status']!='realised': calls.append((sid,r['status']));continue
    ev=r['trace']['events'];rq=[q for q in r['requests'] if q.get('stage')=='customer_single']
    by=collections.defaultdict(list)
    for x in r['responses']:
      if x['role']=='customer':by[x['turn']].append(x)
    rw=[v for v in by.values() if len(v)>1];a['cust_turns']+=len(rq);a['rewritten']+=sum(q['retries']>0 for q in rq)
    for v in rw:
      x,y=J(v[0]['text']),J(v[-1]['text']);a['lost_slot']+=bool(set(x.get('disclosed_slots')or[])-set(y.get('disclosed_slots')or[]));a['act_changed']+=x.get('chosen_act')!=y.get('chosen_act')
    a['agent_selfcheck_rw']+=sum('superseded_by_self_check' in x for x in r['responses']);a['agent_tts_rw']+=sum('superseded_by_tts_profile' in x for x in r['responses'])
    a['holds']+=sum(q['chosen_act']=='hold' for q in rq);a['lookup_observed']+=sum(z.get('kind')=='redundant_lookup_observed' for z in r['runtime_decisions']);a['requested_wait']+=sum(z.get('kind')=='requested_wait' for z in r['runtime_decisions'])
    for i,e in enumerate(ev):
      if e['type']=='no_input':
        dp=(e.get('annotations')or{}).get('cause')=='line_dropout';a['no_input_dropout']+=dp
        # false wait: no_input whose preceding caller speech was a hold
        a['no_input_other']+=not dp
      if e['type'] in('tool_result','tool_error'):
        y=next((y for y in ev[i+1:] if y['type'] not in('tool_call','tool_result','tool_error')),None);a['silent_after_tool']+=bool(y and y['type']=='customer_speech')
    for i,e in enumerate(ev):      # measured: a no-input event (not a dropout) while the caller was the last to speak
      if e['type']=='no_input' and (e.get('annotations')or{}).get('cause')!='line_dropout':
        z=next((y['type'] for y in reversed(ev[:i]) if y['type'] in('customer_speech','agent_generated')),None);a['false_wait']+=z=='customer_speech'
    from zen.qa import trace_conformance as TC
    from zen.qa.trace_export import build as _tx
    from zen.simulation.situation import load,situations_dir
    sd=load(situations_dir()/f'{sid}.yaml').model_dump();cf=TC.check(_tx(r,sd,{'notes':r.get('notes')}),[],TC.hidden_strings(sd))
    a['conformance_fail_calls']+=bool(cf);a['excerpt_in_payload']+='short excerpts from OTHER calls' in json.dumps(r['payloads'])
    a['policy112_in_prompt']+='112' in r['trace']['agent_system_prompt'];print(arm,sid,'conformance',cf,'gate',trace_gate(r,None)['reasons'],[n for n in r['notes'] if n.startswith('arm')][0][:12])
    c=[len((e.get('reference_text')or'').split()) for e in ev if e['type']=='customer_speech'];g=[e['raw_text'].replace('<end_call/>','').strip() for e in ev if e['type']=='agent_generated' and e.get('raw_text')]
    cw+=c;aw+=[len(x.split()) for x in g];qq+=[x.endswith('?') for x in g]
    gate=trace_gate(r,None);v=gate['reasons'];calls.append((sid,len(c)+len(g),r['ended_by'],[x for x in v],sum(e['type']=='tool_call' for e in ev),sum(e['type']=='tool_error' for e in ev),collections.Counter(f.get('type') for e in ev for f in e.get('stt_errors') or [])))
    sr=(r['validation'] or {}).get('semantic_review') or {}
    a['sem_defects']+=sum(f.get('kind')=='defect' for f in sr.get('findings') or [])
    pack.append((arm,sid,ev,r))
  out[arm]={'counts':dict(a),'caller':dist(cw),'agent':dist(aw),'agent_q':round(sum(qq)/max(1,len(qq)),2),'cost':cost,'mean_cost':round(sum(cost)/max(1,len(cost)),3),'calls':calls}
rd=random.Random(int.from_bytes(os.urandom(8),'big'));rd.shuffle(pack)
if '--pack' in sys.argv:
  if os.path.exists(O+'review/KEY') or os.path.exists(O+'KEY_DO_NOT_OPEN.csv'): sys.exit('pack exists')
  H=[];key=[]
  for n,(arm,sid,ev,r) in enumerate(pack,1):
    lab=f'R{n:02d}';key.append((lab,arm,sid));T=[]
    for e in ev:
      x=html.escape
      if e['type']=='customer_speech':T.append(f'<p class=c><b>Caller</b> {x(e.get("reference_text") or "")}</p>')
      elif e['type']=='stt_final':T.append(f'<p class=n>agent received: {x(e["text"] or "")}</p>')
      elif e['type']=='agent_generated':T.append(f'<p class=a><b>Agent</b> {x((e.get("raw_text") or "").replace("<end_call/>","[ends call]"))}</p>')
      elif e['type']=='tts_interrupted':T.append(f'<p class=n>cut off; caller heard: {x(e.get("delivered_text") or "")}</p>')
      elif e['type']=='tool_call':T.append(f'<p class=n>tool {x(e["tool_name"])} {x(json.dumps(e["arguments"],ensure_ascii=False))}</p>')
      elif e['type'] in('tool_result','tool_error'):T.append(f'<p class=n>→ {x(json.dumps(e.get("result") if e.get("result") is not None else e.get("error"),ensure_ascii=False))}</p>')
      elif e['type']=='no_input':T.append(f'<p class=n>[no input, {e.get("duration_ms")} ms]</p>')
    sysp=r['trace']['agent_system_prompt'].split('## How to speak')[0]
    H.append(f'<section id={lab}><h2>{lab}</h2><details><summary>Business rules the agent had</summary><pre>{html.escape(sysp)}</pre></details>{"".join(T)}</section>')
  DIM=['customer_plausibility','agent_naturalness','progression','recovery','business_correctness']
  open(O+'REVIEW_PACK.html','w').write('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Blind review pack</title><style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui;max-width:52rem;margin:auto;padding:16px}.c{border-left:3px solid #888;padding-left:8px}.a{border-left:3px solid #3a7;padding-left:8px}.n{font:13px monospace;opacity:.75;overflow-wrap:anywhere}pre{white-space:pre-wrap}</style><h1>Blind review pack</h1><p>'+' · '.join(f'<a href="#{k[0]}">{k[0]}</a>' for k in key)+'</p>'+''.join(H))
  with open(O+'RATING_SHEET.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['call']+[d+'_1to5' for d in DIM]+['comments']);[w.writerow([k[0]]+['']*6) for k in key]
  with open(O+'KEY_DO_NOT_OPEN.csv','w',newline='') as f: w=csv.writer(f);w.writerow(['call','arm','situation']);w.writerows(key)
  for f in os.listdir(O): os.chmod(O+f,0o600)
  s=open(O+'REVIEW_PACK.html').read();print('pack',len(key),'leak',[x for x in('ZEN_','SYN-','stage1','integrity','short excerpts') if x in s])
for k,v in out.items(): print(k,json.dumps(v,ensure_ascii=False,default=str))
json.dump(out,open(O+'RESULTS.json','w'),ensure_ascii=False,default=str,indent=1)
