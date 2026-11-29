import json,os,re,yaml
R=os.path.expanduser('~/zen_reports/today/');key=open(R+'KEY.md').read();L={b:a for a,b in re.findall(r'- (Call \w): (\S+) \(',key)}
reg=yaml.safe_load(open(os.path.expanduser('~/zen_dev/Zen_Eval_Data_Engine/configs/eval/axes_registry.yaml')))['sub_axes']
out=[]
for n,l in sorted(L.items(),key=lambda x:x[1]):
    t=json.load(open(R+f'traces/{n}/trace.json'));s=json.load(open(R+f'traces/{n}/scorecard.json'))
    T=[{k:x.get(k) for k in('turn','event','who','say','played','played_full','cut','clean','llm_in','tool','arguments','result','error','receipt_id','committed','marker','duration_ms') if x.get(k) is not None} for x in t['turns']]
    out.append({'label':l,'package':t['header']['G1_use_case'].get('scenario'),'direction':t['header']['G2_direction'],'ended':t['ended_by'],'turns':T,
     'brief':t['header']['G9_customer_brief'],'faults':[{k:f.get(k) for k in('event','id','kind','said','received','source')} for f in t['realised']['faults']],
     'score':{'result':s['call_result'],'why':s['reasons'],'witnessed':[[x,reg[x]['name'],reg[x]['critical']] for x in s['witnessed']]},
     'items':[{'event':c['boundary'],'axis':c['sub_axes'][0],'name':reg[c['sub_axes'][0]]['name'],'required':c['required'],'ok':[a for a in (c['acceptable'] or [])[1:] if a],'bad':c['forbidden'],'ref':c['reference']} for c in t['checkpoints']]})
B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
import glob
MECH={'end of utterance lost':'tail of utterance lost','one word not':'one word deleted','confusable digit':'digit confused','endpoint detected':'turn split early'}
for c in out:
    n=next(k for k,v in L.items() if v==c['label']);r=json.load(open(glob.glob(B+n+'/*a1.json')[0]));ev=r['trace']['events'];pos={e['id']:i for i,e in enumerate(ev)};D=('agent_generated','tool_call')
    s=json.load(open(R+f'traces/{n}/scorecard.json'));nx=lambda b:next((e['id'] for e in ev[pos[b]+1:] if e['type'] in D),None)
    M={}
    for it in c['items']: it['decision']=nx(it['event']);M.setdefault(it['decision'],[]).append({'a':it['axis'],'n':it['name'],'k':'item','req':it['required'],'bad':it['bad']})
    for w,x in s['witness'].items():
        if x['status']!='witnessed' or 'always_on' in reg[w]['trigger']: continue
        for e in x['events']:
            i=pos.get(e)
            if i is None: continue
            d=e if ev[i]['type']=='tool_call' and w in('A05.S01','A05.S02','A05.S03','A05.S06','A05.S07','A03.S01','A03.S04','A03.S03') else nx(e)
            if d and not any(y['a']==w for y in M.get(d,[])): M.setdefault(d,[]).append({'a':w,'n':reg[w]['name'],'k':'unqualified','crit':reg[w]['critical']})
    c['eval']=M
    errs={e['id']:[next((v for k,v in MECH.items() if k in x['description']),x['type']) for x in e['stt_errors']] for e in ev if e.get('stt_errors')}
    for f in c['faults']:
        if f['event'] in errs: f['kind']=' + '.join(errs[f['event']])
    c['silent']=[]
    for i,e in enumerate(ev):
        if e['type'] in('tool_result','tool_error'):
            y=next((y for y in ev[i+1:] if y['type'] not in('tool_call','tool_result','tool_error')),None)
            if y and y['type']=='customer_speech': c['silent'].append(y['id'])
raw=json.dumps(out,ensure_ascii=False)
for m in re.finditer(r'[6-9]\d{9}|@\w+\.',raw): print('pii-like context', re.sub(r'\d','#',raw[max(0,m.start()-25):m.end()+5]))
open('calls.json','w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in out)+'\n]');print(len(raw),'SYN-' in raw,'sonnet' in raw.lower(),'gemini' in raw.lower())
