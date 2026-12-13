# Nouveautés ancrées en phrase (13/12) : un débutant A1 simulé suit le parcours (hasard contrôlé, 3 graines × 14 étapes, 5 langues).
# Mesure le nombre de nouveautés par séance de 60 questions, la part des mots nouveaux écrits dans une phrase (ctxP…) et
# reconnus dans une phrase (ctxC), le délai avant cette production, la réussite moyenne des étapes ; vérifie la mise en pratique
# proposée au-delà de APCFG.max mots en attente (« Continuer quand même » possible) et la limite de 3 nouveautés en A1.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/nouveautes_phrase.py http://127.0.0.1:8772/ [page] [ancienne_page]
import sys,os,statistics as st
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
OLD=sys.argv[3] if len(sys.argv)>3 else None
src=open(os.path.join(os.path.dirname(__file__),"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
PR={"ctxP","zdT","ztT","build","itrE","itfE","irpE","irp","replyQ","p2W","speakC","speakQ"}
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:600],flush=True)
J=r"""(a)=>{const [lang,seed,steps]=a;SEED_(seed);S.dsd={};CLR_(lang,1);const out=[],er=[];
 for(let s=0;s<steps;s++){let it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));if(!it)break;const st=pathPlan().map[it.id];
  const rec={id:it.id,disc:[],qs:[]};
  if(st.sit){IM=null;P2=null;try{pstart(it.id);if(P2&&P2.k==="ep"&&!IM)p2Skip();if(IM){IM.n=8;IM.ok=6;imEnd()}}catch(e){er.push(String(e))}out.push(rec);continue}
  DISC=null;R={mode:"x"};const ds0=new Set(Object.keys(S.ds||{}));try{pstart(it.id);if(DISC){rec.disc=DISC.items.map(x=>x.k).filter(k=>!/^[tr]:/.test(k));rec.da=DISC.items.length;discGo()}if(document.querySelector('.cns')){rec.app=!!(S.cns[adKey()]||{}).ap;consStart(it.id)}}catch(e){er.push(String(e))}
  let g=0;while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q;rec.qs.push({ty:q.ty||(q.p2?"p2W":"?"),key:q.key||null});
    try{if(q.p2)p2LSkip();else{R.done=false;fin(Math.random()<(.6+.35*HSH_(q.key||"x"))*Math.pow(.9,Math.max(0,(MKA[q.ty]||2)-1)),q.sol||"",q.key||null)}R.n++;next()}catch(e){er.push(String(e));break}}
  /* parcours guidé : la découverte peut venir après les questions de rappel (en cours d'étape) */
  if(!rec.disc.length){const nk=Object.keys(S.ds||{}).filter(k=>!ds0.has(k)&&!/^[tr]:/.test(k)&&!k.includes("|"));const wk=new Set((st.ws||[]).map(w=>w[0]));rec.disc=nk.filter(k=>wk.has(k));if(rec.disc.length)rec.da=rec.disc.length}
  rec.ok=R&&R.ok;out.push(rec)}
 return {out,er:er.slice(0,3)}}"""
def run(pg,lang,seeds=(11,22,33),n=14):
  tot=ok=okc=apps=0;dl=[];n60=[];oks=[];er=[];dmax=0;da=0;nq=0
  for sd in seeds:
    r=pg.evaluate(J,[lang,sd,n]);er+=r["er"];ql=[];disc=[];c60=0
    for x in r["out"]:
      if x["qs"] and len(ql)<60:c60+=len(x["disc"])
      if x["id"][0]=="v":disc+=[(len(ql),k) for k in x["disc"]];dmax=max(dmax,len(x["disc"]))
      apps+=bool(x.get("app"));da+=x.get("da",0);nq+=len(x["qs"])
      if x["qs"]:oks.append(x["ok"] or 0)
      ql+=x["qs"]
    n60.append(c60)
    for pos,k in disc:
      tot+=1;j=next((j for j,q in enumerate(ql[pos:]) if q["ty"] in PR and q["key"]==k),None)
      if j is not None:ok+=1;dl.append(j)
      okc+=any(q["ty"] in PR|{"ctxC"} and q["key"]==k for q in ql[pos:])
  return dict(r60=round(60*da/max(1,nq),1),n60=st.median(n60),tot=tot,ph=ok/max(1,tot),phc=okc/max(1,tot),dl=st.median(dl) if dl else None,apps=apps,ok=st.mean(oks),er=er,dmax=dmax)
