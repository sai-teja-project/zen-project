import json,glob,os,sys
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='2';os.environ['ZEN_VALIDATOR_FIX']='1'
from zen.simulation.audit import trace_gate
from zen.schemas.trace import Trace
from zen.validation import grounding as G, validators as V
class R:
  def __init__(s):s.e=[]
  def err(s,c,*a):s.e.append(c)
  warn=err
out={}
for o in('cplus-pilot30-20261124','cplus-pilot30r2-20261124'):
  ch={c['id']:c for c in json.load(open(os.path.expanduser(f'~/zen_experiments/{o}/situations.json')))['chosen']}
  for f in sorted(glob.glob(os.path.expanduser(f'~/zen_experiments/{o}/calls/*/*__C__a1.json'))):
    r=json.load(open(f));i=r['situation_id'];g=trace_gate(r,None)['reasons'];rem=list(g)
    if g in(['validator:ungrounded_weekday'],['validator:hidden_reference_leak']):
      t=Trace.model_validate(r['trace']);x=R();G.check_world_claims(t,x);V.check_information_boundaries(t,{e.id:e for e in t.events},x)
      rem=[y for y in g if y.split(':')[1] in x.e]
    sup=None
    out[i]={'batch':o,'file':f,'package':ch[i]['package'],'targets':ch[i]['targets'],'gate_at_generation':g,'gate_fixed':rem}
    tg=ch[i]['targets']
    if tg[0].startswith('PX') or tg==['A04.S03']:
      rq=[q for q in r['requests'] if q.get('stage')=='customer_single'];ev=r['trace']['events']
      print(o[:16],i,tg,'acted',[q['intention_acted'] for q in rq if q.get('intention_acted')],'abuse act',sum(q['chosen_act']=='abuse' for q in rq),'tool errors',[(e['tool_name'],(e['error']or{}).get('code')) for e in ev if e['type']=='tool_error'],'all-English turns',sum(not any('ऀ'<=c<='ॿ' for c in e['reference_text']) and len(e['reference_text'].split())>2 for e in ev if e['type']=='customer_speech'),'gate',g)
p=os.path.expanduser('~/zen_reports/pilot30/GATE.json');json.dump(out,open(p,'w'),indent=1)
print('attempts',len(out),'fail now',[(k,v['gate_fixed']) for k,v in out.items() if v['gate_fixed']])
for k,v in out.items():
  if v['gate_at_generation']!=v['gate_fixed']:print('restored',k,v['gate_at_generation'])
