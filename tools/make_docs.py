#!/usr/bin/env python3
"""읽기용 마크다운과 목록 생성: source/story/*.md, 피부오염 74편의 Step 1 교체, CONTENT_MANIFEST.csv"""
import json,re,csv,pathlib,sys
T=pathlib.Path(__file__).resolve().parent;R=T.parent;sys.path.insert(0,str(T));from storyfmt import parse,cut
def js(p): t=p.read_text(encoding='utf-8');return json.loads(t[t.index('{'):t.rindex(')')].replace('<\\/','</'))
cat=js(R/'data/catalog.js');full={}
for p in sorted((R/'data').glob('p*.js')): full.update(js(p))
out=R/'source/story';out.mkdir(parents=True,exist_ok=True);path={}
esc=lambda s:s.replace('|','\\|')
idx=['# 이야기 트랙 · 목차 (48편)','']
for f in sorted((T/'stories').glob('*.txt')):
    se,ls,_=parse(f);idx+=[f"## {se['ko']} · {se['en']} ({se['level']})",'',se['desc'],'','| 편 | 제목 | 한국어 | 수준 | 핵심 |','|---|---|---|---|---|']
    for l in ls:
        x=full[l['id']];n=l['id']+'_'+re.sub(r'[^A-Za-z0-9]+','_',l['title']).strip('_')+'.md';path[l['id']]='story/'+n
        idx.append(f"| {l['id']} | {l['title']} | {l['subtitle']} | {l['level']} | {l['focus']} |")
        o=[f"# {l['id']}. {l['title']}",f"### {l['subtitle']}",'',f"{se['ko']} · {l['style']} · {l['level']} · {l['focus']}",'',l['hook'],'','## 원문','']
        ps=sorted({s[3] for s in x['s']})
        for p in ps:o+=['> '+' '.join(s[0] for s in x['s'] if s[3]==p),'>']
        o+=['','## 1회차 · 청크 직독직해','','| 영어 청크 | 직독직해 |','|---|---|']+[f'| {esc(c[0])} | {esc(c[1])} |' for c in x['c']]
        o+=['','## 2회차 · 문장 직독직해','']
        for s in x['s']:o+=[f'**{s[0]}**  ',s[1],'']
        o+=['## 핵심 어휘','','| 어휘 | 뜻 |','|---|---|']+[f'| {a} | {b} |' for a,b in x['v']]+['',x['g'],'','## 이해 확인','']
        for q in x['q']:o+=[f"**{q['q']}**",'']+[f"- {'(정답) ' if k==0 else ''}{a}" for k,a in enumerate(q['a'])]+['',q['x'],'']
        o+=['## 다시 말하기 핵심어','',' / '.join(x['r']),'']
        (out/n).write_text('\n'.join(o),encoding='utf-8')
    idx.append('')
(out/'00T_Story_Track_Index.md').write_text('\n'.join(idx),encoding='utf-8')
def step1(i): 
    r=['## Step 1 · 발표 청크 직독직해 (EN → KO)','','의미 단위로 다시 끊고, 청크마다 영어 어순에 맞춘 직독직해를 붙였습니다. (v2.0에서 새로 작성)','','| 영어 청크 | 직독직해 |','|---|---|']
    return '\n'.join(r+[f'| {esc(c[0])} | {esc(c[1])} |' for c in full[i]['c']])+'\n\n'
n=0
for f in sorted((R/'source/skin').glob('S*_*.md')):
    m=re.match(r'S\d\d',f.name)
    if m:
        t=f.read_text(encoding='utf-8');u,k=re.subn(r'## Step 1 .*?(?=## Step 2)',lambda _:step1(m[0]),t,count=1,flags=re.S);n+=k;f.write_text(u,encoding='utf-8')
print('피부오염 Step 1 교체',n)
leg={l['id']:l for l in json.load(open(T/'content/legacy.json',encoding='utf-8'))['lessons']}
files={p.name:str(p.relative_to(R/'source')) for p in (R/'source').rglob('*.md')}
st={}
for s in cat['stages']:
    for u in s['u']:
        for i in u[2]: st[i]=(s['n'],s['t'],u[0])
with open(R/'CONTENT_MANIFEST.csv','w',newline='',encoding='utf-8-sig') as h:
    w=csv.writer(h);w.writerow(['순서','단계','단계 이름','단원','ID','트랙','제목','한국어 제목','수준','문장','청크','어휘','단어','파일'])
    by={l['i']:l for l in cat['lessons']};k=0
    for i,(a,b,c) in st.items():
        l=by[i];k+=1;w.writerow([k,a,b,c,i,l['t'],l['e'],l['k'],l['l'],l['s'],l['c'],l['v'],l['w'],'source/'+(path.get(i) or files.get(leg[i]['sourceFilename'],'?'))])
print('목록',k)
