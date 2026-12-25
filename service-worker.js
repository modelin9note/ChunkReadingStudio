/* 오프라인 사용: 앱 틀은 미리, 학습 자료는 연 것부터 저장. 비밀번호나 학습 기록은 저장하지 않음. */
const V='2.0',CACHE='chunk-reading-studio-v'+V;
const SHELL=['./','index.html',`styles.css?v=${V}`,`engine.js?v=${V}`,`app.js?v=${V}`,`data/catalog.js?v=${V}`,'fonts/atkinson-next.woff2','manifest.webmanifest','assets/icon.svg'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('chunk-reading-studio')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const put=(q,r)=>{if(r.ok){const c=r.clone();caches.open(CACHE).then(x=>x.put(q,c))}return r};
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;
  if(q.mode==='navigate'){e.respondWith(Promise.race([fetch(q).then(r=>put('index.html',r)),new Promise((_,n)=>setTimeout(n,3500))]).catch(()=>caches.match('index.html')));return}
  e.respondWith(caches.match(q).then(h=>h||fetch(q).then(r=>put(q,r))))});
