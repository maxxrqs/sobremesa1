# Module filmé (16/12, lot 1) : moteur de montage + thème du marché.
# Vérifie : film dans les étapes de l'unité « Manger et boire » (5 langues), aucun film ailleurs ni en mode test ;
# plan d'ouverture à la 1re question ; plan choisi d'après la notion (objet, nombre, verbe, lieu, phrase) ; illustration seulement
# après la bonne réponse ; plan figé après une erreur ; grue de fin sur l'écran de fin ; mouvement réduit = image fixe ; coût d'une image.
# Usage : python3 tests/rangesrv.py 8774 .  puis  python3 tests/cine_marche.py http://127.0.0.1:8774/ [page]
import sys,os
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# une étape de l'unité Comida (ou une autre étape), réponses fausses avec la probabilité pk
RUN=r"""(a)=>{const [lang,lvl,seed,want,pk,ix]=a;SEED_(seed);CLR_(lang,lvl);S.pthAll=1;const M=pathPlan().map,it=pathItems();
 const u=(it.find(x=>M[x.id]&&M[x.id].lk==='V:Comida')||{}).u;let ids=it.filter(x=>want==='in'?x.u===u:x.u!==u).map(x=>x.id).filter(id=>M[id]&&!M[id].sit&&/^[vzk]/.test(id));
 const out={u,ids:ids.slice(0,3),qs:[],er:[]};const id=ids[ix||0];out.id=id;if(!id)return out;
 DISC=null;R={mode:"x"};try{pstart(id);if(DISC)discGo();if(document.querySelector('.cns'))consStart(id)}catch(e){out.er.push(String(e))}
 let g=0;while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q,st=document.querySelector('#app .lm.cnOn')&&document.querySelector('body>.cnFull:not(.cnEnd)'),mas=document.querySelector('#app .lm>.mas');
   const x={n:R.n,ty:q.ty,mod:MODL[q.ty]||'ce',cmb:[...document.querySelectorAll('#app .lm .cmb')].some(e=>getComputedStyle(e).display!=='none'),key:q.key||null,st:!!st,masVis:mas?getComputedStyle(mas).display!=='none':false,shot:CINE.ST.shot,post:CINE.ST.post,ph:CINE.ST.ph,d:Object.assign({},CINE.ST.d)};
   try{if(q.p2){p2LSkip()}else{R.done=false;const ko=Math.random()<pk;x.ko=ko;fin(ko?0:1,q.sol||"",q.key||null);x.ph2=CINE.ST.ph;x.shot2=CINE.ST.shot;x.frozen=!!(st&&st.classList.contains('cnKo'))}R.n++;next()}catch(e){out.er.push(String(e));break}
   out.qs.push(x)}
 const e=document.querySelector('#app .q.end');out.end=!!e;out.endSt=!!(e&&document.querySelector('body>.cnFull.cnEnd'));out.endShot=CINE.ST.shot;out.ok=R&&R.ok;return out}"""
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":390,"height":844});pg=c.new_page();pe=[];pg.on("pageerror",lambda e:pe.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H)
  ck("module chargé",pg.evaluate("()=>typeof CINE==='object'&&!!document.getElementById('sm-cine')"))
  allq=[]
  for l in ["es","ca","va","gl","eu"]:
    r=pg.evaluate(RUN,[l,1,7,"in",.3]);qs=r["qs"];allq+=qs
    ck(f"{l} : étape de l'unité du marché jouée sans erreur ({r['ids'][:1]})",qs and not r["er"],r)
    ck(f"{l} : un plan à chaque question, compagnon de leçon remplacé",all(q["st"] and not q["masVis"] for q in qs),[(q["n"],q["st"],q["masVis"]) for q in qs])
    ck(f"{l} : ouverture en plan large",qs and qs[0]["shot"]=="open",qs[:1])
    ck(f"{l} : titre du chapitre dans la langue apprise",qs and qs[0]["d"].get("title") and qs[0]["d"]["title"][0].isupper(),qs[0]["d"] if qs else "")
    ck(f"{l} : bonne réponse → plan d'illustration ; erreur → plan figé",all((q["ph2"]=="post" and q["shot2"]==q["post"]) if not q.get("ko") else (q["frozen"] and q["ph2"]=="pre") for q in qs if "ko" in q),[(q["n"],q.get("ko"),q["ph2"],q["frozen"]) for q in qs])
    ck(f"{l} : grue de fin sur l'écran de fin",r["end"] and r["endSt"] and r["endShot"]=="crane",(r["end"],r["endSt"],r["endShot"]))
  for ix in range(1,9):
    r=pg.evaluate(RUN,["es",1,20+ix,"in",.2,ix])
    if r.get("id"):allq+=r["qs"];print(r["id"],[(q["n"],q["st"]) for q in r["qs"]],r["endSt"],r["end"]) if not all(q["st"] for q in r["qs"]) or not r["endSt"] else None;ck(f"es : étape {r['id']} de l'unité, film sans erreur",r["qs"] and not r["er"] and all(q["st"] for q in r["qs"]) and r["endSt"],r["er"])
  pre_ok=all(q["shot"] in ("open","dlg","num","crowd","sky","ear","earB","mic","micB","chalk","list","read","walk") for q in allq)
  MP={"co":("ear","earB"),"eo":("mic","micB"),"ee":("chalk","list"),"ce":("read","walk")}
  coh=[(q["ty"],q["mod"],q["shot"]) for q in allq if q["shot"] not in ("open","dlg","num") and q["shot"] not in MP.get(q["mod"],())]
  ck("plan de la question conforme à la compétence (écoute, parole, écriture, lecture) dans au moins 95 % des cas",len(coh)<=len(allq)*.05,coh[:8])
  ck("flamme de série masquée pendant le film",all(not q["cmb"] for q in allq),[q["n"] for q in allq if q["cmb"]][:5])
  ck("pendant la question, jamais de plan qui montre la réponse (révélation après la bonne réponse)",pre_ok and all(not q["d"].get("_rev") for q in allq))
  # variété : jamais deux fois de suite le même plan neutre ni la même mise en scène d'objet ; au moins 6 scènes différentes sur 10 questions
  sig=[(q["shot"],q["post"],q["d"].get("v"),q["d"].get("stk")) for q in allq]
  rep=sum(1 for a,b in zip(allq,allq[1:]) if a["n"]+1==b["n"] and (a["shot"]==b["shot"] or (a["post"]=="obj" and b["post"]=="obj" and a["d"].get("v")==b["d"].get("v"))))
  ck("pas deux fois de suite la même scène",rep==0,rep)
  rep3=0
  for s0 in [allq[i:i+10] for i in range(0,len(allq),10)]:
    for i,q in enumerate(s0):
      for o in s0[max(0,i-3):i]:
        if o["n"]<q["n"] and (o["post"],o["d"].get("v"),o["d"].get("stk"))==(q["post"],q["d"].get("v"),q["d"].get("stk")):rep3+=1
  ck("scène de réponse différente des 3 précédentes",rep3==0,rep3)
  steps=[allq[i:i+10] for i in range(0,len(allq),10)]
  ck("au moins 6 scènes différentes sur 10 questions",all(len(set((q["shot"],q["post"],q["d"].get("v"),q["d"].get("stk")) for q in s))>=6 for s in steps if len(s)==10),[len(set((q["shot"],q["post"],q["d"].get("v"),q["d"].get("stk")) for q in s)) for s in steps])
  kinds={};[kinds.__setitem__(q["post"],kinds.get(q["post"],0)+1) for q in allq]
  print("  plans d'illustration :",kinds)
  ck("plusieurs types de plans dans l'unité (objet, phrase…)",len(kinds)>=3,kinds)
  # cohérence notion → plan
  co=pg.evaluate("""()=>{CLR_('es',1);const T=(q)=>CINE.plan(q)[0],o={};
   o.pan=T({key:'el pan',w:['el pan','le pain',1]});o.naranja=T({key:'la naranja',w:['la naranja',"l'orange",1]});o.cuatro=T({key:'cuatro',w:['cuatro','quatre',1]});
   o.plaza=T({key:'la plaza',w:['la plaza','la place',1]});o.expr=T({key:'e:¿Cuánto cuesta?',say:'¿Cuánto cuesta?'});o.gram=T({key:'q:es:1'});o.caliente=T({key:'caliente',w:LP.find(x=>x[0]==='caliente')});
   o.comer=T({key:'v:comer'});o.hola=T({key:'hola',w:['hola','salut',1]});o.caro=T({key:'caro',w:LP.find(x=>x[0]==='caro')});o.mercado=T({key:'el mercado',w:['el mercado','le marché',2]});
   CLR_('ca',1);const w=ALL.find(x=>x[1]==="le pain");o.ca_pan=T({key:w[0],w});return o}""")
  exp={"pan":"obj","naranja":"obj","cuatro":"num","plaza":"place","expr":"dlg","gram":"walk","caliente":"adj","hola":"dlg","caro":"adj","mercado":"open2","ca_pan":"obj"}
  ck("notion → plan (objet, nombre, lieu, phrase, adjectif, grammaire, autre langue)",all(co[k]==v for k,v in exp.items()),co)
  ck("verbe → geste d'un compagnon",co["comer"]=="act",co)
  # hors de l'unité : pas de film ; mode test : pas de film
  r=pg.evaluate(RUN,["es",1,8,"out",0]);ck("étape d'une autre unité : pas de film",r["qs"] and not any(q["st"] for q in r["qs"]) and not r["endSt"],r["qs"][:2])
  # mouvement réduit : image fixe (aucune boucle d'animation)
  c2=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":390,"height":844},reduced_motion="reduce");p2=c2.new_page();p2.goto(BASE+PAGE);p2.wait_for_timeout(2500)
  p2.evaluate("()=>{try{FX.play=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");p2.evaluate(H)
  rm=p2.evaluate("""()=>{SEED_(3);CLR_('es',1);S.pthAll=1;const M=pathPlan().map,it=pathItems(),u=it.find(x=>M[x.id]&&M[x.id].lk==='V:Comida').u,id=it.find(x=>x.u===u&&/^v/.test(x.id)).id;DISC=null;pstart(id);if(DISC)discGo();
    const st=document.querySelector('body>.cnFull');return {st:!!st,raf:CINE.ST.raf,drawn:st?st.querySelectorAll('svg *').length:0}}""")
  ck("mouvement réduit : image fixe dessinée, sans boucle",rm["st"] and rm["raf"]==0 and rm["drawn"]>20,rm)
  # toucher le plan : passe à la fin du plan
  sk=pg.evaluate("""()=>{SEED_(5);CLR_('es',1);S.pthAll=1;const M=pathPlan().map,it=pathItems(),u=it.find(x=>M[x.id]&&M[x.id].lk==='V:Comida').u,id=it.find(x=>x.u===u&&/^v/.test(x.id)).id;DISC=null;R={mode:"x"};pstart(id);if(DISC)discGo();if(document.querySelector(".cns"))consStart(id);
    const st=document.querySelector('#app .lm.cnOn');st.click();return {late:(performance.now()-CINE.ST.t0)/1000}}""")
  ck("un toucher sur le plan le termine (toujours passable)",sk["late"]>=2.2,sk)
  # coût d'une image (rendu complet du plan le plus chargé)
  ms=pg.evaluate("""()=>{const el=document.querySelector('.cnFull');if(!el)return 99;CINE.ST.el=el;const sh=['open','obj','dlg','act','num','place','walk','crane'],t0=performance.now();let n=0;
    for(let k=0;k<6;k++)for(const s of sh){CINE.ST.shot=s;CINE.ST.ph='post';CINE.ST.d={title:'El mercado',word:'la naranja',it:'naranja',text:'¿Cuánto cuesta?',vb:'pay'};CINE.frame(1.1);n++}return (performance.now()-t0)/n}""")
  print(f"  coût moyen d'une image : {ms:.2f} ms")
  ck("une image coûte moins de 8 ms (24 i/s)",ms<8,ms)
  # plein écran : la scène couvre tout l'écran, derrière la carte ; on quitte la leçon → la scène disparaît
  fs=pg.evaluate("""()=>{SEED_(6);CLR_('es',1);S.pthAll=1;const M=pathPlan().map,it=pathItems(),u=it.find(x=>M[x.id]&&M[x.id].lk==='V:Comida').u,id=it.find(x=>x.u===u&&/^v/.test(x.id)).id;DISC=null;R={mode:"x"};pstart(id);if(DISC)discGo();if(document.querySelector(".cns"))consStart(id);
    const f=document.querySelector('body>.cnFull'),r=f.getBoundingClientRect(),q=document.querySelector('#app .q').getBoundingClientRect(),z=+getComputedStyle(document.getElementById('app')).zIndex;
    const o={w:r.width,h:r.height,W:innerWidth,H:innerHeight,qBot:q.bottom,z};home();return new Promise(res=>setTimeout(()=>{o.after=!!document.querySelector("body>.cnFull");res(o)},80))}""")
  ck("scène en plein écran derrière la carte, carte en bas de l'écran",fs["w"]==fs["W"] and fs["h"]==fs["H"] and fs["z"]>=1 and fs["qBot"]>=fs["H"]-60,fs)
  ck("retour à l'accueil : la scène disparaît",not fs["after"],fs)
  # la scène tient entière au-dessus de la carte, avant et après la réponse (carte agrandie)
  vis=pg.evaluate("""()=>{SEED_(9);CLR_('es',1);S.pthAll=1;const M=pathPlan().map,it=pathItems(),u=it.find(x=>M[x.id]&&M[x.id].lk==='V:Comida').u,id=it.find(x=>x.u===u&&/^v/.test(x.id)).id;DISC=null;R={mode:"x"};pstart(id);if(DISC)discGo();if(document.querySelector(".cns"))consStart(id);
    const chk=()=>{const g=CINE.geo(),W=innerWidth,q=document.querySelector('#app .q').getBoundingClientRect().top,bot=(g.ty+220*g.k)*W/390;return bot<=q+14*g.k*W/390+1&&g.ty>=-1};const a=chk();R.done=false;fin(1,R.q.sol||'',R.q.key||null);
    return new Promise(res=>setTimeout(()=>res({a,b:chk(),sy:scrollY}),150))}""")
  ck("scène entière visible au-dessus de la carte, avant et après la réponse",vis["a"] and vis["b"],vis)
  # le compagnon choisi dans l'appli est le personnage principal ; les deux autres tiennent les étals
  ro=pg.evaluate("""()=>{const o={};for(const m of ['gecko','toro','lora']){S.mas=m;const el=document.querySelector('.cnFull')||document.body.appendChild(Object.assign(document.createElement('div'),{className:'cnFull',innerHTML:'<svg></svg>'}));
    CINE.ST.el=el;CINE.ST.shot='obj';CINE.ST.ph='post';CINE.ST.d={title:'x',word:'el pan',it:'pan',v:'basket',stk:'pescado'};CINE.ST.g={vbH:400,k:1,tx:0,ty:0};CINE.frame(2);
    o[m]=[...el.querySelectorAll('g.cnC')].map(g=>g.getAttribute('data-c').split('|')[0])}return o}""")
  ck("compagnon choisi = personnage principal (panier), les autres au comptoir",all(ro[m][-1]==m and m not in ro[m][:-1] for m in ro),ro)
  ck("aucune erreur JavaScript",not pe,pe[:3])
  b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
