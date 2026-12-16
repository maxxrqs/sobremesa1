# Parcours guidé (13/12, demande de Max) : annonce des notions, rappel de l'étape précédente, mise en situation obligatoire
# toutes les 2 étapes de nouveautés (dialogue avec un personnage, message à trous, réponse à remettre dans l'ordre, écoute),
# validée à 7/10 (« On ressaye ? » sinon), messages variés et traduits, progression acquise conservée.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/parcours_guide.py http://127.0.0.1:8772/ [page]
import sys,os,json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
src=open(os.path.join(os.path.dirname(__file__),"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# joue l'étape courante du parcours (cartes de guidage et découvertes ouvertes à la main, réponses justes avec probabilité pr)
STEP=r"""(pr)=>{const it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));const st=pathPlan().map[it.id];if(st.sit){IM=null;pstart(it.id);if(IM){IM.n=8;IM.ok=6;imEnd()}return {id:it.id,sit:1}}
  DISC=null;GDGO=null;R={mode:'x'};pstart(it.id);const cards=[];if(GDGO){cards.push(document.querySelector('.gdc').innerText);if(R.q)return {id:it.id,auto:1};gdGo()}if(DISC){cards.push('D:'+document.querySelector('.dsc .sub').innerText);discGo()}
  if(document.querySelector('.cns'))consSkip(it.id),DISC&&discGo();const qs=[];let g=0;
  while(R&&R.mode==='lesson'&&R.q&&R.n<10&&g++<14){const q=R.q;qs.push({ty:q.ty,key:q.key||null,rvw:!!q.rvw});if(q.p2)p2LSkip();else{R.done=false;fin(Math.random()<pr,q.sol||'',q.key||null)}R.n++;next();if(DISC){cards.push('D:'+document.querySelector('.dsc .sub').innerText);discGo()}}
  return {id:it.id,qs,cards,ok:R.ok,end:(document.querySelector('#app .q.end')||{}).innerText||''}}"""
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_context(service_workers="block",locale="fr-FR").new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{window.GDMAN_=1}");pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H)
  # 1. placement : une mise en situation obligatoire toutes les 2 étapes de nouveautés, 6 à 8 notions en médiane, 5 langues, A1 et B1
  r=pg.evaluate("""()=>{const o={};for(const l of LK)for(const L of [1,3]){SEED_(2);CLR_(l,L);const pl=pathPlan();let ok=true,nn=[];
    pl.units.forEach(u=>{if(u.cons)return;let c=0;u.steps.forEach(x=>{if(x.nw)c++;if(x.zs){if(c<2||c>3||x.opt)ok=false;c=0;nn.push(x.ws.length+(x.xs?x.xs.size:0))}})});
    nn.sort((a,b)=>a-b);o[l+L]={ok,z:nn.length,med:nn[nn.length>>1],nw:pl.flat.filter(x=>x.nw).length}}return o}""")
  ck("placement : 1 mise en situation obligatoire toutes les 2 étapes de nouveautés (3 si moins de 6 notions), dans les 5 langues (A1, B1), 6 à 8 notions en médiane",all(v["ok"] and v["z"]>=v["nw"]//3 and 6<=v["med"]<=8 for v in r.values()),r)
  # 2. jouer le début du parcours A1 : annonce des notions, rappel, situation, verrou
  pg.evaluate("()=>{SEED_(11);CLR_('es',1);S.dsd={};S.gv=3;S.goal=900;S.dx=null}")
  st=[pg.evaluate(STEP,1) for _ in range(3)]
  a,b2,z=st
  ck("étape 1 : l'écran de découverte annonce les notions à apprendre",any(c.startswith("D:") and any(w in c for w in ["apprendre","programme","Nouvelles notions","découvre","place à","ajoute","nouveauté"]) for c in a["cards"]),a["cards"])
  ck("étape 2 : carte de rappel de l'étape précédente, puis 2 questions de révision avant les nouveautés",b2["cards"] and b2["cards"][0].split("\n")[0] and b2["qs"][0]["rvw"] and b2["qs"][1]["rvw"] and not b2["qs"][2]["rvw"] and any(c.startswith("D:") for c in b2["cards"]),b2)
  pk=pg.evaluate("(a)=>{const m=pathPlan().map[a];return (m.ws||[]).map(w=>w[0]).concat(m.xs?[...m.xs].map(e=>'e:'+e):[])}",a["id"])
  ck("les questions de rappel portent sur les notions de l'étape précédente",all(q["key"] in pk for q in b2["qs"][:2]),(b2["qs"][:2],pk))
  ck("3e étape = mise en situation avec un personnage (carte d'intro : personnage, notions à utiliser, seuil 7/10)",z["id"].startswith("z") and "Notions à utiliser" in z["cards"][0] and "7 bonnes réponses sur 10" in z["cards"][0],z)
  tys=[q["ty"] for q in z["qs"]]
  ck("situation : 10 questions, formats variés (dialogue lu/écouté, réplique écrite ou à voix haute, message à trous, réponse à remettre dans l'ordre, écoute)",len(tys)==10 and {"zdC","zdL","zt","ztT","build","zl"}<=set(tys) and ({"zdP","zdT"}<=set(tys) or tys.count("speakC")==2),tys)
  zk=pg.evaluate("(z)=>{const m=pathPlan().map[z];return (m.ws||[]).map(w=>w[0]).concat(m.xs?[...m.xs].map(e=>'e:'+e):[])}",z["id"])
  ks=[q["key"] for q in z["qs"] if q["key"]];ck("situation : les questions réemploient les notions des deux étapes (≥ 70 %)",sum(k in zk for k in ks)>=.7*len(ks),(ks,zk))
  ck("situation réussie : étape validée, message de félicitations",z["ok"]>=7 and "Étape validée" in z["end"],z["end"])
  # 3. rien ne démarre seul : la carte d'intro attend l'apprenant
  r=pg.evaluate("()=>{SEED_(12);CLR_('es',1);S.pthAll=1;const id=pathPlan().flat.find(x=>x.zs).id;R={mode:'x'};GDGO=null;pstart(id);return {card:!!document.querySelector('.gdc'),q:!!(R&&R.q),btn:(document.querySelector('.gdc .btn')||{}).innerText}}")
  ck("carte d'intro : aucune question ni son tant que l'apprenant n'a pas touché « C'est parti »",r["card"] and not r["q"] and r["btn"],r)
  # 4. échec : non validée, « On ressaye ? », l'étape suivante reste verrouillée ; nouvel essai = même situation
  r=pg.evaluate("""(STEP)=>{SEED_(13);CLR_('es',1);S.dsd={};const f=eval(STEP);f(1);f(1);const z=f(0);const it=pathItems(),i=it.findIndex(x=>x.id===z.id);
    const btn=[...document.querySelectorAll('#app .q.end button')].map(x=>x.innerText.trim());const rb=[...document.querySelectorAll('#app .q.end button')].find(x=>/On ressaye/.test(x.innerText));if(rb)rb.click();
    return {z,done:it[i].done,nextLock:it[i+1].lock,btn,again:!!document.querySelector('.gdc')&&R.pid===z.id}}""",STEP)
  ck("situation ratée : non validée, message « On ressaye ? », suite verrouillée, le bouton relance la même situation",(not r["done"]) and r["nextLock"] and "ressaye" in r["z"]["end"] and any("On ressaye" in x for x in r["btn"]) and r["again"],r)
  # 5. objectif du jour atteint en fin de situation : conseil de s'arrêter (sommeil), sans rien imposer
  r=pg.evaluate("""(STEP)=>{SEED_(14);CLR_('es',1);S.dsd={};S.gv=3;S.goal=900;const f=eval(STEP);f(1);f(1);S.goal=150;S.dx={d:new Date().toDateString(),x:140};const z=f(1);return {z:z.id,t:(document.querySelector('.rtg')||{}).innerText||'',btns:[...document.querySelectorAll('#app .q.end button')].length}}""",STEP)
  ck("objectif atteint à la fin d'une situation : conseil de s'arrêter pour aujourd'hui, boutons pour continuer présents",r["z"].startswith("z") and "nuit" in r["t"] and r["btns"]>=2,r)
  # 6. variété : jamais deux fois de suite la même formule, plusieurs formules par type
  r=pg.evaluate("()=>{const o={};for(const k of Object.keys(GD)){const a=[];for(let i=0;i<40;i++)a.push(gdPick(k,'X'));o[k]={rep:a.some((x,i)=>i&&x===a[i-1]),n:new Set(a).size,N:GD[k].length}}return o}")
  ck("messages de guidage : jamais deux fois de suite le même, toutes les formules servent",all(not v["rep"] and v["n"]==v["N"] and v["N"]>=3 for v in r.values()),r)
  # 7. 5 langues d'interface : toutes les formules et consignes traduites
  pg.evaluate("async()=>{for(const u of ['en','de','it','pt'])await trLoad(u)}")
  r=pg.evaluate("""()=>{const ks=[].concat(...Object.values(GD),["Avec {0}","Dialogue avec {0}","Le message de {0}","À toi de répondre à {0}","{0} te parle","Que veut dire le mot en gras dans ce que dit {0} ?","Choisis le mot qui complète ta réponse","Écris le mot qui manque dans ta réponse","Complète le message avec le bon mot","Écris le mot qui manque dans le message","Écoute {0} : qu'est-ce que ça veut dire ?","Notions à utiliser : {0}","On révise","On ressaye","Mise en situation","Réponds à voix haute à {0}","Écoute ce que dit {0} : qu'est-ce que ça veut dire ?"]);const o={},u0=UI;
    for(const u of ['en','de','it','pt']){UI=u;o[u]=ks.filter(k=>tr(k)===k)}UI=u0;return o}""")
  ck("formules traduites dans les 4 autres langues d'interface (en, de, it, pt)",all(not v for v in r.values()),r)
  # 8. situations jouables en 5 langues × A1–C1 : 10 questions, bonne réponse présente, propositions distinctes
  r=pg.evaluate("""()=>{const bad=[];let n=0;for(const l of LK)for(const L of [1,2,3,4,5]){SEED_(3);CLR_(l,L);const pl=pathPlan();S.ds=S.ds||{};pl.flat.forEach(x=>{(x.ws||[]).forEach(w=>S.ds[adDK(w[0])]=1);if(x.xs)x.xs.forEach(e=>S.ds[adDK('e:'+e)]=1)});
    pl.flat.filter(x=>x.zs).forEach(z=>{const Q=zsQs(zsItems(z),zsChar(z.id));n++;if(Q.length!==10)bad.push(l+L+z.id+':'+Q.length);Q.forEach(q=>{if(q.o){const lo=q.o.map(v=>String(v).toLowerCase().trim());if(!q.o.includes(q.g)||new Set(lo).size<lo.length)bad.push(l+L+z.id+q.ty)}})})}return {n,bad:bad.slice(0,8),nb:bad.length}}""")
  ck(f"situations des 5 langues A1–C1 ({r['n']}) : 10 questions chacune, propositions distinctes avec la bonne réponse",r["nb"]==0,r)
  # 9. progression acquise avant le parcours guidé : les situations déjà dépassées comptent comme faites
  r=pg.evaluate("""()=>{SEED_(15);CLR_('es',1);const fl=pathPlan().flat;const nz=fl.filter(x=>!x.zs&&!x.opt&&!x.test).slice(0,20);S.pmv={};nz.forEach(x=>S.pth[pthK(x.id)]=8);PLC=null;pathPlan();const it=pathItems();const zz=it.filter(x=>x.id[0]==='z');
    const li=it.findIndex(x=>x.id===nz[nz.length-1].id),bef=zz.filter(x=>it.indexOf(x)<li);const cur=it.find(x=>!x.done&&!x.opt);return {bef:bef.length,done:bef.filter(x=>x.done).length,after:zz.filter(x=>it.indexOf(x)>li&&x.done).length,first:cur&&cur.id}}""")
  ck("ancienne progression : les mises en situation déjà dépassées sont comptées comme faites (pas les suivantes), la suite reprend au bon endroit",r["bef"]>=4 and r["done"]==r["bef"] and r["after"]==0,r)
  ck("aucune erreur JavaScript",not er,er[:3])
  b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
