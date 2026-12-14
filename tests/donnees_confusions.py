# 14/12 (propositions retenues par Max) : fin()/end() désempilées (5.1), diagnostic local (1.1, 3.1, 3.2), un seul niveau visible
# et mots maîtrisés selon le carnet (2.1), résultats par compétence du test de passage (2.5), confusions mémorisées et séance ciblée
# proposée (4.3, 4.4), quêtes reliées au carnet (8). Usage : python3 tests/donnees_confusions.py [URL]  (serveur : tests/rangesrv.py 8774 .)
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:600],flush=True)
SET="""()=>{S.lang='es';S.lvl=2;S.ob=0;PLC=null;build();XDIRTY=1;xens();S.sr={};S.sc={};S.xc={};S.dg={};S.qd=null;S.pthAll=1;home();return 1}"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block");pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate;ev(SET)
    # ---------- 5.1 : plus de redéfinition de fin/end ----------
    r=ev("""()=>({fc:typeof finCore,ec:typeof endCore,f:!window.fin._sm0&&/finCore/.test(String(window.fin)),e:!window.end._sm0&&/endCore/.test(String(window.end)),
      fx:Object.keys(FINX).sort().join(),ex:Object.keys(ENDX).sort().join()})""")
    ck("5.1 : fin() et end() définies une fois, couches inscrites (FINX a1 a2 ; ENDX words p3 a3 liteIn liteOut lite)",r["fc"]=="function" and r["ec"]=="function" and r["f"] and r["e"] and r["fx"]=="a1,a2" and r["ex"]=="a3,lite,liteIn,liteOut,p3,words",r)
    # ---------- 2.1 : niveau CECR à l'accueil et dans Progrès, niveau de joueur dans Quêtes ----------
    r=ev("""()=>{home();const h=(document.querySelector('.hsl b')||{}).textContent;prog('p');const P=document.getElementById('app').innerText;prog('q');const Q=document.getElementById('app').innerText;home();
      return {h,pn:/Niv\\. \\d/.test(P),pl:P.includes(NL[lv()]),q:Q.includes(tr('Niveau de joueur {0}',xpInfo().L))}}""")
    ck("2.1 : accueil = niveau CECR (A2), Progrès sans « Niv. N », niveau de joueur dans Quêtes",r["h"]=="A2" and not r["pn"] and r["pl"] and r["q"],r)
    r=ev("""()=>{const w=ALL.find(x=>(x[2]||1)===1)[0];S.sc[w]=5;const a=ALL.filter(w=>((mkGet(w[0])||{}).p||0)>=3).length;
      S.sr[w]={b:3,d:dayN()+5,p:3,m:1,c:[2,2,2,0],n:6,k:0,s:dayN()-1};const b2=ALL.filter(w=>((mkGet(w[0])||{}).p||0)>=3).length;prog('p');
      const t=[...document.querySelectorAll('.stiles .stile, .stiles > *')].map(e=>e.innerText).join('|');home();return {a,b2,t}}""")
    ck("2.1 : mots maîtrisés = palier ≥ 3 du carnet (réussi 5 fois sans carnet ne compte pas)",r["b2"]==r["a"]+1,r)
    # ---------- 1.1 / 8 : rétention par boîte et quêtes du carnet ----------
    r=ev("""()=>{S.sr={};S.qd=null;const w=ALL[0][0],t=dayN();S.sr[w]={b:2,d:t-1,p:1,m:1,c:[2,1,0,0],n:4,k:1,s:t-4};mkRec(w,{ty:'type'},1);const pw=S.sr[w].p;
      const w2=ALL[1][0];S.sr[w2]={b:3,d:t,p:3,m:1,c:[2,2,2,0],n:5,k:0,s:t-7};mkRec(w2,{ty:'tf'},0);
      return {pw,r:JSON.stringify(dgL().r),q:{rv:qd().rv,frg:qd().frg,up:qd().up},ids:QU.map(x=>x.id).join()}}""")
    ck("1.1 : révision échue rangée par boîte avant mise à jour (boîte 2 réussie, boîte 3 ratée)",r["r"]=='{"2":[1,1],"3":[0,1]}',r)
    ck("8 : quêtes rv / frg / up alimentées par le carnet, plus de quête « XP » ni « bonnes réponses »",r["q"]["rv"]==1 and r["q"]["frg"]==1 and r["q"]["up"]==1 and "xp80" not in r["ids"] and "ok50" not in r["ids"] and "rv" in r["ids"],r)
    # ---------- 3.1 : réussite et temps par format, en leçon ----------
    r=ev("""async()=>{S.dg={};const id=pathItems().find(x=>!x.test&&!x.lock&&!pathPlan().map[x.id].sit&&!pathPlan().map[x.id].zs).id;pstart(id);if(typeof DISC!=='undefined'&&DISC)discGo();
      await new Promise(r=>setTimeout(r,400));const ty=R.q.ty;fin(true,R.q.sol||'',R.q.key||null);return {ty,f:dgL().f[ty]||null}}""")
    ck("3.1 : une réponse en leçon compte dans les statistiques de son format (réponses, réussite, temps)",r["f"] and r["f"][0]==1 and r["f"][1]==1 and r["f"][3]==1,r)
    # ---------- 4.3 : confusion repérée et gardée ----------
    r=ev("""()=>{ev0=window.xkKnown;window.xkKnown=()=>true;S.xc={};R={mode:'lesson',t:'x',n:0,ok:0,xp:0};R.q={ty:'exc',key:null,g:'está',o:['está','es'],h:'Juan ___ cansado.',sol:'Juan está cansado.'};
      draw();R.ua='es';fin(false,'Juan está cansado.',null);window.xkKnown=ev0;return JSON.stringify(xcL())}""")
    ck("4.3 : réponse « es » au lieu de « está » → confusion ser/estar gardée dans le carnet de la langue",'"serestar":{"n":1' in r,r)
    # ---------- 4.4 : séance proposée après 2 jours, jamais imposée ----------
    r=ev("""()=>{window.xkKnown=()=>true;const k=xkP('es').find(x=>x.id==='serestar'),it=xcItems(k);S.xc={es:{serestar:{n:3,ds:[dayN()-2,dayN()]}}};home();
      const id=pathItems().find(x=>!x.test&&!x.lock).id;pstart(id);const T=document.getElementById('app').innerText,off=T.includes(tr('Petite séance ciblée'));
      xcLater(id);const after=!!R&&R.pid===id||!!document.querySelector('.q'),due=xcDue();
      S.xc.snz={};const due2=!!xcDue();xcGo('serestar');const n=R.xq.length,q0=R.q,two=q0.ty==='exc'&&q0.o.length===2&&q0.o.includes(q0.g)&&q0.h.includes('___');
      const okI=it.every(x=>x.g&&x.b&&nzI(x.g)!==nzI(x.b)&&x.gap.includes('___'));
      return {ni:it.length,okI,off,after,due,due2,n,two,last:R.xq[9].ty,ds:S.xc.es.serestar.ds.length,ex:it.slice(0,3).map(x=>x.gap+' ['+x.g+'/'+x.b+']')}}""")
    ck("4.4 : phrases de la séance (≥ 3, trou, bonne forme ≠ intrus)",r["ni"]>=3 and r["okI"],r)
    ck("4.4 : proposée avant l'étape quand 2 jours de confusion ; « Plus tard » lance l'étape et repousse au lendemain",r["off"] and r["after"] and r["due"] is None and r["due2"],r)
    ck("4.4 : séance = 10 questions, 5 choix entre les deux formes puis 5 à écrire ; compteur de jours remis à zéro",r["n"]==10 and r["two"] and r["last"]=="excT" and r["ds"]==0,r)
    r=ev("""async()=>{for(let i=0;i<10;i++){const q=R.q;fin(true,q.sol,null);await new Promise(r=>setTimeout(r,30));if(i<9){ADVB=0;R.n++;next()}else{R.n++;next()}}
      await new Promise(r=>setTimeout(r,300));return {end:!!document.querySelector('.q.end'),ok:R.ok}}""")
    ck("4.4 : la séance se termine sur l'écran de fin habituel (10/10)",r["end"] and r["ok"]==10,r)
    # ---------- 2.5 : résultats par compétence ----------
    r=ev("""()=>{T={k:{co:{c:1,n:2},ee:{c:2,n:2}}};return tkHtml()}""")
    ck("2.5 : test de passage, résultat par compétence (Compréhension orale 50 %, Expression écrite 100 %)","50 %" in r and "100 %" in r,r)
    # ---------- écran de diagnostic ----------
    r=ev("""()=>{dgShow();const t=document.getElementById('app').innerText;setg('aid');const a=document.getElementById('app').innerHTML.includes('dgShow()');return {t:t.includes('Rétention par intervalle')&&t.includes('Formats proches')&&t.includes('ser / estar'),a}}""")
    ck("diagnostic : rétention, formats proches, confusions ; accessible depuis Paramètres › Aide",r["t"] and r["a"],r)
    ck("aucune erreur JavaScript",not errs,errs[:3])
    b.close()
print(f"{sum(R)} / {len(R)} OK");sys.exit(0 if all(R) else 1)
