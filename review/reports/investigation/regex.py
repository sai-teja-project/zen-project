import json,glob,os,re,sys,unicodedata,collections
sys.path.insert(0,os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/src'))
from zen.simulation import customer_single as CS
B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
def J(t):
  try: return json.loads(t[t.index('{'):t.rindex('}')+1])
  except Exception: return {}
nf=lambda s:unicodedata.normalize('NFC',s)
asked=lambda s:{k for k,rx in CS.SLOTS.items() if re.search(nf(rx),nf(s),re.I)}
tot=collections.Counter()
PLATE=re.compile(nf('नंबर|नम्बर|number|प्लेट|plate|अंक|digit|अक्षर|letter|दोहरा|फिर से|दोबारा|पूरा|series'),re.I)
for f in sorted(glob.glob(B+'*/*__C__a1.json')):
  n=f.split('/')[-2];r=json.load(open(f))
  by=collections.defaultdict(list)
  for x in r['responses']:
    if x['role']=='customer': by[x['turn']].append(x)
  # last agent played line seen by the customer before each customer turn: from payload messages
  ev=r['trace']['events']; agents=[]
  for p in r['payloads']:
    m=p['messages'][-1]['content'] if p['messages'] else ''
    if 'Heard so far' in str(p['messages'][0]['content']): agents.append(p)
  seen=set()
  for p in agents:
    c0=p['messages'][0]['content']; bad=p['messages'][-1]['content'] if len(p['messages'])>1 else ''
    if 'neither asked nor motivated' not in bad: continue
    heard=[l[7:] for l in c0.split('Things you mean')[0].split('\n') if l.startswith('agent: ')]
    last=heard[-1] if heard else ''
    sl=set(re.findall(r"'(\w+)'",re.search(r"disclosed \[(.*?)\]: neither",bad).group(1)))
    tot['rejections']+=1
    tot['agent_asked_after_unicode_NFC']+=bool(sl<=asked(last))
    tot['agent_mentions_number_plate_digits_repeat']+=bool('registration' in sl and PLATE.search(nf(last)))
    tot['registration']+='registration' in sl
    tot['question_mark']+='?' in last
    if n.endswith('EB9F4C0B__S'):
      tot['B']+=1;tot['B_mentions']+=bool(PLATE.search(nf(last)));tot['B_q']+='?' in last
      tot['B_recent_mention']+=bool(any(PLATE.search(nf(h)) for h in heard[-3:]))
    tot['unresolved_ask_in_last3']+=bool(any(sl<=asked(h) or ('registration' in sl and PLATE.search(nf(h))) for h in heard[-3:]))
print(tot)
for k in ('registration','vehicle','problem'):
  rx=CS.SLOTS[k];print(k,'NFC!=source',nf(rx)!=rx,[hex(ord(c)) for c in rx if 0x958<=ord(c)<=0x95f or ord(c)==0x93c])
