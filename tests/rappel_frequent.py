# Rappel sans propositions plus fréquent et gradué (13/12) : formats de sens ajoutés (es2fr, ctxC), taux selon le palier,
# repli après deux échecs, recours aux propositions, seuil de l'étape juste, 5 langues et interface traduite.
# Usage : python3 tests/rappel_frequent.py URL   (serveur : python3 tests/rangesrv.py 8774 .)
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
H=r"""
window.FRESH_=()=>{S.sr={};S.sc={};S.mi={};MKDC.clear();R.rcf=0};
window.ENT_=(p,n)=>({b:Math.min(5,p),d:dayN()+3,p,m:1,c:[1,p>=2?2:0,p>=3?2:0,p>=4?2:0],n:n==null?4:n,k:0,s:dayN()-1});
window.Q_=(ty,dif)=>{let q=null;for(let i=0;i<80&&!q;i++){q=ty==='ctxC'?NX.ctxC.mk(0):mkQ0(ty,0);if(q&&(!q.key||(dif&&mkDif(q.key)!==dif)||(!dif&&mkDif(q.key)===3)))q=null}return q};
window.SET_=(ty,p,n)=>{FRESH_();R.n=0;R.ok=0;R.done=false;const q=Q_(ty);if(!q)return null;S.sr[q.key]=ENT_(p,n);window.MR_=Math.random;Math.random=()=>0;R.q=rcPrep(q);Math.random=MR_;draw();
  return {key:q.key,rc:R.q.rc,input:!!document.getElementById('ti'),opts:document.querySelectorAll('.q .opt').length,help:!!document.getElementById('rch'),g:q.g,w:q.w,ty:q.ty,h:document.querySelector('.q h2').textContent}};
0;
"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block");pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate
    ev("()=>{S.lang='es';S.lvl=2;S.ob=0;build();XDIRTY=1;xens();save()}");ev(H)
    ev("()=>{start('Saludos')}");pg.wait_for_timeout(300)

    # ---------- taux gradués ----------
    r=ev("""()=>{FRESH_();const a=Q_('es2fr'),f=Q_('fr2es'),o=[];const T=(q,p,n)=>{S.sr[q.key]=ENT_(p,n);return rcRate(q)};
      o.push(T(a,0),T(a,1,1),T(a,1),T(a,2),T(a,4));o.push(T(f,1,1),T(f,1),T(f,2),T(f,3));
      const lv0=S.lvl;S.lvl=1;o.push(T(f,2),T(f,3));S.lvl=lv0;
      S.sr[a.key]=Object.assign(ENT_(2),{g:1});o.push(rcRate(a));
      const m=R.mode;R.mode='test';S.sr[a.key]=ENT_(2);o.push(rcRate(a));R.mode=m;return o}""")
    ck("sens : nouveau 0, palier 1 vu une fois 0, palier 1 → 50 %, palier ≥ 2 → toujours",r[0:5]==[0,0,.5,1,1],r)
    ck("production : palier 1 vu une fois 0, palier 1 → 35 %, palier exigé → toujours (règle d'origine)",r[5:9]==[0,.35,1,1],r)
    ck("A1 : palier 2 → 60 % (avant : jamais), palier 3 → toujours",r[9:11]==[.6,1],r)
    ck("jamais sur palier estimé ni en test",r[11:13]==[0,0],r)
    r=ev("""()=>{FRESH_();const a=Q_('es2fr'),f=Q_('fr2es');S.sr[a.key]=ENT_(1);S.sr[f.key]=ENT_(2);R.rcf=2;const o=[rcRate(a),rcRate(f)];
      S.sr[f.key]=ENT_(1);o.push(rcRate(f));R.rcf=0;return o}""")
    ck("repli après deux rappels manqués : taux partiels divisés par deux, règle d'origine intacte",r==[.25,1,.175],r)

    # ---------- es2fr de mémoire ----------
    s=ev("()=>SET_('es2fr',1)")
    ck("sens palier 1 (tirage favorable) : « Que veut dire » sans propositions, champ et bouton d'aide",s and s["rc"]==1 and s["input"] and s["opts"]==0 and s["help"],s)
    if s:
        r=ev("""(g)=>{const k=R.q.key,c0=S.sr[k].c.slice();document.getElementById('ti').value=g;rcChk();return {ok:R.ok,c:S.sr[k].c,c0,p:S.sr[k].p}}""",s["g"])
        ck("sens retrouvé : étape +1, preuve de compréhension (palier 2) ajoutée",r["ok"]==1 and r["c"][1]>r["c0"][1],r)
    r=ev("""()=>{const q={g:'la maison',w:['la casa','la maison']},t=[rcSens('maison',q),rcSens('Maison !',q),rcSens('maisn',q),rcSens('chien',q),rcSens('',q)];
      const q2={g:'bonjour, salut',w:['hola','bonjour, salut']};t.push(rcSens('salut',q2),rcSens('bonjour',q2));
      const q3={g:'être (état, lieu)',w:['estar','être (état, lieu)']};t.push(rcSens('etre',q3));const q4={g:'oui',w:['sí','oui']};t.push(rcSens('non',q4));return t}""")
    ck("notation du sens : article, ponctuation, accent, petite faute et variantes acceptés ; réponse fausse refusée",r==[True,True,True,False,False,True,True,True,False],r)

    # ---------- recours : échec puis propositions ----------
    s=ev("()=>SET_('es2fr',2)")
    if s:
        r=ev("""()=>{const k=R.q.key,e0=JSON.parse(JSON.stringify(S.sr[k]));document.getElementById('ti').value='zzzzqq';rcChk();const opts=document.querySelectorAll('.q .opt').length,note=!!document.querySelector('.rcm'),done=R.done;
          ans(R.q.o.indexOf(R.q.g));const e=S.sr[k];return {opts,note,done,ok:R.ok,p:e.p,p0:e0.p,b:e.b,b0:e0.b,rcf:R.rcf}}""")
        ck("sens faux : propositions + mot d'explication ; bonne réponse ensuite = étape +1 entière, aucun palier perdu",r["opts"]>=2 and r["note"] and not r["done"] and r["ok"]==1 and r["p"]>=r["p0"],r)
    s=ev("()=>SET_('fr2es',2)")
    if s:
        r=ev("""()=>{rcHelp(0);const rcf=R.rcf,opts=document.querySelectorAll('.q .opt').length;ans(R.q.o.indexOf(R.q.g));return {rcf,opts,ok:R.ok}}""")
        ck("« Voir les propositions » sans essai : réponse choisie comptée normalement, compte comme blocage pour le repli",r["opts"]>=2 and r["ok"]==1 and r["rcf"]>=1,r)

    # ---------- ctxC ----------
    s=ev("()=>SET_('ctxC',2)")
    ck("phrase en contexte (ctxC) palier 2 : phrase affichée avec le mot en gras, sens à écrire",s and s["rc"]==1 and s["input"] and s["opts"]==0 and ev("()=>!!document.querySelector('.q h2 .txt b.w')"),s)
    if s:
        r=ev("""(g)=>{document.getElementById('ti').value=g;rcChk();return {ok:R.ok}}""",s["g"])
        ck("ctxC : sens retrouvé → étape +1",r["ok"]==1,r)

    # ---------- fréquence réelle dans une étape ----------
    for lvl,pal in ((2,1),(2,2),(1,2)):
        r=ev("""([lvl,pal])=>{FRESH_();S.lvl=lvl;start('Saludos');const W=P('Saludos');W.forEach(w=>{S.sr[w[0]]=ENT_(pal)});
          let n=0,rc=0,old=0;for(let i=0;i<300;i++){R.done=false;R.rcf=0;let q=null;try{q=mkQ(pickType(),0)}catch(e){}if(!q)continue;n++;
            let was=false;if(['fr2es','conj','exc'].includes(q.ty)&&q.key){const e=mkGet(q.key);let d=2;try{d=mkDif(q.key)}catch(x){}was=!!e&&!e.g&&(e.p||0)>=Math.max(2,lv()<=1?3:0,d===3?3:0)}
            rcPrep(q);if(q.rc)rc++;if(was)old++}S.lvl=2;return {n,rc,old}}""",[lvl,pal])
        ck(f"niveau {'A1' if lvl==1 else 'A2'}, notions au palier {pal} : rappel sans propositions {r['rc']}/{r['n']} questions (règle d'avant : {r['old']})",r["rc"]>r["old"] and r["rc"]<=r["n"]*.6,r)

    # ---------- autres langues et interface ----------
    for L in ("ca","va","gl","eu"):
        ev(f"()=>{{S.lang='{L}';build();XDIRTY=1;xens();start(Object.keys(D)[0])}}");pg.wait_for_timeout(300)
        s=ev("()=>SET_('es2fr',2)")
        r=ev("""(g)=>{document.getElementById('ti').value=g;rcChk();return R.ok}""",s["g"]) if s else None
        ck(f"{L} : rappel de sens proposé et réussi",s and s["rc"]==1 and r==1,[s,r])
    ev("()=>{S.lang='es';build();XDIRTY=1;xens()}")
    for ui in ("en","de","it","pt"):
        ev(f"()=>setUI('{ui}')");pg.wait_for_timeout(600);ev("()=>{start('Saludos')}");pg.wait_for_timeout(200)
        s=ev("()=>SET_('es2fr',2)")
        r=ev("""()=>{const q=R.q,g=gl(q.g);document.getElementById('ti').value=g;rcChk();return {ok:R.ok,g}}""") if s else None
        ck(f"interface {ui} : sens écrit dans la langue de l'interface accepté, consigne traduite",s and s["rc"]==1 and r["ok"]==1 and "Que veut" not in s["h"],[s,r])
    ev("()=>setUI('fr')")
    ck("aucune erreur JavaScript",not errs,errs)
    b.close()
print(f"{sum(R)}/{len(R)} OK");sys.exit(0 if all(R) else 1)
