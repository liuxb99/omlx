# SPDX-License-Identifier: Apache-2.0
# Offline, local-file metric only; no network, no service credentials.
import collections, json, pathlib, re, sys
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

if __name__ == '__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python longform_metrics.py TEXT_FILE')
    p=pathlib.Path(sys.argv[1]);
    if p.stat().st_size>16*1024*1024: raise SystemExit('text too large')
    data=p.read_text(encoding='utf-8')
    print(json.dumps(metrics(data),ensure_ascii=False,indent=2))
