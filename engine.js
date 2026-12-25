/* Chunk Reading Studio v2 · 엔진: 데이터 로딩, 저장, 간격 반복, 음성 재생. 외부 라이브러리·CDN 없음. */
(() => {
'use strict';
const VER='2.0';
const CRS=window.CRS={ver:VER};

/* ---------- 데이터: 필요한 묶음만 읽기 ---------- */
const lessons={}, waiting={}; let SEARCH=null, DICT=null;
const D=CRS.data={cat:null,byId:{},order:[],full:lessons,stageOf:{}};
CRS.catalog=c=>{D.cat=c;D.order=c.lessons.map(l=>l.i);for(const l of c.lessons)D.byId[l.i]=l;
  D.path=[];c.stages.forEach((s,a)=>s.u.forEach((u,b)=>u[2].forEach(i=>{D.stageOf[i]=[a,b];D.path.push(i)})))};
CRS.pack=(k,x)=>Object.assign(lessons,x);
CRS.search=x=>{SEARCH=x};
CRS.dict=x=>{DICT=x};
function loadFile(name){
  if(waiting[name])return waiting[name];
  return waiting[name]=new Promise((ok,no)=>{
    const inl=document.getElementById('d-'+name);
    if(inl){try{const v=JSON.parse(inl.textContent);name==='catalog'?CRS.catalog(v):name==='search'?CRS.search(v):name==='dict'?CRS.dict(v):CRS.pack(name,v);inl.remove();ok()}catch(e){no(e)}return}
    const s=document.createElement('script');s.src=`data/${name}.js?v=${VER}`;
    s.onload=()=>{s.remove();ok()};s.onerror=()=>{s.remove();delete waiting[name];no(new Error('load '+name))};document.head.appendChild(s)});
}
D.load=loadFile;
D.lesson=async i=>{if(!lessons[i])await loadFile(D.byId[i].p);return lessons[i]};
D.search=async()=>{if(!SEARCH)await loadFile('search');return SEARCH};
D.dict=async()=>{if(!DICT)await loadFile('dict');return DICT};
D.packs=()=>[...new Set(D.cat.lessons.map(l=>l.p))];

/* 낱말 원형 찾기 (규칙 변화만, 불규칙은 사전에 직접 수록) */
D.lookup=(dict,raw)=>{
  const w=raw.toLowerCase().replace(/’/g,"'").replace(/^[^a-z]+|[^a-z]+$/g,'');if(!w)return null;
  const c=[w],p=(a,b)=>{if(w.endsWith(a)&&w.length>a.length+1)c.push(w.slice(0,-a.length)+b)};
  p("'s",'');p("n't",'');p('s','');p('es','');p('ies','y');p('ied','y');p('ed','');p('ed','e');p('ing','');p('ing','e');p('est','');p('er','');p('r','');p('ly','');p('ily','y');
  const m=w.match(/^(.*?)([a-z])\2(ed|ing|er|est)$/);if(m)c.push(m[1]+m[2]);
  for(const x of c)if(Object.prototype.hasOwnProperty.call(dict,x))return{word:w,base:x,ko:dict[x]};
  return{word:w,base:w,ko:''};
};

/* ---------- 저장: v1.x와 같은 저장 키를 써서 기존 기록을 그대로 이어받음 ---------- */
const STORE='chunk-reading-studio-v1';
const DEF={theme:'auto',font:21,fontKo:17,line:1.6,enFont:'atkinson',bold:false,translation:true,chunkView:'list',slash:true,speed:0.9,voice:'',voiceKo:'',
  listenKorean:false,autoScroll:true,listenUnit:'chunks',repeat:1,gap:0,wake:true,minutes:15,reviewMax:40,frontKo:true};
const OBJ=['progress','saved','known','notes','quizHistory','daily','favorites','wordKnown','srs','min','acts','myWords','train'];
const S=CRS.state={};
const num=(v,a,b,d)=>{v=Number(v);return Number.isFinite(v)?Math.min(b,Math.max(a,v)):d};
function adopt(raw){
  for(const k in S)delete S[k];
  Object.assign(S,raw&&typeof raw==='object'?raw:{});
  for(const k of OBJ)if(!S[k]||typeof S[k]!=='object'||Array.isArray(S[k]))S[k]={};
  const old=S.settings&&typeof S.settings==='object'?S.settings:{};
  const first=!S.v2;S.settings=Object.assign({},DEF,old);const s=S.settings;
  if(first){ // v1 기본값을 쓰던 기기는 더 읽기 편한 새 기본값으로, 직접 바꾼 값은 유지
    if(!old.font||old.font===19)s.font=DEF.font;if(old.line===1.86||!old.line)s.line=DEF.line;if(!old.theme||old.theme==='light')s.theme='auto';S.v2=1;
  }
  s.font=num(s.font,5,50,DEF.font);s.fontKo=num(s.fontKo,5,50,DEF.fontKo);s.line=num(s.line,.1,5,DEF.line);s.speed=num(s.speed,.5,2.5,.9);
  s.repeat=num(s.repeat,1,5,1);s.gap=num(s.gap,0,2,0);
  if(typeof S.recent!=='string')S.recent='';
  for(const k in S.saved)if(S.saved[k]&&!S.srs['s:'+k])S.srs['s:'+k]={d:day(),i:0,e:2.3,r:0};
}
let dirty=0,failNoted=false;
const flush=()=>{if(!dirty)return;clearTimeout(dirty);dirty=0;try{localStorage.setItem(STORE,JSON.stringify(S))}catch{if(!failNoted){failNoted=true;CRS.toast?.('이 브라우저에 기록을 저장할 수 없습니다. 설정에서 백업 파일을 내려받아 주세요.')}}};
CRS.save=()=>{if(!dirty)dirty=setTimeout(flush,350)};CRS.flush=flush;
addEventListener('pagehide',flush);document.addEventListener('visibilitychange',()=>{if(document.hidden)flush()});
addEventListener('storage',e=>{if(e.key===STORE&&e.newValue&&!dirty){try{adopt(JSON.parse(e.newValue));CRS.onExternal?.()}catch{}}});
CRS.DEF=DEF;CRS.adopt=adopt;

const dateKey=(t=Date.now())=>{const d=new Date(t);return`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
const day=(t=Date.now())=>{const d=new Date(t);return Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5)};
CRS.dateKey=dateKey;CRS.day=day;
CRS.act=(kind,n=1)=>{const k=dateKey(),a=S.acts[k]=S.acts[k]||{};a[kind]=(a[kind]||0)+n;CRS.save()};
CRS.studied=k=>(S.min[k]||0)>=60||!!S.acts[k]||!!S.daily[k];
CRS.streak=()=>{let n=0,t=Date.now();if(!CRS.studied(dateKey(t)))t-=864e5;while(CRS.studied(dateKey(t))&&n<5000){n++;t-=864e5}return n};

/* ---------- 간격 반복 (SM-2 계열의 단순형) ---------- */
CRS.srs={
  next(c,g){ // g: 0 다시, 1 어려움, 2 알맞음, 3 쉬움
    let{i=0,e=2.3,r=0,l=0}=c||{};
    if(g===0)return{i:0,e:Math.max(1.3,e-.2),r:0,l:l+(r>0?1:0)};
    if(g===1)return{i:r===0?1:Math.max(1,Math.round(i*1.2)),e:Math.max(1.3,e-.15),r:r+1,l};
    if(g===2)return{i:r===0?1:r===1?3:Math.max(i+1,Math.round(i*e)),e,r:r+1,l};
    return{i:r===0?3:r===1?6:Math.max(i+2,Math.round(i*e*1.3)),e:Math.min(3,e+.1),r:r+1,l};
  },
  grade(k,g){const n=this.next(S.srs[k],g);n.i=Math.min(365,n.i);n.d=day()+n.i;S.srs[k]=n;CRS.act('review');return n},
  add(k){if(!S.srs[k])S.srs[k]={d:day(),i:0,e:2.3,r:0};CRS.save()},
  remove(k){delete S.srs[k];CRS.save()},
  due(){const t=day();return Object.keys(S.srs).filter(k=>S.srs[k].d<=t&&valid(k)).sort((a,b)=>S.srs[a].d-S.srs[b].d||S.srs[a].i-S.srs[b].i)},
  all(){return Object.keys(S.srs).filter(valid)}
};
function valid(k){const[t,a,b]=k.split(':');if(t==='m')return!!S.myWords[k.slice(2)];if(t==='p')return!!D.cat.patterns[a]?.[1][b];const l=D.byId[a];return!!l&&Number(b)<(t==='s'?l.s:l.v)}
adopt((()=>{try{return JSON.parse(localStorage.getItem(STORE)||'{}')}catch{return{}}})());

/* ---------- 음성 ---------- */
const synth='speechSynthesis'in window?speechSynthesis:null;let voices=[];
const strip=s=>String(s||'').replace(/\*+/g,'').replace(/[①②③④⑤]/g,'').replace(/\s+\/\s+/g,', ').replace(/…/g,', ').trim();
const rank=v=>{const n=v.name;return(/natural|neural|online|premium|enhanced/i.test(n)?0:/google|siri|samantha|ava|allison|daniel|유나|yuna/i.test(n)?1:3)+(v.lang==='en-US'||v.lang==='ko-KR'?0:.5)};
function refresh(){voices=synth?synth.getVoices()||[]:[]}
refresh();synth?.addEventListener?.('voiceschanged',()=>{refresh();CRS.onVoices?.()});
CRS.voices=l=>voices.filter(v=>(v.lang||'').toLowerCase().replace('_','-').startsWith(l)).sort((a,b)=>rank(a)-rank(b)||a.name.localeCompare(b.name));
const pick=l=>{const id=l==='ko'?S.settings.voiceKo:S.settings.voice;return voices.find(v=>v.voiceURI===id)||CRS.voices(l)[0]};
// 15초를 넘는 발화는 일부 브라우저가 끝을 알려 주지 않으므로 구두점 가까이에서 나눔
function split(t,max=110){const w=t.split(/\s+/),o=[];let b='';for(const x of w){if(b&&(b.length+x.length+1>max||(b.length>max*.55&&/[,;:.!?]$/.test(b)))){o.push(b);b=''}b+=(b?' ':'')+x}if(b)o.push(b);return o}

const P=CRS.player={on:false,paused:false,ids:[],li:0,mode:'c',u:0,total:0,scope:'',label:'',cur:null,sleepAt:0,sleepEnd:false};
let token=0,timers=[],unitsKey='',units=[],steps=[],si=0,retry=0,bad=0,lock=null;
const later=(f,ms)=>{const t=setTimeout(()=>{timers=timers.filter(x=>x!==t);f()},ms);timers.push(t)};
const clear=()=>{timers.forEach(clearTimeout);timers=[];clearInterval(P.dog);P.dog=0};
const notify=()=>CRS.onPlayer?.(P);
async function wake(on){try{if(on&&S.settings.wake&&'wakeLock'in navigator){if(!lock){lock=await navigator.wakeLock.request('screen');lock.addEventListener('release',()=>{lock=null})}}else if(!on&&lock){await lock.release();lock=null}}catch{}}
P.unitsOf=(l,mode)=>mode==='v'?l.v:mode==='s'?l.s:l.c;
function plan(u){const s=S.settings,o=[],en=split(strip(u[0])),ko=split(strip(u[1]),60);
  for(let k=0;k<s.repeat;k++){en.forEach((t,j)=>o.push({t,l:'en',off:j}));if(s.gap>0)o.push({gap:s.gap})}
  if(s.listenKorean&&ko[0]&&P.mode!=='v')ko.forEach(t=>o.push({t,l:'ko'}));return o}
async function openLesson(tk){
  const i=P.ids[P.li];let l;try{l=await D.lesson(i)}catch{if(tk===token){CRS.toast?.('이 학습편을 불러오지 못했습니다. 연결을 확인해 주세요.');P.stop()}return false}
  if(tk!==token)return false;units=P.unitsOf(l,P.mode);unitsKey=i+P.mode;P.total=units.length;const n=P.ids[P.li+1];if(n)D.lesson(n).catch(()=>{});return true}
P.start=async(ids,{mode='c',li=0,u=0,end=null,scope='',label=''}={})=>{
  if(!synth){CRS.toast?.('이 브라우저는 음성 합성을 지원하지 않습니다. Chrome, Edge, Safari에서 열어 주세요.');return}
  P.stop(true);Object.assign(P,{on:true,paused:false,ids,li,mode,u,end,scope,label});const tk=++token;wake(true);notify();
  synth.cancel();if(!await openLesson(tk))return;P.u=Math.min(u,P.total-1);later(()=>unit(tk),synth.speaking?180:60)};
function unit(tk){if(tk!==token||P.paused)return;
  if(P.sleepAt&&Date.now()>=P.sleepAt){P.sleepAt=0;P.pause();CRS.toast?.('예약한 시간이 되어 멈췄습니다.');return}
  if(P.u>=(P.end??P.total)){lessonEnd(tk);return}
  P.cur={id:P.ids[P.li],mode:P.mode,u:P.u};steps=plan(units[P.u]);si=0;retry=0;
  if(P.scope){S.listen={scope:P.scope,id:P.cur.id,mode:P.mode,u:P.u,t:Date.now()};CRS.save()}
  notify();step(tk)}
async function lessonEnd(tk){
  const id=P.ids[P.li];if(P.end==null)CRS.onLessonHeard?.(id,P.mode);
  if(P.sleepEnd){P.sleepEnd=false;P.li=Math.min(P.li+1,P.ids.length-1);P.u=0;P.stop();CRS.toast?.('이번 편까지 듣고 멈췄습니다.');return}
  if(P.li+1>=P.ids.length){if(P.scope){delete S.listen;CRS.save()}const many=P.ids.length>1;P.stop();if(many)CRS.toast?.('재생목록을 끝까지 들었습니다.');return}
  P.li++;P.u=0;if(await openLesson(tk))later(()=>unit(tk),500)}
let lastDur=1500;
function step(tk){if(tk!==token||P.paused)return;clear();
  if(si>=steps.length){P.u++;later(()=>unit(tk),P.mode==='c'?120:260);return}
  const st=steps[si];
  if(st.gap){P.phase='gap';notify();later(()=>{si++;step(tk)},Math.max(700,lastDur*st.gap));return}
  P.phase=st.l;const u=new SpeechSynthesisUtterance(st.t);u.lang=st.l==='ko'?'ko-KR':'en-US';u.rate=S.settings.speed;const v=pick(st.l);if(v){u.voice=v;u.lang=v.lang}
  let ended=false,started=false,t0=Date.now();P.ut=u;
  const fin=ok=>{if(ended||tk!==token||P.paused)return;ended=true;clear();
    if(ok){retry=0;bad=0;if(st.l==='en')lastDur=st.off?lastDur+Date.now()-t0:Date.now()-t0;si++;later(()=>step(tk),30)}
    else if(retry++<2){synth.cancel();later(()=>step(tk),250)}
    else{retry=0;if(++bad>=4){CRS.toast?.('음성 엔진이 응답하지 않아 멈췄습니다. 설정에서 다른 음성을 골라 보세요.');P.pause();return}si++;later(()=>step(tk),200)}};
  u.onstart=()=>{started=true;t0=Date.now();if(st.l==='en')CRS.onSpeak?.(P.cur,st)};
  u.onboundary=e=>{if(tk===token&&st.l==='en'&&(!e.name||e.name==='word'))CRS.onWord?.(P.cur,st,e.charIndex)};
  u.onend=()=>fin(true);
  u.onerror=e=>{if(ended||tk!==token)return;if(e.error==='not-allowed'){CRS.toast?.('재생 단추를 한 번 더 눌러 주세요. 브라우저가 자동 재생을 막았습니다.');P.pause();return}if((e.error==='interrupted'||e.error==='canceled')&&P.paused)return;fin(false)};
  try{synth.speak(u)}catch{fin(false);return}
  const max=(st.t.length/(Math.max(.5,u.rate)*(st.l==='ko'?2.2:5))+9)*1000;
  P.dog=setInterval(()=>{if(tk!==token||P.paused||document.hidden)return;const t=Date.now()-t0;if((!synth.speaking&&!synth.pending&&t>(started?2500:6000))||t>max)fin(t>max?false:true)},700)}
P.restart=async()=>{if(!P.on)return;const tk=++token;clear();synth.cancel();notify();if(P.paused)return;if(unitsKey!==P.ids[P.li]+P.mode&&!await openLesson(tk))return;later(()=>unit(tk),140)};
P.pause=()=>{if(!P.on||P.paused)return;P.paused=true;token++;clear();synth.cancel();wake(false);notify()};
P.resume=()=>{if(!P.on||!P.paused)return;P.paused=false;wake(true);P.restart()};
P.toggle=()=>P.paused?P.resume():P.pause();
P.stop=quiet=>{token++;clear();if(synth)synth.cancel();P.on=false;P.paused=false;P.cur=null;P.phase='';P.end=null;P.sleepEnd=false;wake(false);if(!quiet)notify()};
P.move=n=>{if(!P.on)return;P.u=Math.max(0,Math.min(P.total-1,P.u+n));P.restart()};
P.jump=async n=>{if(!P.on)return;const li=P.li+n;if(li<0||li>=P.ids.length)return;P.li=li;P.u=0;const tk=++token;clear();synth.cancel();if(await openLesson(tk)&&!P.paused)later(()=>unit(tk),140);else if(tk===token){P.cur={id:P.ids[li],mode:P.mode,u:0};notify()}};
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&P.on&&!P.paused){wake(true);later(()=>{if(P.on&&!P.paused&&!synth.speaking&&!synth.pending&&!timers.length)P.restart()},600)}});
/* 짧은 단발 재생 (낱말·훈련) */
CRS.say=(t,{lang='en',rate,done}={})=>{if(!synth){done?.();return}if(P.on)P.pause();synth.cancel();const parts=split(strip(t));let k=0;const tk=++token;
  const go=()=>{if(tk!==token)return;if(k>=parts.length){done?.();return}const u=new SpeechSynthesisUtterance(parts[k++]);u.lang=lang==='ko'?'ko-KR':'en-US';u.rate=rate||S.settings.speed;const v=pick(lang);if(v){u.voice=v;u.lang=v.lang}
    let e=false;const f=()=>{if(!e){e=true;clearTimeout(w);go()}};u.onend=f;u.onerror=f;const w=setTimeout(f,(u.text.length/(u.rate*4)+8)*1000);CRS._u=u;synth.speak(u)};setTimeout(go,60)};
CRS.hush=()=>{token++;synth?.cancel()};
CRS.canSpeak=!!synth;
})();
