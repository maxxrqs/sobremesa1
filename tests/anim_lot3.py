# Animations, lot 3 (B3 précision, B4 pièces, D2 étape validée, D3 montée de niveau, D4 compétences, E2 entrée de leçon,
# E3 nouveau chapitre, H1 flamme du jour, H2 objectif du jour) : présence, une seule fois, nettoyage, aucun effet sur les données,
# mode « réduire les animations ». Usage : python3 tests/anim_lot3.py URL
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
H=r"""
window.LES_=(lang)=>{S.lang=lang||'es';S.lvl=1;S.ob=0;PLC=null;build();XDIRTY=1;xens();S.sr={};S.sc={};S.cns={};S.pthAll=1;home();
  const id=pathItems().find(x=>!x.test&&pathPlan().map[x.id].nw&&pathPlan().map[x.id].ws).id;pstart(id);if(DISC)discGo();return id};
window.W_=ms=>new Promise(r=>setTimeout(r,ms||30));
/* fin de leçon simulée : ok bonnes réponses, première leçon du jour ou non, objectif du jour à x XP avant */
window.END_=(ok,first,dx)=>{const id=LES_();R.ok=ok;R.xp=ok*3;R.n=10;R.rec=[];R.miss=[];S.pth={};S.pa={};
  const y=new Date(Date.now()-864e5).toDateString();S.last=first?y:new Date().toDateString();S.streak=4;S.gv=2;S.goal=100;S.dx={d:dayK(),x:dx};
  const st={co:S.co||0,xp:S.xp||0,pth:JSON.stringify(S.pth)};end();return {id,st}};
0;
"""
def run(rm):
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block",reduced_motion="reduce" if rm else "no-preference",viewport={"width":390,"height":800});pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate;ev(H);T=" (réduit)" if rm else ""
    if not rm:
      r=ev("""()=>({css:!!document.getElementById('sm-anim3'),js:!!document.getElementById('sm-anim3-js'),w:['home','pstart','tend','prog'].every(k=>window[k]&&window[k]._sm0)&&typeof ENDX.p3==='function'&&typeof ENDX.a3==='function',lv:typeof SMAO.lvUp})""")
      ck("présence : styles, script et enveloppes du lot 3",r["css"] and r["js"] and r["w"] and r["lv"]=="function",r)
    # ---------- fin de leçon, première du jour, objectif presque atteint ----------
    r=ev("""async()=>{const o=END_(8,true,40);const box=document.querySelector('#app .q.end.win');const t0={
        rg:!!box.querySelector('.smSc .smRg'),co:box.querySelectorAll('.pill.smCo').length,go:box.querySelectorAll('.smLgo').length,wk:box.querySelectorAll('.smWk span').length,now:box.querySelectorAll('.smWk span.now').length,ro:!!box.querySelector('.pill.fl .smRo'),
        dco:(S.co||0)-o.st.co,validated:(S.pth||{})[pthK(o.id)]};
        await W_(4200);const cb=box.querySelector('.pill.smCo b');return Object.assign(t0,{coinTxt:cb?cb.textContent:'',flying:document.querySelectorAll('.smCoin').length,bub:box.querySelectorAll('.smBub,.enb.smEnb').length,bubT:(box.querySelector('.smBub,.enb.smEnb')||{}).textContent||'',nudge:box.querySelectorAll('.btn.smNudge').length,
          rgOff:+box.querySelector('.smRg .v').getAttribute('stroke-dashoffset'),rgL:+box.querySelector('.smRg .v').getAttribute('stroke-dasharray'),goTxt:box.querySelector('.smLgo').textContent,streak:curStreak(),fl:box.querySelector('.pill.fl').textContent.replace(/\\s+/g,' ')})}""")
    ck("B3"+T+" : anneau de précision autour du score, rempli à 80 %",r["rg"] and abs(r["rgOff"]-r["rgL"]*0.2)<1,r)
    ck("B4"+T+" : pastille des pièces gagnées, compteur juste à la fin, aucune pièce restée à l'écran",r["co"]==1 and r["coinTxt"]==str(r["dco"]) and r["dco"]>0 and r["flying"]==0,r)
    ck("H1"+T+" : première leçon du jour, série 4 → 5 dans le récapitulatif, sans rangée de la semaine (fin allégée)",r["wk"]==0 and r["streak"]==5 and ("5" in r["fl"]) and (r["ro"]!=rm),r)
    ck("H2"+T+" : objectif du jour proche, ligne « Objectif du jour » 64/100, sans bulle ni bouton qui pulse (fin allégée)",r["go"]==1 and "64/100" in r["goTxt"] and r["bub"]==0 and r["nudge"]==0,r)
    # ---------- deuxième leçon du jour, objectif atteint ----------
    r=ev("""async()=>{END_(9,false,90);const box=document.querySelector('#app .q.end.win');await W_(3200);return {wk:box.querySelectorAll('.smWk').length,ro:!!box.querySelector('.smRo'),go:(e=>e?(e.querySelector('svg,.ic')||/✓/.test(e.textContent)?'✓':e.textContent):'')(box.querySelector('.smLgo')),bub:box.querySelectorAll('.smBub,.enb.smEnb').length}}""")
    ck("H1/H2"+T+" : deuxième leçon du jour, pas de flamme qui s'allume ; objectif atteint, ✓ sans bulle",r["wk"]==0 and not r["ro"] and "✓" in r["go"] and r["bub"]==0,r)
    r=ev("""async()=>{END_(5,false,10);const box=document.querySelector('#app .q.end');await W_(300);return {go:box.querySelectorAll('.smLgo').length,co:box.querySelectorAll('.pill.smCo').length}}""")
    ck("H2"+T+" : objectif encore loin, pas de pastille d'objectif",r["go"]==0,r)
    # ---------- fin allégée (05/12) : ticket, boutons visibles sans défiler, confettis réservés au 10/10 ----------
    r=ev("""async()=>{const t={};END_(8,true,40);const box=document.querySelector('#app .q.end.win');await W_(2500);
        t.rows=[...box.querySelectorAll('.smLt>div>span:first-child')].map(e=>e.textContent);t.exp=["XP gagnés","Série","Objectif du jour","Pièces"].map(k=>tr(k));t.head=!!box.querySelector('.smLh .wm')&&!!box.querySelector('.smLh .smLr .smSc');
        t.gone=box.querySelectorAll('.enst,.enb,.smWk,.chips2').length+document.querySelectorAll('.smCoin').length;t.pair=box.querySelectorAll('.smLb>.btn').length;return t}""")
    ck("Fin allégée"+T+" : mascotte à côté du score, récapitulatif XP / Série / Objectif / Pièces (pièces en dernier), sans carte Précision ni bulle ni pièces volantes, deux boutons secondaires côte à côte",r["head"] and r["rows"]==r["exp"] and r["gone"]==0 and r["pair"]==2,r)
    if not rm:
      p2=c.new_page();p2.goto(BASE+"index.html");p2.wait_for_timeout(2500);p2.evaluate(H)
      r=p2.evaluate("""async()=>{const C=FX.confetti;let n=0;FX.confetti=function(){n++;return C.apply(FX,arguments)};END_(8,true,40);await W_(2500);const n8=n;SMAO.lastConf=0;END_(10,false,10);await W_(600);return {n8,n10:n-n8}}""");p2.close()
      ck("Fin allégée : pas de confettis à 8/10, confettis à 10/10",r["n8"]==0 and r["n10"]>=1,r)
      p2=c.new_page();p2.goto(BASE+"index.html");p2.wait_for_timeout(2500);p2.evaluate(H)
      r=p2.evaluate("""async()=>{const t0=window.toasts,q0=window.qTick;let at=-1,T0=0;window.toasts=function(n){if(at<0)at=performance.now()-T0;return t0.apply(this,arguments)};
          window.qTick=function(){S.nt=(S.nt||[]).concat(['Quête test · +5']);return q0.apply(this,arguments)};T0=performance.now();END_(8,true,40);window.qTick=q0;
          await W_(900);const early=document.querySelectorAll('.toast').length;await W_(2200);return {at:Math.round(at),early,late:document.querySelectorAll('.toast').length}}""")
      ck("Fin allégée : la notification de quête attend la fin du ticket (≈ 2 s) puis s'affiche",r["early"]==0 and r["late"]>=1 and r["at"]>=1800,r)
      r=p2.evaluate("""async()=>{const q0=window.qTick;window.qTick=function(){S.nt=(S.nt||[]).concat(['Quête test 2 · +5']);return q0.apply(this,arguments)};document.querySelectorAll('#toasts .toast').forEach(e=>e.remove());END_(8,true,40);window.qTick=q0;
          await W_(200);const q=document.querySelector('#app .q.end');q.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await W_(150);
          return {toast:document.querySelectorAll('.toast').length,co:q.querySelector('.smLt .smCo b').textContent,to:q.querySelector('.smLt .smCo b').dataset.smto,anim:[...q.querySelectorAll('.smLt>div')].every(r=>r.style.animation.includes('none'))}}""");p2.close()
      ck("Fin allégée : un toucher affiche tout le ticket, le total des pièces et la notification tout de suite",r["toast"]>=1 and r["co"]==r["to"] and r["anim"],r)
    for w,h in [(375,667),(320,568)]:
      pg.set_viewport_size({"width":w,"height":h});r=ev("""async()=>{END_(8,true,40);await W_(300);const b=document.querySelector('#app .q.end .btn');return {bot:Math.round(b.getBoundingClientRect().bottom),vh:innerHeight,ov:document.querySelector('#app .q.end').scrollWidth>document.querySelector('#app .q.end').clientWidth+1}}""")
      ck(f"Fin allégée{T} : « Continuer le parcours » visible sans défiler à {w}×{h}, rien ne déborde en largeur",r["bot"]<=r["vh"] and not r["ov"],r)
    pg.set_viewport_size({"width":390,"height":800})
    # ---------- toucher pour passer ----------
    if not rm:
      r=ev("""async()=>{END_(7,true,0);const box=document.querySelector('#app .q.end.win');await W_(120);box.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await W_(30);
          return {cu:[...box.querySelectorAll('.cu')].map(e=>e.textContent+'/'+e.dataset.to)}}""")
      ck("B3 : toucher l'écran de fin affiche tout de suite les valeurs finales",all(x.split('/')[0]==x.split('/')[1] for x in r["cu"]),r)
    # ---------- D2 : retour au parcours après une étape validée ----------
    r=ev("""async()=>{const o=END_(8,false,0);home();await W_(700);const nd=[...document.querySelectorAll('#app .pn.done')].find(e=>(e.getAttribute('onclick')||'').includes("pstart('"+o.id+"')"));
        const t={nd:!!nd,smNd:nd?nd.classList.contains('smNd'):false,crown:document.querySelectorAll('.smCrown').length};await W_(2000);
        t.crown2=document.querySelectorAll('.smCrown').length;t.nx=document.querySelectorAll('#app .pn.cur.smNx').length;home();await W_(800);t.again=document.querySelectorAll('#app .pn.smNd').length;return t}""")
    ck("D2"+T+" : l'étape validée s'anime au retour sur le parcours"+("" if rm else ", couronne puis retrait, étape suivante qui s'éveille")+", une seule fois",r["nd"] and r["again"]==0 and r["crown2"]==0 and (r["smNd"]==(not rm)) and (r["crown"]==(0 if rm else 1)) and (r["nx"]==(0 if rm else 1)),r)
    r=ev("""async()=>{END_(5,false,0);home();await W_(700);return document.querySelectorAll('#app .pn.smNd,.smCrown').length}""")
    ck("D2"+T+" : étape non validée (5/10), aucune animation au retour",r==0,r)
    # ---------- E3 : carte du chapitre ----------
    r=ev("""async()=>{const ph=window.pathHtml;window.pathHtml=()=>'<div class="chok"><div><b>Chapitre 1 terminé !</b><button class="stgo" onclick="chSeen(\\'t:1\\')">ok</button></div></div>';
        try{home();await W_(50);const a=!!document.querySelector('#app .chok.smFlip');home();await W_(50);const b=!!document.querySelector('#app .chok.smFlip');return {a,b}}finally{window.pathHtml=ph;home()}}""")
    ck("E3"+T+" : la carte « Chapitre terminé » se retourne une seule fois"+(" (pas en mode réduit)" if rm else ""),r["a"]==(not rm) and not r["b"],r)
    # ---------- E2 : entrée dans une leçon ----------
    r=ev("""async()=>{const tap=()=>{const g=document.querySelector('#app .stgo');g.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));g.click()};
        const kd=(k)=>(document.activeElement||document.body).dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true}));
        LES_();home();await W_(100);if(!document.querySelector('#app .stgo'))return 'pas de bouton';tap();await W_(80);
        const o=document.querySelector('.smEn');const b=o&&o.querySelector('button.smGo');
        const t={ov:!!o,words:o?o.querySelectorAll('b span').length:0,lesson:!!document.querySelector('#app .q')&&R.mode!=='test',
          dlg:o?o.getAttribute('role')==='dialog'&&o.getAttribute('aria-modal')==='true'&&!o.hasAttribute('aria-hidden')&&!!document.getElementById(o.getAttribute('aria-labelledby')):false,
          btn:b?b.textContent:'',foc:!!b&&document.activeElement===b};
        await W_(4000);t.stay=document.querySelectorAll('.smEn').length;
        /* son retenu : une lecture demandée pendant l'écran d'entrée n'a lieu qu'à sa fermeture */
        try{stopSp()}catch(e){}AU.id=null;aud('q',['hola']);t.held=AU.id!=='q'&&!!(SMAO.audHold()&&SMAO.audHold().c);
        let leak=0;const spy=()=>leak++;document.addEventListener('keydown',spy);kd('a');kd('1');kd('Tab');document.removeEventListener('keydown',spy);t.leak=leak;t.stay2=document.querySelectorAll('.smEn').length;t.foc2=!!b&&document.activeElement===b;
        if(b)b.click();t.played=AU.id==='q'&&!SMAO.audHold();try{stopSp()}catch(e){}await W_(600);t.btnClose=document.querySelectorAll('.smEn').length;t.focOut=!document.activeElement||!document.activeElement.closest||!document.activeElement.closest('.smEn');
        home();await W_(100);tap();await W_(80);const o2=document.querySelector('.smEn');t.btn2=o2?o2.querySelector('.smGo').textContent:'';t.fit=[o,o2].every(x=>!x||(g=>g.scrollWidth<=g.clientWidth+1)(x.querySelector('.smGo')));if(o2)o2.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await W_(600);t.skip=document.querySelectorAll('.smEn').length;
        home();await W_(100);tap();await W_(80);t.ov3=document.querySelectorAll('.smEn').length;kd('Enter');await W_(600);t.enter=document.querySelectorAll('.smEn').length;
        home();await W_(100);tap();await W_(80);kd('Escape');await W_(600);t.esc=document.querySelectorAll('.smEn').length;
        home();await W_(100);pstart(pathItems().find(x=>!x.test).id);await W_(80);t.direct=document.querySelectorAll('.smEn').length;await W_(100);return t}""")
    ok=isinstance(r,dict) and r["lesson"] and r["skip"]==0 and r["enter"]==0 and r["esc"]==0 and r["direct"]==0 and r["btnClose"]==0 and (r["ov"]==(not rm))
    if ok and not rm:ok=r["words"]>=1 and r["dlg"] and r["btn"].strip()!="" and r["foc"] and r["stay"]==1 and r["stay2"]==1 and r["leak"]==0 and r["foc2"] and r["focOut"] and r["ov3"]==1 and r["btn2"].strip()!="" and r["btn2"]!=r["btn"] and r["fit"] and r["held"] and r["played"]
    ck("E2"+T+" : toucher « C'est parti ! » ouvre l'entrée de leçon"+(" (pas en mode réduit)" if rm else " (titre mot par mot, dialogue avec bouton focalisé, formule différente d'une ouverture à l'autre et sur une ligne), la leçon est prête dessous ; l'écran reste affiché (4 s) sans laisser passer le clavier ni lancer le son de l'exercice (joué à la fermeture), et se ferme au bouton, au toucher, à Entrée ou à Échap"),ok,r)
    # ---------- D3 : montée de niveau ----------
    r=ev("""async()=>{SMAO.lvUp(2);await W_(100);const o=document.querySelector('.smLv');const t={ov:!!o,bd:o?o.querySelector('.bd').textContent:''};SMAO.lvUp(2);t.one=document.querySelectorAll('.smLv').length;if(o)o.click();await W_(450);t.after=document.querySelectorAll('.smLv').length;return t}""")
    ck("D3"+T+" : écran « Nouveau niveau ! » avec le badge, une seule fois, fermé au toucher"+(" (pas en mode réduit)" if rm else ""),(r["ov"]==(not rm)) and r["after"]==0 and r["one"]<=1 and (rm or len(r["bd"])>=2),r)
    # ---------- D4 : compétences du profil ----------
    r=ev("""async()=>{S.sk=Object.assign(S.sk||{},{co:.62,ce:.5,ee:.4,eo:.3});localStorage.setItem('smSk:'+lg()+':'+lv(),JSON.stringify({co:50,ce:50,ee:40,eo:30}));prog('p');await W_(150);
        const g=document.querySelector('#app .smSkG');const t={n:g?g.children.length:0};await W_(1500);t.up=document.querySelectorAll('#app .smSkG .up').length;t.upT=(document.querySelector('#app .smSkG .up')||{}).textContent||'';
        t.vals=g?[...g.querySelectorAll('b[data-k]')].map(b=>b.textContent):[];t.snap=localStorage.getItem('smSk:'+lg()+':'+lv());await W_(2200);t.up2=document.querySelectorAll('#app .smSkG .up').length;prog('p');await W_(1600);t.upAgain=document.querySelectorAll('#app .smSkG .up').length;t.n2=document.querySelectorAll('#app .smSkG').length;return t}""")
    exp=None
    ck("D4"+T+" : quatre jauges (Écouter, Lire, Écrire, Parler) dans le profil, « +N % » sur celle qui a le plus progressé, valeurs mémorisées",r["n"]==4 and r["up2"]==0 and r["upAgain"]==0 and r["n2"]==1 and r["vals"][1:]==["50","40","30"] and (r["up"]==(0 if rm else 1)) and (rm or r["upT"].startswith("+")),r)
    ck("aucune erreur JavaScript"+T,not errs,errs[:3])
    b.close()
run(False);run(True)
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
