import json,glob,os,re,collections
E=os.path.expanduser('~/zen_experiments/');T=collections.defaultdict(collections.Counter);n=collections.Counter();ch=collections.Counter()
def J(t):
  try: return json.loads(t[t.index('{'):t.rindex('}')+1])
  except Exception: return {}
D=lambda s:len(re.findall(r'\d',s or ''))
for f in glob.glob(E+'**/*__C__a*.json',recursive=True):
  if 'downstream' in f: continue
  try: r=json.load(open(f))
  except Exception: continue
  if not isinstance(r.get('responses'),list): continue
  run=f.split('/zen_experiments/')[1].split('/')[0];n[run]+=1
  by=collections.defaultdict(list)
  for x in r['responses']: by[(x['role'],x.get('turn'),x.get('step'))].append(x)
  for (role,t,s),xs in by.items():
    T[run][role+'_decisions']+=1
    for x in xs:
      for k in ('rejected','superseded_by_tts_profile','superseded_by_self_check'):
        if x.get(k):
          T[run][k]+=1
          if k=='superseded_by_self_check':
            for q in x[k]: T[run]['sc:'+q['code']]+=1
    if role=='agent' and any('superseded_by_self_check' in x for x in xs):
      a=[x for x in xs if 'superseded_by_self_check' in x][0];b=xs[-1]
      ch['agent_rewrites']+=1;ch['tool_set_changed']+=[c['name'] for c in a.get('tool_calls') or []]!=[c['name'] for c in b.get('tool_calls') or []];ch['digits_lost']+=D(a.get('text'))>D(b.get('text'))+1
for run in sorted(T): print(run,n[run],dict(T[run]))
print(ch)
