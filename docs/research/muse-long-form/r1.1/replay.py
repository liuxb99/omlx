# Research replay harness, adapted from the exact macOS test runner. Keep private events, reasoning and requests local.
import collections,datetime,hashlib,json,math,os,pathlib,re,subprocess,sys,threading,time,urllib.request,urllib.error
P=pathlib.Path; d=P(__file__).resolve().parent; os.umask(0o077)
base='http://127.0.0.1:8080';model='Muse-Glimmer-1.5-30B-Unbound-MLX-4bit'
key=os.environ.get('OMLX_API_KEY','')
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def jget(path):
 q=urllib.request.Request(base+path,headers={'Authorization':'Bearer '+key})
 with op.open(q,timeout=5) as r:return json.load(r)
def vm():
 v=subprocess.check_output(['/usr/bin/vm_stat'],text=True,timeout=4)
 a={k:int(x.strip().rstrip('.')) for l in v.splitlines()[1:] if ':' in l for k,x in [l.split(':',1)] if x.strip().rstrip('.').isdigit()}
 return {'time':time.time(),'available_gib':(a['Pages free']+a['Pages inactive'])*16384/1024**3,'swapouts':a['Swapouts'],'pressure':int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True,timeout=4)),'compressed_gib':a.get('Pages occupied by compressor',0)*16384/1024**3}
def metrics(txt):
 han=re.findall(r'[\u3400-\u9fff\U00020000-\U0002fa1f]',txt);h=''.join(han)
 chars=collections.Counter(h);bi=[h[i:i+2] for i in range(max(0,len(h)-1))];bg=collections.Counter(bi)
 lines=[re.sub(r'[^\u3400-\u9fff\U00020000-\U0002fa1f]','',x) for x in txt.splitlines()];lines=[x for x in lines if len(x)>=6]
 linec=collections.Counter(lines);clause=[re.sub(r'[^\u3400-\u9fff\U00020000-\U0002fa1f]','',x) for x in re.split(r'[；;，,。！？!?、\n]',txt)];clause=[x for x in clause if len(x)>=5];cc=collections.Counter(clause)
 # Across distinct chapters only when explicit heading recognized.
 pat=r'(?m)^\s*(?:#{1,4}\s*)?(?:第\s*)?([一二三四五六七八九十]+|10|[1-9])\s*(?:篇|章|[、.．：:])\s*([^\n]+)'
 heads=list(re.finditer(pat,txt));chapter=[]
 for i,m in enumerate(heads):
  b=txt[m.end():heads[i+1].start() if i+1<len(heads) else len(txt)];z=''.join(re.findall(r'[\u3400-\u9fff\U00020000-\U0002fa1f]',b));chapter.append({'heading':m.group(1),'han':len(z),'text':z})
 c8=[set(x['text'][i:i+8] for i in range(max(0,len(x['text'])-7))) for x in chapter]; cross=[]
 for i,s in enumerate(c8):
  prior=set().union(*c8[:i]) if i else set();cross.append(round(len(prior&s)/len(s),4) if i and s else None)
 # MATTR fixed window character diversity, comparable independent of overall length
 span=500;mattr=[len(set(h[i:i+span]))/span for i in range(0,max(0,len(h)-span+1),250)]
 n8=[h[i:i+8] for i in range(max(0,len(h)-7))];n8c=collections.Counter(n8)
 return {'han_chars':len(h),'nonspace_chars':len(re.sub(r'\s','',txt)),'distinct_han':len(chars),'han_type_token_ratio':len(chars)/max(len(h),1),'mattr_500han':sum(mattr)/len(mattr) if mattr else None,'distinct_bigram_ratio':len(bg)/max(len(bi),1),'repeated_full_line_excess_ratio':(len(lines)-len(linec))/max(len(lines),1),'line_count_for_metric':len(lines),'repeated_clause_excess_ratio':(len(clause)-len(cc))/max(len(clause),1),'clause_count':len(clause),'repeated_8gram_excess_ratio':(len(n8)-len(n8c))/max(len(n8),1),'chapter_count_detected':len(chapter),'chapter_han_counts':[x['han'] for x in chapter],'cross_chapter_unique_8gram_seen_in_previous_ratio':cross}
