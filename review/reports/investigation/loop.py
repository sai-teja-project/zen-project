import json,glob,os,re,collections
B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
def J(t):
  try: return json.loads(t[t.index('{'):t.rindex('}')+1])
  except Exception: return {}
D=lambda s:len(re.sub(r'\D','',s or ''))
tot=collections.Counter()
for f in sorted(glob.glob(B+'*/*__C__a1.json')):
  n=f.split('/')[-2];r=json.load(open(f));by=collections.defaultdict(list)
  for x in r['responses']:
    if x['role']=='customer': by[x['turn']].append(x)
  rq=collections.defaultdict(list)
  for q in r['requests']:
    if q.get('stage')=='customer_single': rq[q['turn']].append(q)
  for t,xs in by.items():
    if len(xs)<2: continue
    a,b=J(xs[0]['text']),J(xs[-1]['text'])
    lost=set(a.get('disclosed_slots') or [])-set(b.get('disclosed_slots') or [])
    dl=D(a.get('spoken_latin'))-D(b.get('spoken_latin'))
    tot['retried']+=1;tot['lost_slot']+=bool(lost);tot['lost_digits']+=dl>=2;tot['act_changed']+=a.get('chosen_act')!=b.get('chosen_act')
    if n.endswith('EB9F4C0B__S'): print('B turn',t,'draft',a.get('chosen_act'),a.get('disclosed_slots'),D(a.get('spoken_latin')),'words',len(a.get('clean_speech','').split()),'-> final',b.get('chosen_act'),b.get('disclosed_slots'),D(b.get('spoken_latin')),'words',len(b.get('clean_speech','').split()),'len',[(q['draws']['length']['lo'],q['draws']['length']['hi']) for q in rq[t]],[ [re.sub(r'\d+','#',z)[:50] for z in x['rejected']] for x in xs if x.get('rejected')])
print(tot)
