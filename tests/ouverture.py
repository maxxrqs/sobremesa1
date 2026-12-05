# Ouverture rapide : l'accueil de la dernière visite (image figée sob_snap) s'affiche dès le début du chargement,
# puis le vrai accueil le remplace sans rien bouger ; un toucher pendant l'image est rejoué ; jamais d'image d'un autre compte ni après déconnexion.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/ouverture.py [URL]
import sys,json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8772/"
R=[]
def ck(n,c,i=""):
    R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:400],flush=True)
REG="""async(u)=>{auth('reg');await new Promise(r=>setTimeout(r,200));document.getElementById('u').value=u;document.getElementById('p').value='motdepasse1';
 await sub('reg');await new Promise(r=>setTimeout(r,800));S.lvl=1;delete S.ob;S.lang='es';save();home();await new Promise(r=>setTimeout(r,2600))}"""
# relevé au moment où la page a fini d'être lue (avant le premier vrai écran) : l'image figée est-elle là ?
SEEN="""document.addEventListener('DOMContentLoaded',()=>{const a=document.getElementById('app');window.__snapAtDcl=!!(a&&a.classList.contains('sm-snap')&&a.querySelector('.pn'));
 const sp=document.getElementById('splash');window.__splashHidden=!!(sp&&sp.style.display==='none');
 if(window.__TAP__&&window.__snapAtDcl){const b=[...a.querySelectorAll('.sthero button,.sthero .btn')].find(x=>x.getBoundingClientRect().height>0);if(b){const r=b.getBoundingClientRect();window.__tapTxt=b.textContent;
  document.dispatchEvent(new PointerEvent('pointerdown',{clientX:r.x+r.width/2,clientY:r.y+r.height/2,bubbles:true}))}}})"""
with sync_playwright() as p:
    b=p.chromium.launch()
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":375,"height":667});pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]))
    pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof save==='function'",timeout=60000)
    ck("sans image : pas de classe sm-snap au premier chargement",pg.evaluate("!document.querySelector('#app.sm-snap')"))
    pg.evaluate(REG,"ouv1")
    sn=pg.evaluate("JSON.parse(localStorage.getItem('sob_snap')||'null')")
    ck("accueil enregistré pour la prochaine ouverture (compte, langue d'interface, contenu du parcours)",sn and sn["u"]=="ouv1" and ".pn" not in sn["h"] and 'class="pn' in sn["h"] and sn["v"]==1,sn and {k:sn[k] for k in sn if k!="h"})
    ref=pg.evaluate("document.getElementById('app').innerText")
    pg.add_init_script(SEEN);pg.reload();pg.wait_for_function("()=>document.querySelector('#app .pn')&&!document.querySelector('#app.sm-snap')",timeout=60000);pg.wait_for_timeout(1500)
    ck("réouverture : accueil figé visible avant la fin de la lecture de la page, écran de chargement masqué",pg.evaluate("window.__snapAtDcl&&window.__splashHidden"))
    ck("réouverture : vrai accueil en place, même texte que l'image",pg.evaluate("document.getElementById('app').innerText")==ref)
    ck("réouverture : l'image a bien été remplacée (pas d'accueil figé restant, clics actifs)",pg.evaluate("getComputedStyle(document.getElementById('app')).pointerEvents!=='none'"))
    ck("aucune erreur JS",not er,er)
    # toucher pendant l'image figée : rejoué sur le vrai bouton
    pg.add_init_script("window.__TAP__=1");pg.reload();pg.wait_for_timeout(5000)
    ck("toucher sur « C'est parti ! » pendant l'image : rejoué, la leçon s'ouvre",pg.evaluate("window.__tapTxt&&(SCR!=='home'||!document.querySelector('#app .pn')||!!document.querySelector('.smEn'))"),pg.evaluate("[window.__snapAtDcl,window.__tapTxt,SCR]"))
    c.close()
    # autre compte mémorisé : pas d'image
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":375,"height":667});pg=c.new_page();pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof save==='function'",timeout=60000)
    pg.evaluate(REG,"ouv2")
    pg.add_init_script("try{const s=JSON.parse(localStorage.getItem('sob_snap'));if(s&&s.u==='ouv2'){s.u='quelquun';localStorage.setItem('sob_snap',JSON.stringify(s))}}catch(e){}");pg.add_init_script(SEEN);pg.reload();pg.wait_for_function("()=>document.querySelector('#app .pn')",timeout=60000)
    ck("image d'un autre compte : jamais affichée",pg.evaluate("!window.__snapAtDcl"))
    pg.wait_for_timeout(2500);pg.evaluate("()=>{S.lvl=1;home()}");pg.wait_for_timeout(2500);pg.evaluate("()=>{if(document.visibilityState)localStorage.getItem('sob_snap')||dispatchEvent(new Event('pagehide'))}");pg.evaluate("()=>logout()");pg.wait_for_timeout(500)
    ck("déconnexion : image effacée",pg.evaluate("localStorage.getItem('sob_snap')===null"))
    pg.reload();pg.wait_for_function("()=>document.querySelector('.ldp')",timeout=60000)
    ck("après déconnexion : page d'accueil publique, sans image",pg.evaluate("!window.__snapAtDcl"))
    c.close();b.close()
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
