#!/usr/bin/env python3
"""Chunk Reading Studio v2 데이터 빌드.
   python3 tools/build.py            → data/ 갱신
   입력: tools/content/legacy.json(기존 220편), skin_chunks_*.txt, conference_ko.txt, course.txt, patterns.txt, tools/stories/*.txt
"""
import json,re,sys,pathlib,collections
T=pathlib.Path(__file__).resolve().parent; ROOT=T.parent; C=T/'content'; OUT=ROOT/'data'
sys.path.insert(0,str(T)); from storyfmt import parse, cut
norm=lambda s:re.sub(r'[^\w]+','',re.sub(r'\*+','',s)).lower()
nospace=lambda s:re.sub(r'\s+','',s)
words=lambda s:len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,\-]*",s))
fail=[]
def lines(f): return [x.rstrip('\n') for x in open(C/f,encoding='utf-8') if x.strip() and not x.startswith('#')]
def sect(src,start,stops):
    i=src.find(start)
    if i<0: return ''
    j=min([k for k in (src.find(s,i+len(start)) for s in stops) if k>=0] or [len(src)])
    return re.sub(r'\n---\s*$','',src[i:j].strip()).strip()

legacy=json.load(open(C/'legacy.json',encoding='utf-8'))['lessons']
skin={}
for f in ('skin_chunks_1.txt','skin_chunks_2.txt'):
    a=lines(f)
    for i in range(0,len(a),3):
        k,n=a[i].split('.'); skin[(k,int(n))]=(cut(a[i+1]),cut(a[i+2]))
conf={}
for x in lines('conference_ko.txt'):
    a,b=x.split(' = ',1); i,n=a.split(); conf[(i,int(n))]=b

LV_V=lambda s:(re.search(r'[ABC][12]\+?(?:–[ABC][12]\+?)?',s) or [None])[0] or 'B2'
def level(l):
    t,n=l['track'],l['number']
    return {'core':'B1' if n<=10 else 'B1+' if n<=20 else 'B2','university':'C1','domain':'C1–C2','conference':'B2–C1','skin':'전문'}.get(t) or LV_V(l['meta'].get('수준',''))
full={}; cat=[]
def add(l,meta):
    # 문장 ↔ 청크 대응: 문장마다 청크 구간을 계산
    ci=0
    for s in l['s']:
        want=norm(s[0]); got=''; a=ci
        while ci<len(l['c']) and len(got)<len(want): got+=norm(l['c'][ci][0]); ci+=1
        if got!=want: fail.append(f"{l['i']} 문장-청크 불일치: {s[0][:60]}")
        s[4:6]=[a,ci]
    if ci!=len(l['c']): fail.append(f"{l['i']} 남는 청크 {len(l['c'])-ci}개")
    full[l['i']]=l; cat.append(meta)

