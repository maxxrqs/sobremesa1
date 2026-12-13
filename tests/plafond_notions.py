# Plafond des nouveautés étendu aux expressions et à la grammaire (13/12 soir).
# Vérifie, dans les 5 langues et de A1 à C1 : les règles et temps découverts sont datés (S.dsd) et comptent dans le plafond ;
# la mise en pratique est proposée au-delà de APCFG.max notions en attente, quel qu'en soit le type ; la séance pratique chaque type par écrit
# et lève l'attente ; dans les étapes d'expressions et de grammaire, un exercice écrit ancre la notion ; la mise en situation reprend un point de grammaire.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/plafond_notions.py http://127.0.0.1:8772/ [page]
import sys,os
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
src=open(os.path.join(os.path.dirname(__file__),"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# parcours simulé : à chaque étape de nouveautés, l'état du plafond ; réponses justes à 80 %
SIM=r"""(a)=>{const [lang,lvl,seed,steps]=a;SEED_(seed);CLR_(lang,lvl);S.dsd={};S.aph={};const out=[],er=[];
 for(let s=0;s<steps;s++){let it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));if(!it)break;const st=pathPlan().map[it.id];
  if(st.sit){IM=null;P2=null;try{pstart(it.id);if(P2&&P2.k==="ep"&&!IM)p2Skip();if(IM){IM.n=8;IM.ok=6;imEnd()}}catch(e){er.push(String(e))}continue}
  const A0=apAll(),rec={id:it.id,nw:!!st.nw,n0:A0.n,w0:A0.w.length,x0:A0.x.length,g0:A0.g.length,qs:[]};
  DISC=null;R={mode:"x"};try{pstart(it.id);if(DISC)discGo();if(document.querySelector('.cns')){rec.cns=(S.cns[adKey()]||{}).ap?"ap":"fr";rec.txt=document.querySelector('.cns .sub').textContent;consStart(it.id)}}catch(e){er.push(String(e))}
  let g=0;while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q;rec.qs.push({ty:q.ty||"?",key:q.key||null,ap:!!q.ap,apg:q.apg||null,zh:q.zh||null});
    try{if(q.p2)p2LSkip();else{R.done=false;fin(Math.random()<.8?1:0,q.sol||"",q.key||null)}R.n++;next()}catch(e){er.push(String(e));break}}
  const A1=apAll();rec.n1=A1.n;rec.g1=A1.g.length;rec.x1=A1.x.length;out.push(rec)}
 const dk=Object.keys(S.dsd||{});return {out,er:er.slice(0,3),dr:dk.filter(k=>k.includes("|r:")).length,dt:dk.filter(k=>k.includes("|t:")).length,de:dk.filter(k=>k.includes("|e:")).length,ph:Object.keys(S.aph||{}).length}}"""
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H)
  for l in ["es","ca","va","gl","eu"]:
    for lv in ([1,2,3,4,5] if l=="es" else [1,3]):
      r=pg.evaluate(SIM,[l,lv,7+lv,22]);o=r["out"]
      ck(f"{l} niv {lv} : aucune erreur",not r["er"],r["er"])
      ck(f"{l} niv {lv} : règles/temps découverts datés ({r['dr']} règles, {r['dt']} temps, {r['de']} expressions) et pratiqués ({r['ph']})",(r["dr"]+r["dt"]>0 and r["ph"]>0) or not any(x["id"][0] in "gt" and x["qs"] for x in o),r)
      # plafond : une étape de nouveautés ne commence jamais avec APCFG.max notions en attente sans proposer la mise en pratique (ou la consolidation)
      # (au plus une proposition par étape : une étape déjà proposée puis reprise n'est pas comptée)
      vu=set();bad=[]
      for x in o:
        if x["nw"] and x["n0"]>=8 and not x.get("cns") and x["id"][0] in "vegt" and x["id"] not in vu:bad.append(x)
        if x.get("cns"):vu.add(x["id"])
      ck(f"{l} niv {lv} : plafond respecté pour tous les types (max en attente {max([x['n0'] for x in o] or [0])})",not bad,bad[:2])
      # ancrage : chaque étape de grammaire / d'expressions a posé au moins un exercice écrit ancré (ap)
      gx=[x for x in o if x["id"][0] in "egt" and x["qs"]]
      ok=[x for x in gx if any(q["ap"] for q in x["qs"]) or x["g0"]==0 and x["id"][0]!="e"]
      ck(f"{l} niv {lv} : exercice écrit ancré dans les étapes d'expressions/grammaire ({len(ok)}/{len(gx)})",len(ok)>=.8*len(gx),[(x["id"],[q["ty"] for q in x["qs"]]) for x in gx if x not in ok][:3])
      zs=[x for x in o if x["id"][0]=="z"]
      if zs:ck(f"{l} niv {lv} : mises en situation de 10 questions au plus ({len(zs)})",all(len(x["qs"])<=10 for x in zs),zs[:1])
  # mise en pratique déclenchée par des expressions et de la grammaire seules (aucun mot en attente)
  for l in ["es","ca","va","gl","eu"]:
    r=pg.evaluate("""(l)=>{SEED_(3);CLR_(l,2);S.dsd={};S.aph={};const t=dayN(),pf=l+"|";
      const xs=XP.filter(x=>x.l<=2).slice(0,5);xs.forEach(x=>{S.ds[adDK("e:"+x.e)]=1;S.dsd[pf+"e:"+x.e]=t;delete S.sr["e:"+x.e]});
      const ex=EX.filter(x=>x.l<=2&&EQ.some(q=>q.c===x.c&&q.l<=2)).slice(0,2);ex.forEach(r=>{const k="r:"+l+":"+r.c+":"+r.t;S.ds[k]=1;S.dsd[pf+k]=t});
      const tl=(TLAD[l]||[])[1]||[];const tk=tl[0];if(tk){S.ds["t:"+l+":"+tk]=1;S.dsd[pf+"t:"+l+":"+tk]=t}
      const A=apAll();const it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!x.opt&&!x.sit&&!x.zs&&pathPlan().map[x.id].nw);if(!it)return{err:"pas d'étape"};
      R={mode:"x"};DISC=null;pstart(it.id);const cns=!!document.querySelector('.cns'),txt=cns?document.querySelector('.cns .sub').textContent:"";
      if(!cns)return{A:[A.w.length,A.x.length,A.g.length],cns};consStart(it.id);const qs=[];let g=0;
      while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q;qs.push([q.ty,q.key,!!q.apg]);R.done=false;fin(1,q.sol||"",q.key||null);R.n++;next()}
      const B=apAll();return{A:[A.w.length,A.x.length,A.g.length],B:[B.w.length,B.x.length,B.g.length],cns,txt,qs}}""",l)
    ck(f"{l} : mise en pratique proposée pour {r.get('A')} (mots, expressions, grammaire) en attente",r.get("cns") and "grammaire" in r.get("txt",""),r)
    if r.get("qs"):
      tys={q[0] for q in r["qs"]}
      ck(f"{l} : la séance pratique expressions (ctxP) et grammaire (excT/conjT) : {sorted(tys)}","ctxP" in tys and (tys & {"excT","conjT"}),r["qs"])
      ck(f"{l} : après la séance réussie, plus rien en attente ({r['B']})",sum(r["B"])==0,r)
  # mise en situation : un point de grammaire de la paire remplace un message à choix
  for l in ["es","ca","va","gl","eu"]:
    r=pg.evaluate("""(l)=>{SEED_(4);CLR_(l,2);S.dsd={};S.aph={};const M=pathPlan().map,z=pathPlan().flat.find(x=>x.zs&&x.gr&&x.gr.length);if(!z)return{none:1};
      z.gr.forEach(id=>{const y=M[id];(y.tn?["t:"+l+":"+y.tn[0]]:(y.ru||[]).map(r=>"r:"+l+":"+r.c+":"+r.t)).forEach(k=>{S.ds[k]=1;S.dsd[l+"|"+k]=dayN()})});
      [...(z.ws||[])].forEach(w=>{S.ds[adDK(w[0])]=1});[...(z.xs||[])].forEach(e=>{S.ds[adDK("e:"+e)]=1});
      zsStart(z.id,z);const q=R.zq.find(q=>q.apg);const n=R.zq.length;if(!q)return{n,tys:R.zq.map(q=>q.ty)};
      const i=R.zq.indexOf(q);R.n=i;R.q=zsQ();R.done=false;fin(1,"",R.q.key||null);return{n,ty:q.ty,zh:q.zh,ok:q.apg.every(k=>(S.aph||{})[k]),zt:R.zq.filter(q=>q.ty==="zt").length}}""",l)
    if r.get("none"):ck(f"{l} : aucune mise en situation avec grammaire au niveau 2",False,r);continue
    ck(f"{l} : mise en situation avec un exercice de grammaire ({r.get('ty')}), {r.get('n')} questions, point validé",(r.get("ty") or "")[:3] in ("exc","con") and r.get("n")<=10 and r.get("ok") and r.get("zt")==1,r)
  ck("aucune erreur de page",not er,er[:3])
  b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
