# Rappel quotidien côté appli (13/12) : réglage dans le Profil, « jour fait » = objectif du jour atteint,
# messages préparés pour le service worker (XP restants, révisions dues, interface traduite), choix du message par sw.js.
# Usage : python3 tests/rappel_app.py URL   (serveur : python3 tests/rangesrv.py 8774 .)
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:500],flush=True)
# sw.js exécuté avec un faux « self » : on récupère le gestionnaire push et la notification affichée
SWRUN=r"""async(src)=>{const H={},N=[];const self={addEventListener:(t,f)=>{H[t]=f},registration:{showNotification:(t,o)=>{N.push({t,o});return Promise.resolve()},scope:location.href},
  skipWaiting:()=>0,clients:{claim:()=>0}};try{new Function("self","caches",src)(self,caches)}catch(e){}
  let w;H.push({waitUntil:p=>{w=p}});await w;return N[0]}"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block");pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate
    sw=pg.request.get(BASE+"sw.js").text()
    ev("()=>{UI='fr';S.lang='es';S.lvl=2;S.ob=0;build();save();window.SOB_PUSH='https://rappel.test';window.POSTS=[];"
       "window.rpSub=async()=>({toJSON:()=>({endpoint:'https://fcm.googleapis.com/x'})});"
       "window.rpPost=async(p,b)=>{POSTS.push(p);return{ok:true}}}")
    # ---------- Profil ----------
    r=ev("()=>{delete S.rp;setg('obj');const b=document.getElementById('rpbox'),o=document.querySelector('#app .obgs');"
         "return{box:!!b,after:!!(o&&o.nextElementSibling===b),opts:b?[...b.querySelectorAll('#rph option')].map(x=>+x.value):[],txt:b?b.textContent:''}}")
    ck("Paramètres › Objectif et rappel : réglage du rappel juste sous l'objectif du jour",r["box"] and r["after"],r)
    ck("heures proposées de 6 h à 23 h, 19 h par défaut",r["opts"]==list(range(6,24)) and ev("()=>+document.getElementById('rph').value")==19,r["opts"])
    ck("bouton « Activer le rappel »","Activer le rappel" in r["txt"],r["txt"])
    r=ev("()=>{S.rp={h:8};rpRe();return{h:+document.getElementById('rph').value,t:document.getElementById('rpbox').textContent}}")
    ck("activé : heure choisie affichée, « Envoyer un essai » et « Désactiver »",r["h"]==8 and "Envoyer un essai" in r["t"] and "Désactiver" in r["t"],r)
    ck("sans relais configuré : pas de réglage du rappel",ev("()=>{const s=SOB_PUSH;SOB_PUSH='';document.getElementById('app').innerHTML='';setg('obj');const x=!document.getElementById('rpbox');SOB_PUSH=s;return x}"))
    # ---------- jour fait = objectif atteint ----------
    r=ev("""async()=>{S.rp={h:19};S.goal=100;S.gv=2;S.last=dayK();S.dx={d:dayK(),x:40};POSTS.length=0;await rpSeen();await new Promise(r=>setTimeout(r,50));const a=POSTS.slice(),d1=rpDone();
      S.dx.x=120;POSTS.length=0;await rpSeen();await new Promise(r=>setTimeout(r,50));return{a,d1,b:POSTS.slice(),d2:rpDone()}}""")
    ck("objectif non atteint : pas de « vu » envoyé (le rappel partira)",r["a"]==[] and r["d1"] is False,r)
    ck("objectif atteint : « vu » envoyé (pas de rappel aujourd'hui)",r["b"]==["/seen"] and r["d2"] is True,r)
    # ---------- messages préparés ----------
    r=ev("""async()=>{S.dx={d:dayK(),x:40};S.sr={'w:a':{b:1,d:dayN()-1,m:1,p:1,c:[1],n:1,s:dayN()-2}};await rpPrefs();
      const P=await (await (await caches.open('sobprefs')).match('rp.json')).json();return P}""")
    ck("jour même, leçon commencée : « Plus que 60 XP »",any("60 XP" in m for m in r["auj"]) and r["day"]==ev("()=>rpDay()"),r["auj"])
    ck("jour suivant : objectif complet (100 XP) rappelé",any("100 XP" in m for m in r["lend"]) and not any("60 XP" in m for m in r["lend"]),r["lend"])
    ck("formules variées du compagnon (≥ 4) le jour suivant",len(r["lend"])>=5,len(r["lend"]))
    ck("révisions dues mentionnées",any("Révisions" in m for m in r["lend"]),r["lend"])
    # ---------- service worker ----------
    n=ev(SWRUN,sw);ck("sw.js : le jour même, message tiré de « auj »",n and n["o"]["body"] in r["auj"],n)
    ev("""async()=>{const c=await caches.open('sobprefs'),P=await (await c.match('rp.json')).json();P.day='2000-01-01';await c.put('rp.json',new Response(JSON.stringify(P)))}""")
    n=ev(SWRUN,sw);ck("sw.js : un autre jour, message tiré de « lend »",n and n["o"]["body"] in r["lend"],n)
    ck("pas de grande icône à droite, petite icône = silhouette dédiée",n and "icon" not in n["o"] and n["o"].get("badge")=="badge-96.png",n)
    r2=ev("""async()=>{S.rp={h:20};window.rpPost=async()=>({ok:true});await rpTest();const t=await (await (await caches.open('sobprefs')).match('rt.json')).json();return t}""")
    n=ev(SWRUN,sw);ck("essai : message d'essai clair (heure, compagnon), puis retiré",n and n["o"]["body"]==r2["msg"] and "20 h" in r2["msg"] and ev("async()=>!(await (await caches.open('sobprefs')).match('rt.json'))"),[n,r2])
    n=ev(SWRUN,sw);ck("après l'essai : de nouveau un message de rappel",n and n["o"]["body"]!=r2["msg"],n)
    P0=ev("""async()=>{S.dx={d:dayK(),x:150};await rpPrefs();return await (await (await caches.open('sobprefs')).match('rp.json')).json()}""")
    ck("objectif déjà atteint : jamais « Encore 0 XP »",not any("0 XP" in m for m in P0["auj"]) and any("atteint" in m for m in P0["auj"]),P0["auj"])
    ev("async()=>{await (await caches.open('sobprefs')).delete('rp.json')}")
    n=ev(SWRUN,sw);ck("sw.js : sans préférences, message de secours",n and "leçon" in n["o"]["body"],n)
    # ---------- interface traduite ----------
    for l,w in [("en","goal"),("de","Tagesziel"),("it","obiettivo"),("pt","objetivo")]:
        ev(f"()=>new Promise(r=>trLoad('{l}').then(()=>{{UI='{l}';r()}}))")
        P=ev("async()=>{await rpPrefs();return await (await (await caches.open('sobprefs')).match('rp.json')).json()}")
        allm=P["auj"]+P["lend"]
        ck(f"messages en {l}",any(w in m for m in allm) and not any("objectif" in m or "Révisions" in m for m in allm),allm)
    ck("aucune erreur JS",not errs,errs)
    b.close()
print(f"\n{sum(R)}/{len(R)} OK");sys.exit(0 if all(R) else 1)