def page(b,u):
  c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page();pg.goto(u);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H);return pg
with sync_playwright() as p:
  b=p.chromium.launch();pg=page(b,BASE+PAGE)
  po=page(b,BASE+OLD) if OLD else None;OKN=[];OKO=[]
  for l in ["es","ca","va","gl","eu"]:
    old=run(po,l) if po else None;m=run(pg,l);print(l,{k:(round(v,2) if isinstance(v,float) else v) for k,v in m.items() if k!="er"},("ancienne :",{k:(round(v,2) if isinstance(v,float) else v) for k,v in old.items() if k!="er"}) if old else "",flush=True)
    ck(f"{l} : aucune erreur",not m["er"],m["er"])
    ck(f"{l} : 3 nouveautés au plus par étape de mots en A1",m["dmax"]<=3,m["dmax"])
    ck(f"{l} : au moins 60 % des mots nouveaux écrits dans une phrase",m["ph"]>=.6,m)
    ck(f"{l} : au moins 90 % des mots nouveaux vus en phrase (choix ou écrit)",m["phc"]>=.9,m)
    if old:ck(f"{l} : moins de nouveautés par tranche de 60 questions qu'avant, sur toute la séance ({m['r60']} contre {old['r60']})",m["r60"]<old["r60"],(m,old))
    if old:ck(f"{l} : plus de mots nouveaux écrits dans une phrase qu'avant ({m['ph']:.0%} contre {old['ph']:.0%})",m["ph"]>old["ph"],(m,old))
    if old:OKN.append(m["ok"]);OKO.append(old["ok"])
  # réussite (réponses simulées moins sûres sur les formats de production) : moyenne des 5 langues, pas plus de 0,4 point sous l'ancienne version
  if OKN:ck(f"réussite moyenne des étapes : {st.mean(OKN):.2f} contre {st.mean(OKO):.2f} avant (−0,4 au plus)",st.mean(OKN)>=st.mean(OKO)-.4,(OKN,OKO))
  # mise en pratique : proposée au-delà du plafond, facultative
  r=pg.evaluate("""()=>{SEED_(5);S.dsd={};CLR_('es',1);const t=dayN(),ws=ALL.filter(w=>(w[2]||1)===1).slice(0,9);ws.forEach(w=>{S.ds[adDK(w[0])]=1;S.dsd[adDK(w[0])]=t;S.sr[w[0]]={b:1,d:t+1,p:1,m:1,c:[1,0,0,0],n:1,k:0,s:t}});
    const n0=apPend().length,it=pathItems().find(x=>!x.done&&!x.lock&&x.id[0]==='v');DISC=null;pstart(it.id);const off=!!document.querySelector('.cns')&&/pratique/i.test(document.body.innerText),skip=[...document.querySelectorAll('.cns button')].some(b=>/consSkip/.test(b.getAttribute('onclick')||''));
    consStart(it.id);const tys=[];let g=0;while(R&&R.q&&R.n<10&&g++<12){tys.push(R.q.ty);R.done=false;fin(true,R.q.sol||'',R.q.key);R.n++;next()}
    return {n0,off,skip,tys,n1:apPend().length,back:R&&R.back}}""")
  ck("plafond : mise en pratique proposée au-delà de 8 mots en attente, « Continuer quand même » possible",r["n0"]>=9 and r["off"] and r["skip"],r)
  ck("mise en pratique : exercices en phrase sur les mots en attente, qui en sortent",sum(t in("ctxC","ctxP") for t in r["tys"])>=8 and r["n1"]<=r["n0"]-4,r)
  b.close()
print(f"{sum(R)} / {len(R)} OK");sys.exit(0 if all(R) else 1)
