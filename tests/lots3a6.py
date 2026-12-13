# Lots 3 à 6 de l'audit rythme et clarté (choix de Max du 05/12) : leçon à une seule mascotte, en-tête (série sur le compte),
# carte d'accueil (grenouille en bas), profil en tableau de bord, glissement entre onglets. Usage : python3 tests/lots3a6.py URL
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:500],flush=True)
H=r"""
window.LES_=(lang)=>{S.lang=lang||'es';S.lvl=1;S.ob=0;PLC=null;build();XDIRTY=1;xens();S.sr={};S.sc={};S.cns={};S.pthAll=1;home();
  const id=pathItems().find(x=>!x.test&&pathPlan().map[x.id].nw&&pathPlan().map[x.id].ws).id;pstart(id);if(DISC)discGo();return id};
window.W_=ms=>new Promise(r=>setTimeout(r,ms||30));0;
"""
def ov(pg,a,b):
  return pg.evaluate("""([a,b])=>{const x=document.querySelector(a),y=document.querySelector(b);if(!x||!y)return -1;const r=x.getBoundingClientRect(),s=y.getBoundingClientRect();
    return Math.max(0,Math.min(r.right,s.right)-Math.max(r.left,s.left))*Math.max(0,Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top))}""",[a,b])
with sync_playwright() as p:
  b=p.chromium.launch()
  for w,h in [(375,667),(320,568)]:
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":w,"height":h});pg=c.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof S==='object'&&typeof prog==='function'",timeout=60000);pg.evaluate(H);T=f" ({w} px)"
    # lot 3
    r=pg.evaluate("""async()=>{LES_('es');await W_(500);const g=document.querySelector('.smEn button');if(g)g.click();await W_(700);
      FXS=5;let q=R.q;fin(true,q.es||q.sol||'',q.key);await W_(400);const ok={mas:[...document.querySelectorAll('#app .mas')].filter(e=>e.getBoundingClientRect().width>0).length,hd:(document.querySelector('#fb .fbm>div>span')||{textContent:''}).textContent,live:!!document.querySelector('#app>.lm .mas')};
      adv();await W_(900);q=R.q;q._smRv=1;FXS=0;fin(false,q.es||q.sol||'x',q.key);await W_(400);adv&&0;
      return {ok,ko:{mas:[...document.querySelectorAll('#app .mas')].filter(e=>e.getBoundingClientRect().width>0).length,st:document.querySelectorAll('#app .smRv').length,hd:(document.querySelector('#fb .fbm>div>span')||{textContent:''}).textContent}}}""")
    KO=["Pas tout à fait.","Pas cette fois.","Pas encore.","Ce n'est pas ça."]  # lot 7 : formules variées
    ck("lot 3"+T+" : une seule mascotte visible en leçon (bonne réponse et erreur), correction sans « ¡Muy bien! », aucun tampon",r["ok"]["mas"]==1 and r["ok"]["live"] and "Muy bien" not in r["ok"]["hd"] and r["ko"]["mas"]==1 and r["ko"]["st"]==0 and r["ko"]["hd"] in KO,r)
    # lot 4
    pg.evaluate("()=>{S.streak=365;S.best=365;S.last=new Date().toDateString();setMode('cl')}");pg.wait_for_timeout(900)
    r=pg.evaluate("""()=>{const s=document.querySelector('header .sel'),k=document.querySelector('header .avw .stk.stkB');return {k:!!k&&k.getBoundingClientRect().width>0,txt:k?k.textContent.trim():'',clip:s.scrollWidth>s.clientWidth+2,hx:document.documentElement.scrollWidth>innerWidth+1,old:document.querySelectorAll('header .stats>.stk').length}}""")
    ck("lot 4a"+T+" : plus de flamme de série sur le bouton du compte (retirée à la demande de Max le 05/12), sélecteur non coupé",not r["k"] and not r["hx"] and r["old"]==0,r)
    ck("lot 4b retiré"+T+" : la grenouille de l'accueil est de nouveau en haut à droite, de travers",pg.evaluate("()=>{const m=document.querySelector('.sthero .stmas'),h=document.querySelector('.sthero');if(!m||!h)return false;const r=m.getBoundingClientRect(),q=h.getBoundingClientRect();return r.top<q.top+10&&r.right>q.right-20&&/rotate|matrix/.test(getComputedStyle(m).transform)}"))
    # lot 5
    r=pg.evaluate("""async()=>{S.sk={};S.xh={};prog('p');await W_(300);return {grid:document.querySelectorAll('#app .adgrid,#app .adt').length,rings:document.querySelectorAll('#app .smSkG [data-sk]').length,no:document.querySelectorAll('#app .smSkG .smSkNo').length,pc:/%/.test((document.querySelector('#app .smSkG')||{}).textContent||''),cal:document.querySelectorAll('#app .cal .cd').length,empty:!!document.querySelector('#app .smWkE'),svg:!!document.querySelector('#app .q>svg'),seg:[...document.querySelectorAll('#app .seg button')].map(b=>Math.round(b.getBoundingClientRect().height))}}""")
    ck("lot 5"+T+" : compétences une seule fois (4 anneaux « À évaluer », pas de « 50 % »), semaine en cours, ni graphique vide ni message d'attente (retiré le 13/12), onglets sur une ligne",r["grid"]==0 and r["rings"]==4 and r["no"]==4 and not r["pc"] and r["cal"]==7 and not r["empty"] and not r["svg"] and max(r["seg"])<70,r)
    # lot 6
    pg.evaluate("setMode('cl')");pg.wait_for_timeout(700)
    # refonte du 05/12 : l'onglet s'allume tout de suite, l'écran affiché s'efface lui-même (plus de copie), le nouvel écran est construit à l'image suivante
    pg.click(".bnav button:nth-child(4)");r0=pg.evaluate("[...document.querySelectorAll('#app>*:not(header):not(nav)')].some(e=>e.getAnimations().length>0)");pg.wait_for_timeout(120);r1=pg.evaluate("({old:true,dir:document.documentElement.dataset.tdir||'',on:!!document.querySelector('.bnav button:nth-child(4).on')})");r1["old"]=r0
    # 05/12 : aucune seconde entrée (smIn) ne doit rejouer après le glissement, sinon l'écran clignote
    r2=pg.evaluate("""async()=>{let re=0;const t0=performance.now();await new Promise(r=>{const f=()=>{if([...document.querySelectorAll('#app>*')].some(e=>e.getAnimations().some(a=>a.animationName==='smIn')))re=1;performance.now()-t0<1300?requestAnimationFrame(f):r()};f()});
      return {old:[...document.querySelectorAll('#app>*')].filter(e=>getComputedStyle(e).opacity!=='1').length+re,dir:document.documentElement.dataset.tdir||''}}""")
    pg.click(".bnav button:nth-child(1)");pg.wait_for_timeout(120);r3=pg.evaluate("document.documentElement.dataset.tdir||''");pg.wait_for_timeout(900)
    ck("lot 6"+T+" : vers Profil l'écran glisse dans un sens, retour dans l'autre, l'onglet s'allume au toucher, l'ancien écran s'efface sans rester masqué",r1=={"old":True,"dir":"f","on":True} and r2=={"old":0,"dir":""} and r3=="b",(r1,r2,r3))
    # écran d'entrée : le 1er exercice ne se voit pas pendant l'ouverture du disque (05/12)
    pg.evaluate("setMode('cl')");pg.wait_for_timeout(700);pg.click(".sthero .stgo",no_wait_after=True)
    r=pg.evaluate("async()=>{const out=[];for(const t of [20,120,250]){await new Promise(z=>setTimeout(z,t-(out.length?[20,120,250][out.length-1]:0)));const q=document.querySelector('#app .q');out.push([!!document.querySelector('.smEn'),q?getComputedStyle(q).visibility:'none',!!document.querySelector('.smEnBg')])}await new Promise(z=>setTimeout(z,900));const q=document.querySelector('#app .q');out.push([!!document.querySelector('.smEnBg'),q?getComputedStyle(q).visibility:'none',document.documentElement.dataset.smenop||'']);return out}")
    ck("entrée de leçon"+T+" : l'exercice reste caché tant que l'écran « C'est parti ! » s'ouvre, puis le voile est retiré",all(x[0] and x[1]=="hidden" and x[2] for x in r[:3]) and r[3]==[False,"visible",""],r)
    ck("aucune erreur JavaScript"+T,not errs,errs[:3]);c.close()
  c=b.new_context(service_workers="block",viewport={"width":375,"height":667},reduced_motion="reduce");pg=c.new_page();pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof S==='object'&&typeof prog==='function'",timeout=60000)
  pg.evaluate("setMode('cl')");pg.wait_for_timeout(500);pg.click(".bnav button:nth-child(4)")
  ck("lot 6 : rien en mode « réduire les animations »",pg.evaluate("!document.querySelector('.smTabOld')&&!document.documentElement.dataset.tdir"))
  b.close()
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
