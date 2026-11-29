import json,os,glob,collections,sys
sys.path.insert(0,os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/src'))
P0=os.path.expanduser('~/zen_reports/stage1/golden/');P=P0+(sys.argv[1]+'/' if len(sys.argv)>1 else '');ref=json.load(open(P0+'REFERENCE_64.json'));A={l.split('=')[0]:l.split('=')[1] for l in open(glob.glob('/tmp/claude-1648382177/*/ceba82ff*/scratchpad/golden_args')[0]).read().split()}
tot=collections.Counter();out=[];ex=[];miss=[]
for c in sorted(A):
  g=json.load(open(P+c+'/golden.json'));ev=json.load(open(A[c]))['trace']['events']
  nd={};n=None
  for e in reversed(ev):
    nd[e['id']]=n
    if e['type'] in('agent_generated','tool_call'):n=e['id']
  G={nd[x['boundary']]:x for x in g['checkpoints']};Dr={nd.get(x.get('boundary')):x for x in g['dropped']}
  R={nd[x['boundary']]:x for x in ref if x['call']==c};f=set(G)&set(R);t=collections.Counter(ref=len(R),kept=len(G),found=len(f),missed=len(R)-len(f),extra=len(G)-len(f),missed_because_dropped=len((set(R)-set(G))&set(Dr)))
  for d in f:
    a,b=set(G[d]['sub_axes']),set(R[d]['sub_axes']);t['ax_overlap']+=bool(a&b);t['ax_tp']+=len(a&b);t['ax_g']+=len(a);t['ax_r']+=len(b);t['verdict']+=G[d]['verdict']==R[d]['verdict']
  for d in sorted(set(R)-set(G)):miss.append((c,R[d]['cp'],R[d]['sub_axes'],'dropped: '+'; '.join(Dr[d]['problems']) if d in Dr else 'not proposed'))
  for d in set(G)-set(R):ex.append((c,G[d]['boundary'],G[d]['sub_axes']))
  tot.update(t);out.append((c,dict(t)));
  for x in g['dropped']:print('DROP',c,x.get('boundary'),x.get('sub_axes'),x['problems'])
for o in out:print(o)
print('TOTAL',dict(tot));
for m in miss:print('MISS',m)
for e in ex:print('EXTRA',e)
