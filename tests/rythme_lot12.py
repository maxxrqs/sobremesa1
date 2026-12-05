# Rythme et célébrations (lots 1 et 2 de l'audit du 05/12) : rien ne passe ni ne se ferme seul, une célébration à la fois.
# Usage : python3 tests/rangesrv.py 8774 .  puis  python3 tests/rythme_lot12.py [URL]
import sys,re
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:500],flush=True)
H=open(__file__.replace("rythme_lot12.py","anim_lot3.py"),encoding="utf-8").read().split('H=r"""')[1].split('"""')[0]
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(service_workers="block",viewport={"width":375,"height":667});pg=c.new_page()
  er=[];pg.on("pageerror",lambda e:er.append(str(e)));pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate;ev(H)
  # R1-R3 : leçon, bonne réponse, astuce, oral faux : un bouton Continuer, rien ne passe seul
  r=ev("""async()=>{LES_('es');await W_(600);const o=document.querySelector('.smEn button');if(o)o.click();await W_(800);const out=[];
      for(const [g,ty] of [[true,null],[true,'speak'],[.5,'speak'],[false,'speak']]){const q=R.q;if(ty)q.ty=ty;const n0=R.n;fin(g,q.es||q.sol||'x',null);await W_(400);
        const btn=!!document.querySelector('#fb .btn');await W_(5200);out.push({g,ty,btn,stay:R.n===n0});adv();await W_(900)}return out}""")
  ck("leçon : bouton « Continuer » après chaque correction (juste, orale, à moitié, fausse) et rien ne passe seul en 5,6 s",all(x["btn"] and x["stay"] for x in r),r)
  # R5 : « Nouveau niveau ! » reste jusqu'au toucher
  r=ev("""async()=>{SMAO.lvUp(3);await W_(10000);const a=!!document.querySelector('.smLv');document.querySelector('.smLv').click();await W_(500);return {a,b:!!document.querySelector('.smLv')}}""")
  ck("« Nouveau niveau ! » reste affiché après 10 s et se ferme d'un toucher",r["a"] and not r["b"],r)
  # Lot 2 : une seule carte de notification
  r=ev("""async()=>{document.querySelectorAll('#toasts .toast').forEach(e=>e.remove());toasts(['Quête A','Quête B','Quête C']);await W_(300);toasts(['Quête D']);await W_(200);
      const t=[...document.querySelectorAll('#toasts .toast')].filter(e=>!e.dataset.out);return {n:t.length,l:t[0]?t[0].querySelectorAll('.tl').length:0,txt:t[0]?t[0].textContent:''}}""")
  ck("notifications : une seule carte, les suivantes s'y ajoutent en ligne",r["n"]==1 and r["l"]==4 and "Quête D" in r["txt"],r)
  # Lot 2 : unité débloquée après le ticket, notifications après sa fermeture
  r=ev("""async()=>{document.querySelectorAll('#toasts .toast').forEach(e=>e.remove());const q0=window.qTick,u0=window.unitUnlocked;
      window.qTick=function(){S.nt=(S.nt||[]).concat(['Quête test · +5']);return q0.apply(this,arguments)};window.unitUnlocked=()=>({title:'🍽️ Comer fuera',n:2});
      try{END_(8,true,40)}finally{window.qTick=q0;window.unitUnlocked=u0}
      await W_(1000);const early=!!document.getElementById('unl');await W_(2000);const late=!!document.getElementById('unl'),t1=document.querySelectorAll('#toasts .toast').length;
      unitClose();await W_(900);return {early,late,t1,t2:document.querySelectorAll('#toasts .toast').length}}""")
  ck("fin de série : « Unité débloquée » attend la fin du ticket, puis les notifications attendent sa fermeture",(not r["early"]) and r["late"] and r["t1"]==0 and r["t2"]>=1,r)
  ck("aucune erreur JavaScript",not er,er[:3])
  b.close()
s=open(__file__.replace("tests/rythme_lot12.py","castellano.html") if "tests/" in __file__ else "castellano.html",encoding="utf-8").read()
ck("code : plus de minuterie d'avance dans la leçon, les situations, l'immersion ni de fermeture du niveau",not re.search(r"dl=tp\?7000|scnNext\(\)\},1600|good\?1300:4500|setTimeout\(close,9000\)",s))
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
