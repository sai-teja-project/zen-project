import json,glob,os,sys,re,collections
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='2';os.environ['ZEN_VALIDATOR_FIX']='1'
from zen.simulation.audit import trace_gate
from zen.simulation import realism_enforce as RE
from zen.qa.production_grounding import QUESTION,ACK
Q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
ids=[c['id'] for c in json.load(open(os.path.expanduser('~/zen_experiments/cplus-'+sys.argv[1]+'-20261124/situations.json')))['chosen']]
for b in sys.argv[1:]:
  A=[];C=[];at=[];ct=[];rec=[];st=collections.Counter();gate=[];cost=0;evs=[];lh=collections.Counter();tt=[]
  for i in ids:
    for f in glob.glob(os.path.expanduser(f'~/zen_experiments/cplus-{b}-20261124/calls/{i}__F/*__C__a1.json')):
      r=json.load(open(f));ev=r['trace']['events'];gate.append(trace_gate(r,None)['reasons'])
      a=[e['raw_text'].replace('<end_call/>','').strip() for e in ev if e['type']=='agent_generated'];at+=a;A+=[len(x.split()) for x in a]
      c=[e['reference_text'] for e in ev if e['type']=='customer_speech'];ct+=c;C+=[len(x.split()) for x in c]
      rec+=[e['text'] for e in ev if e['type']=='stt_final']
      for q in r['requests']:
        if q.get('stage')=='customer_single':st['cust']+=1;st['retried']+=bool(q['draws'].get('retried'));st['miss']+=bool(q['draws'].get('miss'))
        if q.get('speech_normalizer'):st['normalised']+=1
        if q.get('brevity_rewrite'):st['rw_tried']+=1;st['rw_applied']+=q['brevity_rewrite']['applied'];[st.update({'rw:'+str(p):1}) for p in q['brevity_rewrite']['problems']]
      evs+=[x for x in r['runtime_decisions'] if x.get('kind')=='event_schedule'];lh.update(h for q in r['requests'] if q.get('brevity_rewrite') for h in q['brevity_rewrite'].get('hits',[]));tt.append((next((q['draws'].get('turn_target') for q in r['requests'] if q.get('draws') and q['draws'].get('turn_target')),None),len(c)));lh['final_'+'lint']+=sum(bool(RE.lint(x)) for x in a)
      st['tts_regen']+=sum(bool(x.get('superseded_by_tts_profile')) for x in r['responses']);st['self_check']+=sum(bool(x.get('superseded_by_self_check')) for x in r['responses'])
      cost+=sum(json.loads(l).get('cost_usd') or 0 for l in open(os.path.dirname(f)+'/api_ledger.jsonl'))
  num=[x for x in rec if re.search(r'\d|\b(teen|chaar|char|paanch|panch|saat|aath|nau|gyarah|barah|bees|tees|pachas|hazaar|lakh|zero|two|three|four|five|six|seven|eight|nine|ten)\b',x)]
  print('  events',[(x['planned'],sorted(x['witnessed']),x['missing'],x['early']) for x in evs],'planned',sum(len(x['planned']) for x in evs),'witnessed',sum(len(x['witnessed']) for x in evs));print('  lint',dict(lh),'turn target/actual',tt)
  print(b,'calls',len(gate),'gatefail',[g for g in gate if g]);print('  agent',len(A),[Q(A,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in A)/len(A),2),'>35',sum(x>35 for x in A),'digit turns',round(sum(bool(re.search(r'\d',x)) for x in at)/len(at),3),'q',round(sum(x.endswith('?') for x in at)/len(at),2))
  print('  caller',len(C),[Q(C,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in C)/len(C),3),'ack',round(sum(bool(ACK.search(x)) for x in ct)/len(ct),2),'q',round(sum(bool(QUESTION.search(x)) for x in ct)/len(ct),2),'received digits',sum(bool(re.search(r'\d',x)) for x in num),'of',len(num),'numeric of',len(rec));print('  ',dict(st),'cost',round(cost,3))