for l in legacy:
    i,t=l['id'],l['track']; src=l.get('source','')
    c=[]; s=[]; heads={}
    if t=='skin':
        for n,x in enumerate(l['sentences']):
            en,ko=skin[(i,n)]
            if nospace(''.join(en))!=nospace(x['en']): fail.append(f'{i}.{n} 원문 불일치')
            if len(en)!=len(ko): fail.append(f'{i}.{n} 청크 수 불일치')
            c+=[[a,b,'',1] for a,b in zip(en,ko)]; s.append([x['en'],x['ko'],'',1,0,0])
    elif t=='conference':
        p=0; last=None
        for n,x in enumerate(l['sentences']):
            h=re.sub(r'\s*·\s*(한국어 사용 맥락|예문|핵심 패턴|상황별 답변|권장 표현|상황)$','',x['note'] or '')
            h=re.sub(r'^[\d\-. ]+','',h)
            if h!=last: p+=1; last=h; heads[p]=h
            ko=conf.get((i,n)); use=x['ko'] if ko else ''
            ko=ko or x['ko']
            if not ko or not re.search('[가-힣]',ko): fail.append(f'{i} {n} 번역 없음: {x["en"][:50]}')
            en=re.sub(r'\s*\((?:C04 참조|바로 답하기)\)\s*$','',x['en']).replace('*','').replace(' / (바로 답하기)','')
            en=re.sub(r'^\(가장 중요한 하나만\)\s*','',en)
            c.append([en,ko,'',p]); s.append([en,ko,'',p,0,0,use])
    else:
        for p in l['chunks']:
            c+=[[r['en'],r['ko'] or '—',r['note'] or '',p['paragraph']] for r in p['rows']]
        s=[[x['en'],x['ko'],x['note'] or '',x['paragraph'],0,0] for x in l['sentences']]
    v=[[x['en'],x['ko']] for x in l['vocabulary']]
    if t=='conference':
        by={x['en']:conf.get((i,n),x['ko']) for n,x in enumerate(l['sentences'])}
        v=[[a.replace('*',''),by.get(a,b)] for a,b in v]
    o=[p for p in l['original']]
    orig=None
    if t not in('conference','skin') and norm(''.join(o))!=norm(''.join(x[0] for x in s)): orig=o   # 소제목이 든 글만 원문 보존
    if t=='variety' and re.search(r'시|소네트',l['subtitle']) and l['number'] in (6,16,26): orig=o
    if t=='core' or t=='university' or t=='domain':
        g=sect(src,'## 문법 포인트',['\n## 핵심 어휘']) or sect(src,'## 학술 영어 포인트',['\n## 핵심 어휘'])
        rest=src[src.find('## 2회차'):] if '## 2회차' in src else ''
        ex=[m for m in re.split(r'\n(?=## )',rest) if not re.match(r'## (2회차|학술 영어 포인트|문법 포인트|핵심 어휘|낭독 기록표|학습 방법)',m)]
        g='\n\n'.join([g]+[re.sub(r'\n---\s*$','',e.strip()) for e in ex])
    elif t=='variety':
        a=sect(src,'## 원문에 대한 주석',['\n## ']) or sect(src,'## 시에 대한 주석',['\n## ']) or sect(src,'## 이야기에 대한 주석',['\n## '])
        g='\n\n'.join(x for x in (sect(src,'## 낭독 포인트',['\n## 핵심 어휘']),a) if x)
    elif t=='conference': g=re.sub(r'^# .*?\n---\n','',src,flags=re.S).strip()
    else: g=''
    f=l['meta'].get('핵심 문법','') if t!='skin' else ''
    d=dict(i=i,s=s,c=c,v=v,g=g)
    if orig: d['o']=orig
    if heads: d['h']=heads
    if l.get('workbookSource'): d['w']=l['workbookSource']
    if t=='conference': d['a']={k:l['meta'][k] for k in('상황','목표') if k in l['meta']}
    m=dict(i=i,t=t,e=l['title'],k=l['subtitle'],l=level(l),f=f,w=sum(words(x[0]) for x in s),s=len(s),c=len(c),v=len(v))
    st=l['meta'].get('문체','')
    if t in('core','university','domain','variety'): m['y']=st
    if t=='skin': m['y']=l['meta']['학습 주제']; d['time']=l['meta'].get('원본 시간','')
    m['u']=0
    add(d,m)

series=[]; story_files=sorted((T/'stories').glob('*.txt'))
for p in story_files:
    se,ls,err=parse(p); fail+=err; series.append(se)
    for l in ls:
        s=[];c=[]
        for r in l['rows']:
            c+=[[a,b,'',r['p']] for a,b in zip(r['e'],r['k'])]; s.append([' '.join(r['e']),r['n'],'',r['p'],0,0])
        for x in s:   # 문장별 어휘 주석을 어휘표에서 자동으로 붙임
            low=' '+re.sub(r'[^a-z\' -]','',x[0].lower())+' '
            x[2]=' · '.join(f'{a} {b}' for a,b in l['vocab'] if len(a)>2 and ' '+a.lower()+' ' in low)[:160]
        g='## 표현과 낭독 포인트\n\n'+'\n\n'.join(f'### {a}\n\n{b}' for a,b in l['g'])
        add(dict(i=l['id'],s=s,c=c,v=l['vocab'],g=g,q=l['q'],r=l['cues'],x=l['hook']),
            dict(i=l['id'],t='story',e=l['title'],k=l['subtitle'],l=l['level'],f=l['focus'],y=l['style'],w=sum(words(x[0]) for x in s),s=len(s),c=len(c),v=len(l['vocab']),z=se['key'],x=l['hook'],u=0))

M={m['i']:m for m in cat}
stages=[]; seen=collections.Counter()
for x in lines('course.txt'):
    if x.startswith('= '): n,ti,lv,de=cut(x[2:]); stages.append(dict(n=int(n),t=ti,l=lv,d=de,u=[]))
    elif x.startswith('- '):
        a,b,ids=cut(x[2:]); stages[-1]['u'].append([a,b,ids.split()]); seen.update(ids.split())
    elif x=='@skin':
        g=collections.OrderedDict()
        for m in cat:
            if m['t']=='skin': g.setdefault(m['y'],[]).append(m['i'])
        names={'표지·개요':'강의의 지도','제0부':'현장의 한 장면','제1부':'효율과 면적으로 환산하기','제2부':'유리성과 고착성','제3부':'스미어를 쓰지 않는 이유','제4부':'각국의 규정','제5부':'기준값의 유래','제6부':'거리와 질량두께','제7부':'검출할 수 있는가','제8부':'선량으로 환산하기','제9부':'편향의 결산','제10부':'절차서로 옮기기','제11부':'정직한 결산','마무리':'맺음말과 출처'}
        for k,ids in g.items(): stages[-1]['u'].append([k+' '+names.get(k,'') if k!=names.get(k) else k,'슬라이드 대본을 청크로 끊어 발표하듯 말한다',ids]); seen.update(ids)
