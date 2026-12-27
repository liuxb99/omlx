# SPDX-License-Identifier: Apache-2.0
"""Offline evaluation of local, original long-form text. No network or private text export.
Machine heuristic flags are not literary judgments; explicit headings require verification.
"""
import collections,json,pathlib,re,sys,math
HAN=re.compile(r'[\u3400-\u9fff\U00020000-\U0002fa1f]')
HEAD=re.compile(r'(?m)^\s*(?:#{1,4}\s*)?(?:第\s*)?([一二三四五六七八九十]+|10|[1-9])\s*(?:篇|章|[、.．：:])\s*([^\n]+)')
NUM={k:i for i,k in enumerate('零一二三四五六七八九十')}
def ordinal(s):return int(s) if s.isdigit() else NUM.get(s)
def detect(text,expected):
 hits=list(HEAD.finditer(text))
 indexes=[i for i in range(len(hits)-expected+1) if [ordinal(x.group(1)) for x in hits[i:i+expected]]==list(range(1,expected+1))]
 if expected==1 and not indexes: return 'single_unheaded',[(1,0,len(text))]
 if len(indexes)!=1:return ('ambiguous' if indexes else 'not_detected'),[]
 i=indexes[0];ranges=[]
 for j in range(i,i+expected):
  m=hits[j];end=hits[j+1].start() if j+1<len(hits) else len(text)
  ranges.append((j-i+1,m.end(),end))
 return 'validated_sequence_manual_check',ranges
def normalized(s):return ''.join(HAN.findall(s))
def ratio_excess(ss):return (len(ss)-len(set(ss)))/len(ss) if ss else None
def hgrams(s,k):return [s[i:i+k] for i in range(max(0,len(s)-k+1))]
def summary(s):
 h=normalized(s)
 lines=[normalized(x) for x in s.splitlines()];lines=[x for x in lines if len(x)>=6]
 clauses=[normalized(x) for x in re.split(r'[；;，,。！？!?、\n]',s)];clauses=[x for x in clauses if len(x)>=5]
 v=[len(set(h[i:i+500]))/500 for i in range(0,max(0,len(h)-499),250)]
 b=hgrams(h,2);n=hgrams(h,8)
 return {'han_chars':len(h),'nonspace_chars':len(re.sub(r'\s','',s)),'distinct_han':len(set(h)),'mattr500':sum(v)/len(v) if v else None,'bigram_distinct_ratio':len(set(b))/len(b) if b else None,'repeat_full_line_excess':ratio_excess(lines),'eligible_lines':len(lines),'repeat_clause_excess':ratio_excess(clauses),'repeat8gram_excess':ratio_excess(n),'eligible8grams':len(n)}
def flags(text,expected):
 hmatches=list(HAN.finditer(text));h=''.join(x.group() for x in hmatches);seen=set();prior=[]
 for g in hgrams(h,8):
  prior.append(int(g in seen));seen.add(g)
 # first 250-Han rolling window w/ prior 8gram duplication >=.30, must include all 250 positions.
 hits=[];window=243
 if len(prior)>=window:
  c=sum(prior[:window])
  for i in range(len(prior)-window+1):
   if i:c+=prior[i+window-1]-prior[i-1]
   if c/window>=.30:hits.append((i,c/window))
 # repeated normalized line cluster, at least3 of latest8 eligible lines were exact prior repeats
 lseen=set();rows=[];line_hit=None
 for m in re.finditer(r'[^\n]+',text):
  key=normalized(m.group())
  if len(key)<6:continue
  rows.append((m.start(),int(key in lseen)));lseen.add(key)
  if len(rows)>=8 and sum(x[1] for x in rows[-8:])>=3:
   line_hit=m.start();break
 def location(offset):
  if offset is None:return None
  ch=sum(1 for x in hmatches if x.start()<offset);st,ranges=detect(text,expected)
  pos=next((n for n,a,b in ranges if a<=offset<b),None)
  return {'visible_unicode_offset':offset,'han_offset':ch,'chapter_index':pos,'line':text.count('\n',0,offset)+1,'visible_token_offset_retokenized':None}
 flag=location(hmatches[hits[0][0]+249].end() if hits else None)
 if flag:flag['window_repeat_ratio']=round(hits[0][1],6)
 # After first flagged window, any later 250 character windows below10% candidate recovery sustained >=250 Han.
 recovery=None
 if hits:
  first=hits[0][0]+250
  for i in range(first,max(first,len(prior)-window+1),250):
   if sum(prior[i:i+window])/window<=.10:
    recovery=location(hmatches[min(i+249,len(hmatches)-1)].end());break
 return {'first_high_repeat_window':flag,'first_repeated_line_cluster':location(line_hit),'candidate_recovery_window':recovery,'notes':'Machine candidate only. Poetry refrain may be intentional; verify manually. Retokenized visible offset pending; exact original decoded token unavailable.'}
def analyze(text,expected):
 st,ranges=detect(text,expected);chapter=[];prior=set()
 for n,a,b in ranges:
  s=text[a:b];m=summary(s);h=set(hgrams(normalized(s),8));m.update({'chapter':n,'start_unicode':a,'end_unicode':b,'cross_previous_unique8gram_ratio':len(h&prior)/len(h) if h and n>1 else None})
  prior.update(h);chapter.append(m)
 return {'chapter_status':st,'chapters':chapter,'overall':summary(text),'body_han_sum':sum(c['han_chars'] for c in chapter) if chapter else None,'flags':flags(text,expected)}
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1])
 if p.stat().st_size>16*1024*1024:raise SystemExit('text too large')
 print(json.dumps(analyze(p.read_text(),int(sys.argv[2])),ensure_ascii=False,indent=2))
