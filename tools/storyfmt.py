"""이야기 원고(.txt) 해석기. 형식은 tools/WRITING_STORIES.md 참고."""
import re,sys,pathlib
def cut(s): return [x.strip() for x in s.split(' | ')]
def parse(path):
    series=None; lessons=[]; cur=None; para=1; errs=[]
    for n,raw in enumerate(pathlib.Path(path).read_text(encoding='utf-8').splitlines(),1):
        t=raw.strip()
        if not t: continue
        where=f'{pathlib.Path(path).name}:{n}'
        if t.startswith('## '):
            k,ko,en,lv,desc=cut(t[3:]); series=dict(key=k,ko=ko,en=en,level=lv,desc=desc,ids=[]); continue
        if t.startswith('@@ '):
            i,lv,en,ko,style,focus=cut(t[3:])
            cur=dict(id=i,level=lv,title=en,subtitle=ko,style=style,focus=focus,hook='',rows=[],vocab=[],q=[],cues=[],g=[]); para=1
            lessons.append(cur); series['ids'].append(i); continue
        if t=='~': para+=1; continue
        tag,body=t[:2],t[2:].strip()
        if tag=='E:': cur['rows'].append(dict(p=para,e=cut(body)))
        elif tag=='K:':
            r=cur['rows'][-1]; r['k']=cut(body)
            if len(r['k'])!=len(r['e']): errs.append(f"{where} 청크 수 불일치 영 {len(r['e'])} / 한 {len(r['k'])}: {body}")
        elif tag=='N:': cur['rows'][-1]['n']=body
        elif tag=='X:': cur['hook']=body
        elif tag=='V:': cur['vocab']=[[a.strip() for a in x.split('=',1)] for x in body.split(';') if x.strip()]
        elif tag=='Q:':
            p=cut(body); opts=p[1:-1]
            if len(opts)<3 or sum(o.startswith('*') for o in opts)!=1: errs.append(f'{where} 문제 형식 오류')
            cur['q'].append(dict(q=p[0],a=[o.lstrip('*') for o in sorted(opts,key=lambda o:not o.startswith('*'))],x=p[-1]))
        elif tag=='R:': cur['cues']=[x.strip() for x in body.split(' / ')]
        elif tag=='G:':
            a,b=body.split(' :: ',1); cur['g'].append([a,b])
        else: errs.append(f'{where} 알 수 없는 줄: {t[:50]}')
    for l in lessons:
        for r in l['rows']:
            if 'k' not in r or 'n' not in r: errs.append(f"{l['id']} 번역 누락: {' '.join(r['e'])[:50]}")
        if len(l['q'])<3 or not l['vocab'] or not l['cues'] or not l['g']: errs.append(f"{l['id']} 부속 자료 누락")
    return series,lessons,errs
if __name__=='__main__':
    tot=[0]*5
    for f in sorted(sys.argv[1:]):
        s,ls,e=parse(f)
        w=sum(len(' '.join(r['e']).split()) for l in ls for r in l['rows'])
        print(s['key'],len(ls),'편',sum(len(l['rows']) for l in ls),'문장',sum(len(r['e']) for l in ls for r in l['rows']),'청크',w,'단어'); print('\n'.join(e))
