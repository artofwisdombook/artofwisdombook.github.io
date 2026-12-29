const V='aow-app-v555';
const SHELL=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./logo.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL).catch(()=>{})))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const SHELL_URL=new URL('index.html',self.registration.scope).href;
const ROOT_URL=self.registration.scope;
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  /* Navigations skip the HTTP cache: GitHub Pages serves index.html with max-age=600, and that
     ten-minute window is long enough for a phone to reopen on a shell that predates a deploy. */
  const nav=e.request.mode==='navigate';
  e.respondWith(fetch(e.request, nav?{cache:'no-store'}:undefined).then(r=>{
    const c=r.clone();
    if(e.request.url.indexOf(self.location.origin)===0)caches.open(V).then(x=>x.put(e.request,c));
    return r;
  }).catch(async()=>{
    /* Offline: answer the exact request if it is cached, and answer ANY other navigation with the
       cached shell. The old fallback used a relative './index.html', which misses and left the
       reader on the browser's error page whenever the URL carried a query string. */
    const exact=await caches.match(e.request);
    if(exact)return exact;
    if(nav){
      const shell=(await caches.match(SHELL_URL))||(await caches.match(ROOT_URL));
      if(shell)return shell;
    }
    return Response.error();
  }));
});