def run():
 arm=sys.argv[1]; N=int(sys.argv[2]); chapters=int(sys.argv[3]); assert N>0 and chapters in (1,5,10)
 # optional exact independent arm JSON supplies same single user prompt + explicit request flags.
 body={'model':model,'messages':[{'role':'user','content':f'寫一個長篇詩歌，冬日行，{N}字，對仗工整，{chapters}篇。'}],'stream':True,'stream_options':{'include_usage':True},'reasoning_effort':'medium'}
 variant=sys.argv[4]; assert variant in ('A','B','C','D')
 prompts=json.loads((d/'results.json').read_text())['prompts']
 body['messages'][0]['content']=prompts[variant]
 rec=d/arm;rec.mkdir(mode=0o700,exist_ok=False)
 raw=json.dumps(body,ensure_ascii=False,separators=(',',':')).encode();(rec/'request.json').write_bytes(raw)
 startst=jget('/api/status');before=vm()
 if startst['active_requests'] or startst['waiting_requests'] or startst['models_loading'] or before['pressure']!=1 or before['available_gib']<30: print("HOLD active/pressure/available",flush=True);(rec/'HOLD.json').write_text(json.dumps({'active':startst['active_requests'],'waiting':startst['waiting_requests'],'vm':before}));return
 # One fresh request, only test-owned connection is cancelled on pressure/swapout.
 stop=threading.Event(); abort=threading.Event();samples=[before];errors=[]
 def poll():
  last=before['swapouts'];consecutive=0
  while not stop.wait(2):
   try:
    v=vm();st=jget('/api/status');v['active']=st['active_requests'];v['waiting']=st['waiting_requests'];samples.append(v)
    consecutive=consecutive+1 if v['swapouts']>last else 0
    if v['pressure']!=1 or v['available_gib']<20 or consecutive>=2:abort.set();break
    last=v['swapouts']
   except Exception as e:errors.append(type(e).__name__);abort.set();break
 tm=threading.Thread(target=poll,daemon=True);tm.start()
 t=time.monotonic();txt=[];reason=[];usage=None;finish=None;done=False;first=None;rid=None;err=None;last_msg=0;lines=0
 try:
  req=urllib.request.Request(base+'/v1/chat/completions',data=raw,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
  with op.open(req,timeout=90) as r,(rec/'events.jsonl').open('wb') as events:
   for line in r:
    if abort.is_set() or time.monotonic()-t>900:err='SAFETY_ABORT_OR_900S';break
    if not line.startswith(b'data:'):continue
    payload=line[5:].strip();events.write(payload+b'\n');events.flush();lines+=1
    if payload==b'[DONE]':done=True;break
    x=json.loads(payload);rid=x.get('id',rid)
    if x.get('usage'):usage=x['usage']
    for c in x.get('choices',[]):
     delta=c.get('delta',{});s=delta.get('content');rr=delta.get('reasoning_content')
     if isinstance(s,str) and s:txt.append(s);first=first if first is not None else (time.monotonic()-t)
     if isinstance(rr,str):reason.append(rr)
     if c.get('finish_reason'):finish=c['finish_reason']
    if time.monotonic()-t-last_msg>30:
     last_msg=time.monotonic()-t;print('PROGRESS seconds',round(last_msg),'visible chars',sum(map(len,txt)),'reason chars',sum(map(len,reason)),flush=True)
 except KeyboardInterrupt:err='USER_CANCELLED_OWNED_TEST'
 except urllib.error.HTTPError as e:err='HTTP '+str(e.code)
 except Exception as e:err=type(e).__name__
 finally:stop.set();tm.join(timeout=8)
 end=time.monotonic();content=''.join(txt);reasoning=''.join(reason);(rec/'response.txt').write_text(content);(rec/'reasoning.txt').write_text(reasoning)
 result={'arm':arm,'requested_han':N,'requested_chapters':chapters,'request_sha256':hashlib.sha256(raw).hexdigest(),'response_sha256':hashlib.sha256(content.encode()).hexdigest(),'start_utc':datetime.datetime.fromtimestamp(before['time'],datetime.timezone.utc).isoformat(),'wall_s':end-t,'first_content_s':first,'done':done,'finish_reason':finish,'request_id':rid,'error':err,'usage':usage,'metrics':metrics(content),'reasoning_chars':len(reasoning),'vm_min_available_gib':min(x['available_gib'] for x in samples),'vm_max_compressed_gib':max(x['compressed_gib'] for x in samples),'swapout_delta':samples[-1]['swapouts']-samples[0]['swapouts'],'samples':len(samples),'monitor_errors':errors}
 (rec/'metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));(rec/'vm.json').write_text(json.dumps(samples,indent=2))
 print('RESULT',json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':run()

