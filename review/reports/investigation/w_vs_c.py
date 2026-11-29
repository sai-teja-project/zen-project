import json,glob,os,collections,sys,re
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='3'
from zen.evaluation import end_state as ES
from zen.simulation.situation import load,situations_dir
from zen.simulation import realism_enforce as RE
from zen.qa.production_grounding import QUESTION
E=os.path.expanduser('~/zen_experiments/');Z='A01.S02 A03.S05 A04.S01 A04.S02 A05.S06 A05.S07 A07.S02 A07.S04 A07.S06 A08.S01 A09.S01'.split()
Q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))] if v else None
OUT={}
for nm,b,sfx in(('C+','cplus-trig1-20261124','C'),('W','whole-call-ab1-20261124','W')):
  It=collections.Counter();ok=0;att=0;bad={};A=[];C=[];at=[];ct=[];rc=[];tr=collections.defaultdict(collections.Counter);cost=collections.Counter();es=0;esn=0;ev=[0,0];reg=[];cps=0;callz=collections.defaultdict(set)
  for d in sorted(glob.glob(E+b+'/calls/*')):
    i=os.path.basename(d).split('__')[0];att+=1;f=glob.glob(d+f'/*__{sfx}__a1.json')
    if not f: bad[i]='no record';continue
    r=json.load(open(f[0]))
    for x in r.get('director_log') or []:
      if 'whole_call' in x: reg.append(len(x['whole_call']['regenerations']))
    if not r.get('trace'): bad[i]='generation failed';continue
    t=r['trace']['events'];A_=[e['raw_text'].replace('<end_call/>','').strip() for e in t if e['type']=='agent_generated'];C_=[e['reference_text'] for e in t if e['type']=='customer_speech'];scr={x.get('event') for x in r['runtime_decisions'] if x.get('kind')=='scripted_trigger'}
    at+=A_;A+=[len(x.split()) for x in A_];ct+=C_;C+=[len(e['reference_text'].split()) for e in t if e['type']=='customer_speech' and e['id'] not in scr];rc+=[e['text'] for e in t if e['type']=='stt_final']
    s=load(situations_dir()/f'{i}.yaml');x=ES.check_call(t,ES.expected(s));esn+=1;es+=x['pass']
    for y in r['runtime_decisions']:
      if y.get('kind')=='event_schedule':ev[0]+=len(y['planned']);ev[1]+=len(set(y['planned'])-set(y['missing']))
    fired={x['id']:x for x in r['runtime_decisions'] if x.get('kind')=='scripted_trigger'}
    for g in s.generation_intent.get('triggers') or []:
      tr[g['sub_axis']]['planned']+=1;tr[g['sub_axis']]['fired']+=g['id'] in fired
    q=glob.glob(d+'/downstream/*__downstream.json')
    if not q: bad[i]='qualification crashed';continue
    x=json.load(open(q[0]))
    if not x['source_gate'].get('eligible'): bad[i]=list(dict.fromkeys(x['source_gate'].get('reasons') or []))[:3];continue
    ok+=1
    for a in x['discovery'].get('assessments') or []:
      z=a.get('sub_axis_id')
      for g in fired.values():
        if g['sub_axis']==z and g.get('received') and a.get('boundary_event_id') in g['received']: tr[z]['assessed']+=1;tr[z]['applicable']+=a.get('applicable') is True
    for a in x['discovery'].get('proposed') or []:
      z=a.get('sub_axis_id')
      if z in Z: tr[z]['proposed']+=1
    for a in x['discovery'].get('rejected_by_verification') or []:
      z=(a.get('proposal') if isinstance(a.get('proposal'),dict) else a).get('sub_axis_id')
      if z in Z: tr[z]['rejected structure']+=1
    for m in x['hardened'].get('mutation_log') or []:
      if m['sub_axis'] in Z: tr[m['sub_axis']]['mut:'+m['status']]+=1
    p=d+'/downstream/qualified_checkpoints.jsonl'
    for l in (open(p) if os.path.exists(p) else []):
      if l.strip():
        z=json.loads(l)['hidden']['qualification']['sub_axis_id'];It[z]+=1;callz[z].add(i)
  for f in glob.glob(E+b+'/**/api_ledger.jsonl',recursive=True):
    for l in open(f):
      o=json.loads(l);m='sonnet' if 'sonnet' in o['model'] else 'deepseek' if 'deepseek' in o['model'] else 'flash';cost['sit' if o['stage']=='situation_synthesis' else 'golden' if '/golden/' in f else 'qual' if '/downstream' in f else 'gen',m]+=o.get('cost_usd') or 0
  n11=sum(It[z] for z in Z)
  print('=====',nm,'attempted',att,'gate pass',ok,'failed',bad);print(' end state',es,'of',esn,'events',ev,'regens',reg,sum(reg));print(' agent',len(A),[Q(A,p) for p in(.1,.25,.5,.75,.9)],'q',round(sum(x.endswith('?') for x in at)/max(1,len(at)),2),'lint',sum(bool(RE.lint(x)) for x in at),'digits',sum(bool(re.search(r'\d',x)) for x in at),'| caller excl. triggers',len(C),[Q(C,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in C)/max(1,len(C)),2),'q spoken',round(sum(bool(QUESTION.search(x)) for x in ct)/max(1,len(ct)),2),'q received',round(sum(bool(QUESTION.search(x)) for x in rc)/max(1,len(rc)),2))
  print(' items',sum(It.values()),dict(It),'zero-yield items',n11)
  for z in Z:print('  ',z,'items',It[z],'calls',len(callz[z]),dict(tr[z]))
  T=sum(cost.values());fl=sum(v for (a,m),v in cost.items() if m=='flash');print(' cost',{str(k):round(v,3) for k,v in cost.items()},'total',round(T,3))
  OUT[nm]=(T,fl,ok,cost)
# shared situations: charge C+'s synthesis to both
sit=sum(v for (a,m),v in OUT['C+'][3].items() if a=='sit')
for nm in OUT:
  T,fl,ok,c=OUT[nm];T2=T+(sit if nm=='W' else 0);T3=T2-sum(v for (a,m),v in c.items() if a=='golden');f3=fl-sum(v for (a,m),v in c.items() if a=='golden' and m=='flash')
  print(nm,'per kept (excl golden, incl situation) $',round(T3/max(1,ok),3),'Rs',round(T3/max(1,ok)*88,1),'after Jan Rs',round((T3+f3)/max(1,ok)*88,1))
