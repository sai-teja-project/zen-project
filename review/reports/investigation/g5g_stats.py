import json,glob,os,re,collections,sys
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='2'
from zen.simulation.audit import trace_gate
from zen.simulation import customer_single as CS
from zen.qa import trace_conformance as TC
from zen.qa.trace_export import build as tx
from zen.simulation.situation import load,situations_dir
Q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
C=[];A=[];qe=[]
for i,f in enumerate(sorted(glob.glob(os.path.expanduser('~/zen_experiments/cplus-golden5g-20261124/calls/*/*__C__a1.json'))),1):
  r=json.load(open(f));ev=r['trace']['events'];s=load(situations_dir()/f"{r['situation_id']}.yaml");p=s.generation_intent['persona']
  c=[e['reference_text'] for e in ev if e['type']=='customer_speech'];a=[e['raw_text'].replace('<end_call/>','').strip() for e in ev if e['type']=='agent_generated']
  C+=[len(x.split()) for x in c];A+=[len(x.split()) for x in a];qe+=[x.endswith('?') for x in a]
  rq=[q for q in r['requests'] if q.get('stage')=='customer_single'];sd=s.model_dump()
  late=0
  for j,e in enumerate(ev):
    if e['type'] in('tool_result','tool_error') and j+1<len(ev) and ev[j+1]['type']=='agent_generated' and re.search(r'check कर|चेक कर|देखता हूँ|देखती हूँ|एक (मिनट|second)',ev[j+1]['raw_text']):late+=1
  g=json.load(open(os.path.expanduser(f'~/zen_reports/golden5g/H0{i}/golden.json')));W=collections.Counter(x for k in g['checkpoints'] for x in k['sub_axes'])
  k=lambda d:sum(json.loads(l).get('cost_usd') or 0 for l in open(d))
  print(f'H0{i}',r['trace']['scenario_id'],'targets',s.generation_intent.get('target_sub_axes'),'| name',p['name'],p['gender'],p['temperament'],p['speaking_style'],'| world name ok',p['name'] in r['trace']['agent_system_prompt'],'| turns',len(c)+len(a))
  print('   rewrites',sum(q['retries']>0 for q in rq),'/',len(rq),'silent-after-tool',sum(1 for j,e in enumerate(ev) if e['type']in('tool_result','tool_error') and next((y['type'] for y in ev[j+1:] if y['type'] not in('tool_call','tool_result','tool_error')),None)=='customer_speech'),'roman-only clean',sum(len(x.split())>1 and not re.search('[ऀ-ॿ]',x) for x in c),'late-check',late,'tool errors',[(e['error']or{}).get('code') for e in ev if e['type']=='tool_error'],'spouse',bool(re.search('wife|पत्नी|हस्बैंड|husband|पति\\b',' '.join(c))),'acts',dict(collections.Counter(q['chosen_act'] for q in rq)))
  print('   gate',trace_gate(r,None)['reasons'],'conf',TC.check(tx(r,sd,{'notes':[]}),[],TC.hidden_strings(sd)),'| cps',len(g['checkpoints']),'drop',[x['problems'] for x in g['dropped']],dict(W),collections.Counter(x['verdict'] for x in g['checkpoints']),'disagree',sum(z.get('agree') is False for z in g['reviews']),'of',len(g['reviews']),'| gen$',round(k(os.path.dirname(f)+'/api_ledger.jsonl'),3),'ann$',round(k(os.path.expanduser(f'~/zen_reports/golden5g/H0{i}/api_ledger.jsonl')),3))
for n,v in(('caller',C),('agent',A)):print(n,len(v),[Q(v,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in v)/len(v),2))
print('q',round(sum(qe)/len(qe),2));t=sum(json.loads(l).get('cost_usd')or 0 for f in glob.glob(os.path.expanduser('~/zen_experiments/cplus-golden5g-20261124/situations/**/api_ledger.jsonl'),recursive=True) for l in open(f));print('situations $',round(t,3))
