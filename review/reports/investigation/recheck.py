import json,os,re,sys,collections
sys.path.insert(0,'src')
from zen.qa import production_grounding as P
from zen.validation.spoken_numbers import spoken_values
H=os.path.expanduser('~/zen_private_prod/');A=[json.loads(x) for x in open(H+'auto_sample.jsonl')];N=[json.loads(x) for x in open(H+'interactions-2026-11-20/calls.jsonl')]
lab=[json.loads(x) for x in open(H+'call_labels_v1.jsonl')];ok={(x['source'],x['row']):x for x in lab}
R=lambda r:'user' if str(r).lower() in('u','user','customer','caller') else 'assistant'
calls=[('auto358',i,c['chat_history']) for i,c in enumerate(A)]+[('int2462',i,[{'role':R(t[0]),'content':t[1]} for t in c['turns']]) for i,c in enumerate(N)]
Q=lambda v,p:sorted(v)[int(p*len(v))]
HW=re.compile(r'\b(ek|do|teen|char|chaar|paanch|panch|chhe|saat|aath|nau|das|gyarah|barah|bees|tees|pachas|sau|hazaar|hazar|lakh|zero|one|two|three|four|five|six|seven|eight|nine|ten)\b|एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ|दस|सौ|हज़ार|हजार|लाख',re.I)
strong=re.compile(r'\b(teen|chaar|char|paanch|panch|saat|aath|nau|gyarah|barah|bees|tees|pachas|hazaar|hazar|lakh|zero|two|three|four|five|six|seven|eight|nine|ten)\b|तीन|चार|पाँच|पांच|सात|आठ|नौ|दस|हज़ार|हजार|लाख',re.I)
for nm,sel in(('auto358 all',lambda k,x:k=='auto358'),('auto358 automotive-labelled',lambda k,x:k=='auto358' and x['domain']=='automotive'),('int2462 automotive-labelled',lambda k,x:k=='int2462' and x['domain']=='automotive' and not x['heldout'])):
  t=[u for k,i,ms in calls if sel(k,ok[k,i]) for u in P.spoken(ms)];raw=[m['content'] for k,i,ms in calls if sel(k,ok[k,i]) for m in ms if m['role']=='user' and isinstance(m['content'],str) and m['content'].strip()]
  d=[x for x in t if re.search(r'\d',x)];w=[x for x in t if strong.search(x) and not re.search(r'\d',x)];b=[x for x in d if strong.search(x)]
  print(nm,'caller turns',len(t),'raw',len(raw),'raw with digits',sum(bool(re.search(r'\d',x)) for x in raw),'| digits',len(d),'words only',len(w),'both',len(b),'| digits share of numeric turns',round(len(d)/max(1,len(d)+len(w)),3),'latin share',round(sum(not re.search('[ऀ-ॿ]',x) for x in t)/max(1,len(t)),2))
strip=lambda s:re.sub(r'<[^>]*>',' ',s)
BAD=re.compile(r'[{}\[\]_]|\bhttp')
for nm,sel in(('auto358 generation',lambda k,x:k=='auto358' and not x['heldout']),('auto358 heldout',lambda k,x:k=='auto358' and x['heldout']),('auto358 generation automotive',lambda k,x:k=='auto358' and not x['heldout'] and x['domain']=='automotive'),('auto358 heldout automotive',lambda k,x:k=='auto358' and x['heldout'] and x['domain']=='automotive'),('int2462 automotive',lambda k,x:k=='int2462' and not x['heldout'] and x['domain']=='automotive')):
  a=[];u=[];n=0
  for k,i,ms in calls:
    if not sel(k,ok[k,i]) or ok[k,i]['user_turns']<4: continue
    n+=1;u+=[len(x.split()) for x in P.spoken(ms)]
    for m in ms:
      if m['role']=='assistant' and isinstance(m['content'],str):
        s=strip(m['content']).strip()
        if s and not BAD.search(s): a.append(s)
  if not a: print(nm,n);continue
  w=[len(x.split()) for x in a];print(nm,'calls',n,'agent',len(a),[Q(w,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in w)/len(w),2),'q',round(sum(x.rstrip().endswith('?') for x in a)/len(a),2),'| caller',len(u),[Q(u,p) for p in(.1,.25,.5,.75,.9)],'le3',round(sum(x<=3 for x in u)/len(u),2))