miss=set(M)-set(seen); dup=[k for k,v in seen.items() if v>1]; unk=set(seen)-set(M)
if miss or dup or unk: fail.append(f'코스 누락 {sorted(miss)} 중복 {dup} 미상 {sorted(unk)}')

pats=[]; grp=None
for raw in open(C/'patterns.txt',encoding='utf-8'):
    raw=raw.rstrip('\n')
    if raw.startswith('## '): grp=[raw[3:],[]]; pats.append(grp)
    elif raw.startswith('P | '):
        p=raw.split(' | '); re.compile(p[3],re.I)
        grp[1].append([p[1],p[2],p[3],p[4],[e.split('=',1) for e in p[5].split(' ; ')]])

# 묶음 파일(packs): 한 편을 열 때 필요한 조각만 읽도록 약 70KB 단위로 나눔
OUT.mkdir(exist_ok=True)
for f in OUT.glob('*.js'): f.unlink()
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
packs=[]; cur=[]; size=0; tr=None
order=[m['i'] for m in cat]
for i in order:
    n=len(J(full[i]).encode())
    if cur and (size+n>90000 or M[i]['t']!=tr): packs.append(cur); cur=[]; size=0
    cur.append(i); size+=n; tr=M[i]['t']
packs.append(cur)
for n,ids in enumerate(packs,1):
    k=f'p{n:02d}'
    for i in ids: M[i]['p']=k
    (OUT/f'{k}.js').write_text(f'CRS.pack("{k}",{J({i:full[i] for i in ids})});\n',encoding='utf-8')
(OUT/'search.js').write_text('CRS.search('+J({i:[[x[0],x[1]] for x in full[i]['s']] for i in order})+');\n',encoding='utf-8')

# 사전: 어휘표와 주석에서 낱말 뜻을 모음
D=collections.defaultdict(collections.Counter)
def gloss(en,ko,w=1):
    ko=ko.strip(' .;'); en=re.sub(r'\s*\([^)]*\)','',en).strip().lower().replace('’',"'")
    if not ko or not re.search('[가-힣]',ko) or len(ko)>40: return
    for k in re.split(r'[–/]| - ',en):
        k=k.strip(" .,!?…~")
        if 1<len(k)<40 and re.fullmatch(r"[a-z][a-z' \-]*",k): D[k][ko]+=w
for i in order:
    if M[i]['t']=='conference': continue
    for a,b in full[i]['v']: gloss(a,b,3)
    for r in full[i]['c']+full[i]['s']:
        for part in (r[2] or '').split(' · '):
            m=re.match(r"^([A-Za-z][A-Za-z'’–/\- ]*?)\s+([~(가-힣].*)$",part.strip())
            if m: gloss(m[1],m[2])
for x in lines('basic_words.txt'):
    a,b=x.split('=',1)
    if a not in D: D[a][b]=1
(OUT/'dict.js').write_text('CRS.dict('+J({k:' / '.join(g for g,_ in v.most_common(3)) for k,v in sorted(D.items())})+');\n',encoding='utf-8')
tot=lambda k:sum(m[k] for m in cat)
stats=dict(lessons=len(cat),sentences=tot('s'),chunks=tot('c'),words=tot('w'),dict=len(D),patterns=sum(len(g[1]) for g in pats),tracks=dict(collections.Counter(m['t'] for m in cat)))
for m in cat:
    m.pop('u',None)
(OUT/'catalog.js').write_text('CRS.catalog('+J(dict(lessons=cat,stages=stages,series=series,patterns=pats,stats=stats))+');\n',encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False)); print('packs',len(packs),{p.name:p.stat().st_size for p in OUT.glob('*.js') if p.name[0]!='p'},'최대 묶음',max((OUT/f'p{n:02d}.js').stat().st_size for n in range(1,len(packs)+1)))
if fail: print('\n'.join(['문제 %d건'%len(fail)]+fail[:40])); sys.exit(1)
