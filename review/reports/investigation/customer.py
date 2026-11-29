import json,glob,os,collections,re
B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
tot=collections.Counter();why=collections.Counter();offt=collections.Counter()
for f in sorted(glob.glob(B+'*/*__C__a1.json')):
  r=json.load(open(f));rq=[q for q in r['requests'] if q.get('stage')=='customer_single'];rs=[x for x in r['responses'] if x['role']=='customer']
  rej=[x for x in rs if x.get('rejected')]
  tot['turns']+=len(rq);tot['responses']+=len(rs);tot['turn_with_retry']+=sum(q['retries']>0 for q in rq);tot['shipped_off_target']+=sum(bool(q['soft_off_target']) for q in rq);tot['offer']+=sum(bool(q['draws'].get('offer')) for q in rq)
  tot['offer_taken']+=sum(q['draws'].get('offer')==q['chosen_act'] for q in rq if q['draws'].get('offer'));tot['noise']+=sum(q['draws']['noise_allowed']!=['none'] for q in rq)
  for x in rej:
    for z in x['rejected']: why[re.sub(r"\d+|\[.*?\]",'#',z)[:60]]+=1
  for q in rq:
    for z in q['soft_off_target'] or []: offt[re.sub(r"\d+|\[.*?\]",'#',z)[:60]]+=1
  ev=r['trace']['events'];sp=[len(x['raw_text'].split()) for x in ev if x['type']=='agent_generated' and x.get('raw_text')]
  print(f.split('/')[-2],len(rq),'retry',sum(q['retries']>0 for q in rq),'holds',sum(q['chosen_act']=='hold' for q in rq),collections.Counter(q['chosen_act'] for q in rq).most_common(5), 'selfcheck',sum(bool(q.get('self_check')) for q in r['requests']),'tts',sum('superseded_by_tts_profile' in x for x in r['responses']))
print(tot);print('REJ',why.most_common());print('OFF',offt.most_common())
r=json.load(open(sorted(glob.glob(B+'*EB9*S/*a1.json'))[0]))
import itertools
p=r['payloads']
print([len(x['system']) for x in p[:4]])
