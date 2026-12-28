const V='aow-app-v501';
const SHELL=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./logo.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL).catch(()=>{})))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  /* Navigations skip the HTTP cache: GitHub Pages serves index.html with max-age=600, and that
     ten-minute window is long enough for a phone to reopen on a shell that predates a deploy. */
  const nav=e.request.mode==='navigate';
  e.respondWith(fetch(e.request, nav?{cache:'no-store'}:undefined).then(r=>{
    const c=r.clone();
    if(e.request.url.indexOf(self.location.origin)===0)caches.open(V).then(x=>x.put(e.request,c));
    return r;
  }).catch(()=>caches.match(e.request).then(m=>m||(e.request.mode==='navigate'?caches.match('./index.html'):undefined))));
});
