const V="sobremesa-1797423077",SHELL=["./","index.html","config.js","shim.js","manifest.webmanifest","icon-192.png","icon-512.png","badge-96.png"],STA="sobstatic-v1";
/* polices locales (fonts/, noms de fichiers immuables) : enregistrées une fois dans le cache durable, gardées entre les mises à jour */
const FONTS=["fonts/baloo-2-latin-500-normal.woff2","fonts/baloo-2-latin-600-normal.woff2","fonts/baloo-2-latin-700-normal.woff2","fonts/baloo-2-latin-800-normal.woff2","fonts/baloo-2-latin-ext-500-normal.woff2","fonts/baloo-2-latin-ext-600-normal.woff2","fonts/baloo-2-latin-ext-700-normal.woff2","fonts/baloo-2-latin-ext-800-normal.woff2","fonts/dynapuff-latin-700-normal.woff2","fonts/dynapuff-latin-ext-700-normal.woff2","fonts/figtree-latin-400-normal.woff2","fonts/figtree-latin-500-normal.woff2","fonts/figtree-latin-600-normal.woff2","fonts/figtree-latin-700-normal.woff2","fonts/figtree-latin-800-normal.woff2","fonts/figtree-latin-ext-400-normal.woff2","fonts/figtree-latin-ext-500-normal.woff2","fonts/figtree-latin-ext-600-normal.woff2","fonts/figtree-latin-ext-700-normal.woff2","fonts/figtree-latin-ext-800-normal.woff2","fonts/fraunces-latin-ext-opsz-italic.woff2","fonts/fraunces-latin-ext-opsz-normal.woff2","fonts/fraunces-latin-opsz-italic.woff2","fonts/fraunces-latin-opsz-normal.woff2","fonts/nunito-latin-400-normal.woff2","fonts/nunito-latin-600-normal.woff2","fonts/nunito-latin-700-normal.woff2","fonts/nunito-latin-ext-400-normal.woff2","fonts/nunito-latin-ext-600-normal.woff2","fonts/nunito-latin-ext-700-normal.woff2"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:"reload"})))).then(()=>caches.open(STA).then(c=>Promise.all(FONTS.map(u=>c.match(u).then(m=>m||c.add(u)).catch(()=>{}))))).then(()=>self.skipWaiting()))});
/* supprime toutes les anciennes versions de l'appli (avant : elles s'empilaient à chaque mise à jour) ; les caches durables (voix, clips) sont gardés */
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith("sobremesa-")&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
/* fichiers dont l'URL porte ?v= (traductions, index des voix, moteur de secours, voix du traducteur) : cache durable, gardé entre les mises à jour */
const durable=u=>u.search.indexOf("v=")>=0&&/\/(tr|a|v)\//.test(u.pathname);
function putDurable(r,x){return caches.open(STA).then(c=>c.keys().then(ks=>Promise.all(ks.filter(k=>{const o=new URL(k.url);return o.pathname===new URL(r.url).pathname&&o.search!==new URL(r.url).search}).map(k=>c.delete(k)))).then(()=>c.put(r,x)))}
self.addEventListener("fetch",e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=="GET"||u.origin!==location.origin||r.headers.has("range"))return; // Range : directement au réseau (clips audio) ; le relais IA et les autres sites ne sont jamais mis en cache
  if(r.mode==="navigate"||u.pathname.endsWith("/index.html")||u.pathname.endsWith("config.js")){
    /* réseau d'abord, mais si la connexion traîne (métro, 4G faible) on ouvre la version enregistrée au bout de 8 s */
    /* cache:"no-cache" : on redemande toujours au serveur (sinon le navigateur garde l'ancienne page jusqu'à 10 min) */
    const net=fetch(r.mode==="navigate"?new Request(r.url,{cache:"no-cache",credentials:"same-origin"}):new Request(r,{cache:"no-cache"})).then(x=>{if(x.ok){const c=x.clone();caches.open(V).then(ch=>ch.put(r,c))}return x});
    const cached=()=>caches.match(r).then(m=>m||caches.match("index.html"));
    /* si la copie enregistrée a été affichée, on prévient la page dès que la nouvelle version est arrivée : elle se recharge seule */
    /* waitUntil : garde ce service worker en vie jusqu'à la réponse et au message ; sinon, lors d'une publication, le nouveau
       service worker l'arrêtait en s'activant, la réponse était abandonnée et la page restait sur l'ancienne version (tests/sw_maj.py) */
    e.respondWith(new Promise(ok=>{let done=0,stale=0;const t=setTimeout(()=>cached().then(m=>{if(m&&!done){done=1;stale=1;ok(m)}}),8000);
      e.waitUntil(net.then(x=>{if(!done){done=1;clearTimeout(t);ok(x)}else if(stale&&x.ok&&r.mode==="navigate")return new Promise(w=>setTimeout(w,600)).then(()=>self.clients.matchAll({type:"window"})).then(cs=>cs.forEach(c=>c.postMessage("sob-new")))}).catch(()=>{}));net.catch(()=>cached().then(m=>{if(!done){done=1;clearTimeout(t);ok(m||Response.error())}}))}));return}
  if(u.pathname.indexOf("/a/tv/")>=0||u.pathname.indexOf("/fonts/")>=0||durable(u)){e.respondWith(caches.open(STA).then(c=>c.match(r).then(m=>m||fetch(r).then(x=>{if(x.ok)putDurable(r,x.clone());return x}))));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(x=>{if(x.ok){const c=x.clone();caches.open(V).then(ch=>ch.put(r,c))}return x})));
});
/* rappel quotidien : notification du compagnon (message préparé par l'appli dans le cache « sobprefs ») */
/* rappel quotidien : message préparé par l'appli (cache « sobprefs ») ; « rt.json » = essai demandé il y a moins de 3 min.
   Petite icône (barre d'état) = silhouette blanche transparente ; pas de grande icône à droite (le logo de l'appli est déjà à gauche) */
self.addEventListener("push",e=>{e.waitUntil(caches.open("sobprefs").then(c=>Promise.all([c.match("rp.json").then(r=>r?r.json():null),c.match("rt.json").then(r=>r?r.json():null)]).then(([p,t])=>{
  let body;if(t&&Date.now()-t.t<180000&&t.msg){body=t.msg;c.delete("rt.json")}
  else{const d=new Date(),j=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0"),A=p&&(p.day===j?p.auj:p.lend)||p&&p.msgs,L=A&&A.length?A:["Ta leçon du jour t'attend ! 🔥"];body=L[Math.floor(Math.random()*L.length)]}
  return self.registration.showNotification(p&&p.title||"Sobremesa",{body,badge:"badge-96.png",tag:"sob-rappel",renotify:true})})).catch(()=>self.registration.showNotification("Sobremesa",{body:"Ta leçon du jour t'attend ! 🔥",badge:"badge-96.png",tag:"sob-rappel"})))});
self.addEventListener("notificationclick",e=>{e.notification.close();e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(cs=>{const c=cs.find(x=>x.url.indexOf(self.registration.scope)===0);return c?c.focus():self.clients.openWindow("./")}))});
