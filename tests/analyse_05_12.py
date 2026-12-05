# Corrections du 05/12 soir (analyse « reste-t-il à optimiser ? ») :
# 1. « Passer » sur un exercice oral : l'exercice est remplacé par un exercice sans oral, jamais noté (le seuil 7/10 reste atteignable sans micro).
# 2. Étapes de vocabulaire : plus de clé interne espagnole (Saludos, Comida…) dans les titres ; « Mots 1, 2… » numérotés par thème.
# 3. Aucun mot coupé en plein milieu dans le Profil et l'accueil à 320/360/375 px (fr, en, de, it, pt ; césure avec trait d'union admise).
# 4. Les cartes de notification se posent sous l'en-tête quand il est visible.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/analyse_05_12.py [URL]
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8772/"
R=[]
def ck(n,c,i=""):
    R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:400],flush=True)
def nouveau(b,u,ui="fr",w=375):
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":w,"height":667});pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]))
    if ui!="fr":pg.add_init_script(f"try{{localStorage.setItem('cast_ui','{ui}')}}catch(e){{}}")
    pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof save==='function'&&document.querySelector('.lmcta')",timeout=60000)
    pg.click(".lmcta");pg.wait_for_selector("#u");pg.fill("#u",u);pg.fill("#p","motdepasse1");pg.click("#go");pg.wait_for_selector(".obc",timeout=30000)
    pg.evaluate("()=>{S.lvl=1;delete S.ob;try{tourEnd(1)}catch(e){}save();home()}");pg.wait_for_timeout(500)
    return c,pg,er
CUT=r"""()=>{const out=[];const w=document.createTreeWalker(document.getElementById('app'),NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const p=n.parentElement;if(!p||!p.getClientRects().length)continue;const re=/[^\s-]{4,}/g;let m;
  while(m=re.exec(n.textContent)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);const rs=[...r.getClientRects()].filter(x=>x.width>0);
   if(rs.length>1&&new Set(rs.map(x=>Math.round(x.top))).size>1&&getComputedStyle(p).hyphens!=="auto")out.push(m[0])}}return out}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    c,pg,er=nouveau(b,"an1")
    labs=pg.evaluate("()=>{const o={};for(const l of ['es','ca','va','gl','eu'])for(let L=1;L<=5;L++){S.lang=l;S.lvl=L;PLC=null;build();XDIRTY=1;xens();o[l+L]=pathItems().map(x=>x.lab)}S.lang='es';S.lvl=1;PLC=null;build();return o}")
    bad=[k+":"+x for k,v in labs.items() for x in v if __import__("re").match(r"(Saludos|Comida|Ciudad|Trabajo|Verbos|Números)( \d+)?$",x)]
    ck("aucune étape titrée par une clé interne espagnole (5 langues × A1–C1)",not bad,bad[:8])
    ck("étapes « Mots » numérotées par thème (A1 castillan commence par « Mots 1 »)",labs["es1"][0]=="Mots 1" and "Mots 2" in labs["es1"],labs["es1"][:4])
    # 1. Passer sur un oral
    r=pg.evaluate("""async()=>{const it=pathItems()[0];pstart(it.id);await new Promise(r=>setTimeout(r,300));document.querySelector('.smEn')&&document.querySelector('.smEn').remove();
      let q=null;for(let k=0;k<40;k++){q=mkQ('rep',0);if(q&&q.ty==='rep')break}R.q=q;show();const n0=R.n,ok0=R.ok;
      const b=[...document.querySelectorAll('#app .btn.ghost')].find(e=>/Passer/.test(e.textContent));if(!b)return 'pas de bouton';b.click();await new Promise(r=>setTimeout(r,200));
      return {ty:R.q.ty,eo:TYK[R.q.ty]==='eo',n:R.n-n0,ok:R.ok-ok0,done:!!R.done,msg:!!document.querySelector('#app .q .nlr'),void:!!q.void}}""")
    ck("« Passer » sur « Écoute et répète » : remplacé par un exercice sans oral, non noté, même rang",isinstance(r,dict) and not r["eo"] and r["n"]==0 and r["ok"]==0 and not r["done"] and r["msg"] and r["void"],r)
    r=pg.evaluate("""async()=>{R.mode='test';let q=null;for(let k=0;k<40;k++){q=mkQ('speakF',0);if(q&&q.ty==='speakF')break}R.q=q;R.done=false;let called=0;const a=window.adv;window.adv=function(){called++};try{noSpeak()}finally{window.adv=a}R.mode='lesson';return called}""")
    ck("test de niveau : « Passer » passe la question comme avant",r==1,r)
    # 4. notification sous l'en-tête
    r=pg.evaluate("""async()=>{home();scrollTo(0,0);await new Promise(r=>setTimeout(r,300));document.querySelectorAll('#toasts .toast').forEach(e=>e.remove());toasts(['Objectif du jour atteint ! +10']);await new Promise(r=>setTimeout(r,600));
      const h=document.querySelector('#app>header').getBoundingClientRect(),t=document.querySelector('#toasts .toast').getBoundingClientRect();return {h:Math.round(h.bottom),t:Math.round(t.top)}}""")
    ck("notification sous l'en-tête visible",r["t"]>=r["h"],r)
    ck("aucune erreur JS",not er,er);c.close()
    # 3. mots coupés
    for ui in ["fr","en","de","it","pt"]:
        c,pg,er=nouveau(b,"an"+ui,ui,320);cut=[]
        for w in [320,360,375]:
            pg.set_viewport_size({"width":w,"height":667})
            for f in ["prog()","home()"]:
                pg.evaluate(f);pg.wait_for_timeout(400);cut+=[f"{w}:{x}" for x in pg.evaluate(CUT)]
        ck(f"interface {ui} : aucun mot coupé sans trait d'union (Profil, accueil)",not cut,cut[:6]);c.close()
    b.close()
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
