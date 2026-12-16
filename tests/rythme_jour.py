# Rythme de la journée (13/12) : objectifs du jour en XP cohérents avec ce que rapporte une étape, conseil de s'arrêter une fois
# l'objectif atteint (fin d'étape et accueil, sans rien imposer), révision de la dernière séance proposée au retour après une nuit
# (autre jour passé 4 h ou 8 h d'écart), pas au retour 3 h plus tard.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/rythme_jour.py http://127.0.0.1:8772/ [page]
import sys,os,statistics as st
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
src=open(os.path.join(os.path.dirname(__file__),"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:600],flush=True)
STEP=r"""(pr)=>{const it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));const st=pathPlan().map[it.id];if(st.sit){IM=null;pstart(it.id);if(IM){IM.n=8;IM.ok=6;imEnd()}return {sit:1}}
  DISC=null;R={mode:'x'};pstart(it.id);if(DISC)discGo();if(document.querySelector('.cns'))consSkip(it.id),DISC&&discGo();const x0=S.xp||0;let g=0;
  while(R&&R.mode==='lesson'&&R.q&&R.n<10&&g++<12){const q=R.q;if(q.p2)p2LSkip();else{R.done=false;fin(Math.random()<pr,q.sol||'',q.key||null)}R.n++;next()}
  return {xp:(S.xp||0)-x0,id:it.id}}"""
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_context(service_workers="block",locale="fr-FR").new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H)
  # 1. objectifs recalés, anciens réglages convertis
  r=pg.evaluate("()=>{const o={};for(const v of [30,60,100,150,null,900]){S.gv=undefined;S.goal=v;o[String(v)]=goal()}const o4={};for(const v of [150,300,500,800,900]){S.gv=2;S.goal=v;o4[String(v)]=goal()}S.gv=undefined;S.goal=150;goal();const o2=goal();goalSet(250);const o3=goal();return {o,o2,o3,o4}}")
  ck("objectifs : anciens réglages convertis une fois (16/12 : 150→250, 300→400, 500→650, 800→1000, défaut 650 ; avant 13/12 : 30→250, 150→1000)",r["o"]=={"30":250,"60":400,"100":650,"150":1000,"null":650,"900":900} and r["o4"]=={"150":250,"300":400,"500":650,"800":1000,"900":900} and r["o2"]==1000 and r["o3"]==250,r)
  # 2. XP réel par étape (A1 et B1, deux profils) : l'objectif « Sérieux » (15 min) demande 4 à 9 étapes
  xs=[]
  for L,pr in [(1,.7),(1,.9),(3,.7),(3,.9)]:
    pg.evaluate("([L])=>{SEED_(3+L);S.dsd={};CLR_('es',L);S.dx=null;S.gv=3;S.goal=900}",[L])
    for _ in range(8):
      v=pg.evaluate(STEP,pr)
      if "xp" in v:xs.append(v["xp"])
  med=st.median(xs);ck(f"une étape rapporte en médiane {med:.0f} XP : « Sérieux » (650 XP, 20 min) = {650/med:.1f} étapes, « Tranquille » (250 XP, 10 min) = {250/med:.1f}, « Intensif » (1000 XP, 35 min) = {1000/med:.1f}",6<=650/med<=11 and 2<=250/med<=4.5 and 9<=1000/med<=17,xs)
  # 3. fin d'étape qui fait franchir l'objectif : conseil de s'arrêter, les boutons pour continuer restent
  r=pg.evaluate("(STEP)=>{SEED_(9);S.dsd={};CLR_('es',1);S.gv=3;S.goal=250;S.dx={d:new Date().toDateString(),x:240};const f=eval(STEP);f(.9);const b=document.querySelector('#app .q.end.win');return {card:!!document.querySelector('.rtg'),txt:(document.querySelector('.rtg')||{}).innerText||'',btns:[...document.querySelectorAll('#app .q.end button')].map(x=>x.innerText.trim()),scr:R&&R.mode}}",STEP)
  ck("objectif franchi en fin d'étape : conseil de s'arrêter pour aujourd'hui (sommeil), « Terminer pour aujourd'hui » + boutons pour continuer",r["card"] and "nuit" in r["txt"] and "Terminer pour aujourd'hui" in r["btns"] and len(r["btns"])>=2,r)
  r=pg.evaluate("(STEP)=>{S.dx={d:new Date().toDateString(),x:20};S.gv=3;S.goal=400;const f=eval(STEP);f(.9);return !!document.querySelector('.rtg')}",STEP)
  ck("objectif non atteint : pas de conseil d'arrêt",not r)
  # 4. accueil, objectif atteint : bandeau de repos, révision facultative, parcours toujours ouvert
  r=pg.evaluate("()=>{S.gv=3;S.goal=250;S.dx={d:new Date().toDateString(),x:300};S.lsn=null;home();const t=(document.querySelector('.rtb')||{}).innerText||'';return {t,cur:!!document.querySelector('.pn.cur'),mode:R&&R.mode}}")
  ck("accueil après l'objectif : rappel de s'arrêter, révision légère facultative, parcours toujours accessible, rien ne démarre seul",("demain" in r["t"]) and "facultatif" in r["t"] and r["cur"],r)
  # 5. retour : pas 3 h plus tard le même jour, oui après une nuit ; « Plus tard » respecté ; la révision reprend la dernière séance
  r=pg.evaluate("""(STEP)=>{SEED_(21);S.dsd={};CLR_('es',1);S.dx=null;S.gv=3;S.goal=900;const f=eval(STEP);OFF_=0;
     const base=new Date();base.setHours(10,0,0,0);OFF_=base.getTime()-window._dn();f(.8);f(.8);const keys=S.lsn.k.slice();
     OFF_+=3*36e5;home();const p3=!!document.querySelector('.rtb')&&/Bon retour/.test(document.querySelector('.rtb').innerText),d3=lsnDue();
     OFF_+=21*36e5;home();const pN=!!document.querySelector('.rtb')&&/Bon retour/.test(document.querySelector('.rtb').innerText);
     const t0=performance.now();lsnGo();const qk=[];let g=0;while(R&&R.q&&R.n<10&&g++<12){qk.push(R.q.key);R.done=false;fin(true,R.q.sol||'',R.q.key);R.n++;next()}
     const inLr=qk.filter(k=>keys.includes(k)).length;home();const after=lsnDue();
     OFF_+=24*36e5;home();const pLater=lsnDue();lsnLater();const pL2=lsnDue();
     return {nk:keys.length,p3,d3,pN,qk:qk.length,inLr,after,pLater,pL2}}""",STEP)
  ck("retour 3 h plus tard le même jour : pas de révision proposée",not r["p3"] and not r["d3"],r)
  ck("retour le lendemain : « Bon retour ! » et révision de la dernière séance proposée en premier",r["pN"],r)
  ck("révision du retour : 10 questions, toutes les notions de la dernière séance d'abord (6 au moins si elle en a plus)",r["qk"]==10 and r["inLr"]>=min(6,r["nk"]),r)
  ck("après la révision, plus de proposition le même jour ; « Plus tard » la retire",not r["after"] and not r["pL2"],r)
  # 6. (15/12) une révision proposée reste due tant qu'elle n'est pas faite
  r=pg.evaluate("""(STEP)=>{SEED_(23);S.dsd={};CLR_('es',1);S.dx=null;S.gv=3;S.goal=900;S.lsn=null;const f=eval(STEP);
     const base=new Date();base.setHours(10,0,0,0);OFF_=base.getTime()-window._dn();f(.8);f(.8);const keys=S.lsn.k.slice();
     OFF_+=24*36e5;home();const j1=lsnDue();
     OFF_+=24*36e5;home();const j2=lsnDue();
     lsnLater();const lat=lsnDue();OFF_+=24*36e5;home();const j3=lsnDue();
     lsnGo();R.done=false;fin(true,R.q.sol||'',R.q.key);R.n++;next();home();const quit=lsnDue(),left=lsnKeys().length;
     OFF_+=2*36e5;f(.8);home();const nv=lsnDue(),old=keys.filter(k=>lsnKeys().includes(k)).length;
     lsnGo();let g=0;while(R&&R.mode==='lesson'&&R.q&&R.n<10&&g++<15){R.done=false;fin(true,R.q.sol||'',R.q.key);R.n++;next()}
     home();const done=lsnDue();
     return {nk:keys.length,j1,j2,lat,j3,quit,left,nv,old,done}}""",STEP)
  ck("sans rien faire, la révision reste proposée le surlendemain",r["j1"] and r["j2"],r)
  ck("« Plus tard » la cache pour la journée seulement",not r["lat"] and r["j3"],r)
  ck("ouvrir la révision puis la quitter : elle reste proposée",r["quit"] and r["left"]>=r["nk"]-1,r)
  ck("une nouvelle séance n'efface pas la révision en attente (anciennes notions gardées)",r["nv"] and r["old"]>=r["nk"]-1,r)
  ck("révision terminée : plus proposée le même jour",not r["done"],r)
  # 7. (15/12) révision imposée avant l'étape suivante : 10 questions après une courte absence, 5 + « Passer » après 7 jours
  G=r"""([STEP,days,skip])=>{SEED_(31);S.dsd={};CLR_('es',1);S.dx=null;S.gv=3;S.goal=900;S.lsn=null;const f=eval(STEP);
     const base=new Date();base.setHours(10,0,0,0);OFF_=base.getTime()-window._dn();f(.8);f(.8);OFF_+=days*24*36e5;home();window.GDMAN_=1;
     const it=()=>pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null)),id=it().id;R={mode:'x'};pstart(id);
     const c=document.querySelector('.gdc'),card=c?c.innerText:'',sk=!!document.querySelector('.lsk');
     if(skip){lsnSkip(id);window.GDMAN_=0;return {card,sk,pid:R&&R.pid,id}}
     gdGo();const lr=!!(R&&R.lr),nq=R&&R.nq;let g=0,n=0;while(R&&R.mode==='lesson'&&R.q&&R.n<(R.nq||10)&&g++<15){R.done=false;fin(true,R.q.sol||'',R.q.key);R.n++;n++;next()}
     const bg=document.querySelector('.big'),big=bg?bg.innerText.replace(/^\d+/,(bg.querySelector('.cu')||{dataset:{}}).dataset.to):'';R={mode:'x'};pstart(id);const again=!!document.querySelector('.gdc')&&!R.pid;
     window.GDMAN_=0;return {card,sk,lr,nq,n,big,again}}"""
  r=pg.evaluate(G,[STEP,1,False])
  ck("absence courte : carte « petite révision » avant l'étape, sans « Passer », 10 questions puis l'étape s'ouvre (une fois par jour)",r["card"] and not r["sk"] and r["lr"] and r["n"]==10 and "/10" in r["big"] and not r["again"],r)
  r=pg.evaluate(G,[STEP,8,False])
  ck("absence de 7 jours ou plus : ton accueillant, « Passer » discret, 5 questions affichées sur 5",r["card"] and r["sk"] and r["nq"]==5 and r["n"]==5 and "/5" in r["big"] and not r["again"],r)
  r=pg.evaluate(G,[STEP,8,True])
  ck("« Passer » ouvre directement l'étape",r["pid"]==r["id"],r)
  ck("aucune erreur JS",not er,er)
  b.close()
print(f"{sum(R)} / {len(R)} OK");sys.exit(0 if all(R) else 1)
