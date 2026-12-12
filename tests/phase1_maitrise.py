# Phase 1 pédagogique (09/12) : carnet connaissance/utilisation/transfert, rappel actif sans propositions initiales,
# révisions mélangées. Vérifie aussi la compatibilité des anciens carnets et l'absence de régression des maîtrises.
# Usage : python3 tests/phase1_maitrise.py URL   (serveur : python3 tests/rangesrv.py 8774 .)
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
H=r"""
window.FRESH_=()=>{S.sr={};S.sc={};S.mi={};MKDC.clear()};
window.ENT_=(p)=>({b:Math.min(5,p),d:dayN()+3,p,m:1,c:[1,1,p>=3?2:0,p>=4?2:0],n:4,k:0,s:dayN()-1});
/* une réplique de dialogue dont le modèle contient un mot suivi absent de la réplique de l'interlocuteur */
window.PAIR_=()=>{const L=lg();for(const z of xdP(L)){const a=itAn(L,[z.m,""]),pn=itAn(L,[z.n,""]);
  for(const k of a.keys){if(/^[evq]:/.test(k)||pn.keys.has(k)||!a.form[k])continue;
    const other=z.va.find(v=>!itAn(L,[v,""]).keys.has(k));return {z,k,other:other||null}}}return null};
0;
"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block");pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate
    ev("()=>{S.lang='es';S.lvl=2;S.ob=0;build();XDIRTY=1;xens();save()}");ev(H)

    # ---------- carnet C/U/T ----------
    r=ev("""()=>{FRESH_();const k='hola',o=[mkCUT(k)];mkRec(k,{ty:'es2fr'},1);o.push(mkCUT(k));mkRec(k,{ty:'cloze'},1);o.push(mkCUT(k));
      mkRec(k,{ty:'type'},1);mkRec(k,{ty:'type'},1);o.push(S.sr[k].p,mkCUT(k));return o}""")
    ck("C/U/T suit les paliers : inconnue → rien, paliers 1–2 → C, palier 4 → U (jamais T sans preuve)",r==[None,"C","C",4,"U"],r)
    r=ev("""()=>{FRESH_();S.sc={hola:5,gracias:2};S.sr={hola:{b:4,d:dayN()+3},gracias:{b:1,d:dayN()}};const before=JSON.stringify(S.sr);
      const st=mkCUTStats(),a=mkCUT('hola');return [JSON.stringify(S.sr)===before,st,a]}""")
    ck("ancien carnet (sans palier ni transfert) : lu sans écriture, palier estimé → C au plus",r[0] and r[2]=="C" and r[1]["T"]==0 and r[1]["U"]==0,r)
    pr=ev("()=>{const x=PAIR_();return x&&{k:x.k,m:x.z.m,n:x.z.n,o:x.other}}")
    ck("jeu d'essai : une réplique de dialogue avec un mot suivi absent de la réplique",pr,pr)
    if pr:
        r=ev("""(x)=>{FRESH_();const k=x.k;S.sr[k]=ENT_(4);const o={txt:x.m,ref:x.m,ok:true,pr:x.n,tgt:null,ctx:'t:1'};
          const cand=mkTrfC(x.m).includes(k);
          const bad=[mkTrfV(k,Object.assign({},o,{ok:false})),mkTrfV(k,Object.assign({},o,{tgt:k})),mkTrfV(k,Object.assign({},o,{pr:x.n+' '+x.m})),
            x.o?mkTrfV(k,Object.assign({},o,{ref:x.o})):false];
          S.sr[k]=ENT_(2);const low=mkTrfV(k,o);S.sr[k]=Object.assign(ENT_(2),{g:1});const est=mkTrfV(k,o);
          S.sr[k]=ENT_(4);const b0=JSON.stringify({b:S.sr[k].b,d:S.sr[k].d,p:S.sr[k].p,c:S.sr[k].c}),n0=Object.keys(S.sr).length;
          const got=mkTrf(o),again=mkTrf(o),e=S.sr[k];
          return {cand,bad,low,est,got:got.includes(k),again:again.includes(k),t:e.t,tc:e.tc,same:JSON.stringify({b:e.b,d:e.d,p:e.p,c:e.c})===b0,n:Object.keys(S.sr).length===n0,cut:mkCUT(k)}}""",pr)
        ck("sitNo/mkTrfC ne fait que proposer le candidat",r["cand"],r)
        ck("transfert refusé : réponse non entièrement correcte, notion cible, recopiée de la consigne, forme absente du modèle retenu",r["bad"]==[False,False,False,False],r)
        ck("transfert refusé sans utilisation acquise (palier 2) ou sur palier estimé",r["low"] is False and r["est"] is False,r)
        ck("transfert vérifié : 1 preuve, contexte noté, compté une seule fois par contexte, état T",r["got"] and not r["again"] and r["t"]==1 and r["tc"]==["t:1"] and r["cut"]=="T",r)
        ck("transfert : ni palier, ni boîte, ni date de révision modifiés, aucune entrée créée",r["same"] and r["n"],r)
        r=ev("""(x)=>{const k=x.k;mkRec(k,{ty:'type'},0);const e=S.sr[k];return [e.p,e.t,e.tc.length]}""",pr)
        ck("oubli après transfert : un seul palier en moins (règle existante), preuves de transfert conservées",r==[3,1,1],r)

    # ---------- rappel actif ----------
    ev("()=>{start('Saludos')}");pg.wait_for_timeout(300)
    r=ev("""()=>{FRESH_();const q=mkQ0('fr2es',0),k=q.key,o=[];o.push(rcOk(q));S.sr[k]=ENT_(1);o.push(rcOk(q));S.sr[k]=ENT_(2);o.push(rcOk(q));
      S.sr[k]=Object.assign(ENT_(2),{g:1});o.push(rcOk(q));const lv0=S.lvl;S.lvl=1;S.sr[k]=ENT_(2);o.push(rcOk(q));S.sr[k]=ENT_(3);o.push(rcOk(q));S.lvl=lv0;
      const m=R.mode;R.mode='test';o.push(rcOk(q));R.mode=m;return o}""")
    ck("progressivité : nouveau/palier 1 → propositions ; palier 2 → de mémoire ; A1 exige palier 3 ; jamais en test ni sur palier estimé",r==[False,False,True,False,False,True,False],r)
    def setup(ty="fr2es",p=2):
        return ev("""([ty,p])=>{FRESH_();R.n=0;R.ok=0;R.done=false;let q=null;for(let i=0;i<60&&!q;i++){q=ty==='fr2es'?mkQ0('fr2es',0):ty==='conj'?mkConj():mkExc();if(q&&ty==='exc'&&!(/_{3}/.test(q.h)&&String(q.g).length<=24))q=null;if(q&&ty==='fr2es'&&mkDif(q.key)===3)q=null}
          if(!q)return null;S.sr[q.key]=ENT_(p);R.q=rcPrep(q);draw();
          return {key:q.key,rc:R.q.rc,input:!!document.getElementById('ti'),opts:document.querySelectorAll('.q .opt').length,help:!!document.getElementById('rch'),g:q.g,ty:q.ty}}""",[ty,p])
    s=setup()
    ck("palier 2 : consigne sans propositions, champ à écrire et bouton d'aide",s and s["rc"]==1 and s["input"] and s["opts"]==0 and s["help"],s)
    r=ev("""(g)=>{const k=R.q.key,c0=S.sr[k].c.slice();document.getElementById('ti').value=g;rcChk();return {ty:R.q.ty,ok:R.ok,p:S.sr[k].p,c:S.sr[k].c,c0,b:S.sr[k].b}}""",s["g"])
    ck("retrouvé de mémoire : compté comme production seule (type), étape +1, preuve de production",r["ty"]=="type" and r["ok"]==1 and r["c"][3]>r["c0"][3],r)
    s=setup()
    r=ev("""()=>{const k=R.q.key,b0=S.sr[k].b;rcHelp(0);const opts=document.querySelectorAll('.q .opt').length,note=!!document.querySelector('.rcm');const i=R.q.o.indexOf(R.q.g);ans(i);return {opts,note,ok:R.ok,ty:R.q.ty,b:S.sr[k].b,b0,p:S.sr[k].p}}""")
    ck("aide sans essai : propositions affichées, bonne réponse comptée comme aujourd'hui (étape +1, carnet plein)",r["opts"]>=2 and not r["note"] and r["ok"]==1 and r["ty"]=="fr2es" and r["p"]>=2,r)
    s=setup()
    r=ev("""()=>{const k=R.q.key,e0=JSON.parse(JSON.stringify(S.sr[k]));document.getElementById('ti').value='zzzz';rcChk();const note=!!document.querySelector('.rcm'),done=R.done;
      const i=R.q.o.indexOf(R.q.g);ans(i);const e=S.sr[k];return {note,done,ok:R.ok,p:e.p,p0:e0.p,b:e.b,b0:e0.b,miss:(R.miss||[]).includes(k)}}""")
    ck("essai faux puis bonne proposition : pas bloquant, étape +1, carnet « presque » sans perte de palier",r["note"] and r["done"] is False and r["ok"]==1 and r["p"]>=r["p0"] and r["b"]<=r["b0"]+0,r)
    s=setup()
    r=ev("""()=>{const k=R.q.key,p0=S.sr[k].p;document.getElementById('ti').value='zzzz';rcChk();const i=R.q.o.findIndex(o=>o!==R.q.g);ans(i);return {ok:R.ok,p:S.sr[k].p,p0}}""")
    ck("essai faux puis mauvaise proposition : erreur comme aujourd'hui (règle d'oubli existante)",r["ok"]==0 and r["p"]>=1,r)
    for ty,tt in (("conj","conjT"),("exc","excT")):
        s=setup(ty,3)
        if not s:ck(f"rappel {ty} : question disponible",False,"aucune");continue
        r=ev("""(g)=>{document.getElementById('ti').value=String(g).split('|')[0];rcChk();return {ty:R.q.ty,ok:R.ok}}""",s["g"])
        ck(f"rappel {ty} : forme retrouvée de mémoire → {tt}, étape +1",s["rc"]==1 and r["ty"]==tt and r["ok"]==1,[s,r])
    s=setup("fr2es",1)
    ck("palier 1 : propositions directement (rien ne change)",s and not s["rc"] and s["opts"]>=2,s)

    # ---------- révisions mélangées ----------
    r=ev("""()=>{FRESH_();const W=ALL.filter(w=>(w[2]||1)<=2).slice(0,3).map(w=>w[0]),X=XP.filter(x=>x.l<=2).slice(0,2).map(x=>'e:'+x.e);
      [...W,...X].forEach(k=>{S.sr[k]=Object.assign(ENT_(3),{d:dayN()})});const ix=mkIdx(),C=[...W,...X].map(k=>mkCand(k,ix)).sort(mkPri);
      const lw=C.filter(c=>c.t==='w'),le=C.filter(c=>c.t==='e');R.rvt=['w','w'];const a=rvMix([lw[0],le[0],lw[1]]).map(c=>c.t);
      R.rvt=['e','w'];const b=rvMix([lw[0],le[0]]).map(c=>c.t);R.rvt=['w','w'];S.sr[lw[0].key].p=1;const f=rvMix([lw[0],le[0]]).map(c=>c.t);S.sr[lw[0].key].p=3;
      S.sr[le[0].key].d=dayN()+5;const u=rvMix([lw[0],le[0]]).map(c=>c.t);R.rvt=[];return {a,b,f,u}}""")
    ck("après deux révisions du même type, une notion d'un autre type presque aussi urgente passe devant",r["a"][0]=="e",r)
    ck("sinon l'ordre de priorité est inchangé ; une notion fragile n'est jamais repoussée ; une notion peu urgente ne passe pas devant",r["b"][0]=="w" and r["f"][0]=="w" and r["u"][0]=="w",r)
    r=ev("""()=>{FRESH_();const W=ALL.filter(w=>(w[2]||1)<=2).slice(0,12).map(w=>w[0]),X=XP.filter(x=>x.l<=2).slice(0,6).map(x=>'e:'+x.e);
      [...W,...X].forEach(k=>{S.sr[k]=Object.assign(ENT_(3),{d:dayN()})});start('Révision');const T=[];let sv=R;
      for(let i=0;i<10;i++){let q=null;try{q=rvQ()}catch(e){}if(!q)break;T.push(q.key.startsWith('e:')?'e':'w')}
      const tri=T.some((t,i)=>i>=2&&T[i-1]===t&&T[i-2]===t);return {T,tri}}""")
    ck("séance Réviser (mots et expressions échus) : jamais trois révisions du même type d'affilée",len(r["T"])>=6 and not r["tri"],r)
    r=ev("""()=>{FRESH_();const k='hola';const d=[];for(let i=0;i<4;i++){if(i){S.sr[k].s-=60;S.sr[k].d=dayN()}mkRec(k,{ty:'type'},1);d.push(S.sr[k].d-dayN())}return d}""")
    ck("intervalles inchangés (croissants, échelle SRI × facilité)",r==sorted(r) and r[0]>=1,r)

    # ---------- affichage ----------
    r=ev("""async()=>{await setUI('fr');FRESH_();S.sr={hola:ENT_(2),gracias:ENT_(4)};S.sr.gracias.t=1;S.sr.gracias.tc=['x'];prog('p');const t=document.body.innerText,m=/📘 (\\d+)[\\s\\S]*?✍️ (\\d+)[\\s\\S]*?🌍 (\\d+)/.exec(t);return [t.includes('Maîtrise des notions'),t.includes('Transfert'),m&&[m[1],m[2],m[3]]]}""")
    ck("profil : bloc Maîtrise des notions (1 connaissance, 0 utilisation, 1 transfert)",r==[True,True,["1","0","1"]],r)
    r=ev("""async()=>{await setUI('en');prog('p');const t=document.body.innerText;await setUI('fr');return t.includes("Mastery of what you've learned")&&t.includes('Knowledge')&&!t.includes('Maîtrise des notions')}""")
    ck("profil en anglais : bloc traduit",r,r)
    ck("aucune erreur JavaScript",not errs,errs[:3])
    b.close()
print(f"\n{sum(R)}/{len(R)} OK");sys.exit(0 if all(R) else 1)
