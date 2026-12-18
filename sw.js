const CACHE_PREFIX = 'leb-ai-' + encodeURIComponent(self.registration.scope) + '-';
const CACHE = CACHE_PREFIX + 'v2';
const ROOT = new URL('./', self.location.href);
const urls = ['./','index.html','styles.css','app.js','data/data.js','data/metadata.json','manifest.webmanifest','privacy.html','assets/icon-192.png','assets/icon-512.png','assets/city-hero.webp'].map(p=>new URL(p,ROOT).href);
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(urls)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(CACHE_PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
  const req=event.request, url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==ROOT.origin||!url.href.startsWith(ROOT.href))return;
  if(req.mode==='navigate'){
    event.respondWith(fetch(req).catch(async()=>await caches.match(new URL('index.html',ROOT).href)||Response.error()));
  }else if(urls.includes(url.href)){
    event.respondWith(caches.match(req).then(hit=>hit||fetch(req)));
  }
});
