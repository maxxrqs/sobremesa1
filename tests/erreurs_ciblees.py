# Erreurs ciblées (13/12, demande de Max) : après une erreur, la règle ou le sens est réexpliqué (explication déjà ouverte),
# puis la même notion revient plus tard dans la séance (jamais à la question suivante), une seule fois, sous une autre forme si possible.
# Pas de reprise dans les mises en situation (dialogue suivi). La séance garde 10 questions ; rien en mode test ; libellés variés et traduits dans les 5 interfaces.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/erreurs_ciblees.py http://127.0.0.1:8772/ [page]
import sys,os,json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# étapes du parcours : réponses fausses avec la probabilité pk, sinon justes ; relevé de chaque question et de la correction affichée
SIM=r"""(a)=>{const [lang,lvl,seed,steps,pk]=a;SEED_(seed);CLR_(lang,lvl);const out=[],er=[];
 for(let s=0;s<steps;s++){let it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));if(!it)break;const st=pathPlan().map[it.id];
  if(st.sit){IM=null;P2=null;try{pstart(it.id);if(P2&&P2.k==="ep"&&!IM)p2Skip();if(IM){IM.n=8;IM.ok=6;imEnd()}}catch(e){er.push(String(e))}continue}
  DISC=null;R={mode:"x"};try{pstart(it.id);if(DISC)discGo();if(document.querySelector('.cns'))consStart(it.id)}catch(e){er.push(String(e))}
  const rec={id:it.id,zs:!!R.zs,qs:[]};let g=0;
  while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q,rv=document.querySelector('#app .q .rvb');
    const x={n:R.n,ap:!!q.ap,rvw:!!q.rvw,ty:q.ty||"?",key:q.key||null,rpz:!!q.rpz,rpl:q.rpl||null,rvb:rv?rv.textContent:null,p2:!!q.p2};
    try{if(q.p2)p2LSkip();else{R.done=false;const ko=Math.random()<pk;x.ko=ko;fin(ko?0:1,q.sol||"",q.key||null);
      const d=document.querySelector('#fb details.why');x.why=d?(d.open?"open":"closed"):null}R.n++;next()}catch(e){er.push(String(e));break}
    rec.qs.push(x)}
  rec.rpd=R&&R.rpd?[...R.rpd]:[];out.push(rec)}
 return {out,er:er.slice(0,3)}}"""
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page();pe=[];pg.on("pageerror",lambda e:pe.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");pg.evaluate(H)
  ttl={"rep":0,"same":0,"miss":0,"elig":0,"why_ko":0,"why_ko_open":0,"why_ok_open":0,"first":0,"noted":0}
  for l in ["es","ca","va","gl","eu"]:
    for lv in ([1,3,5] if l=="es" else [1,3]):
      r=pg.evaluate(SIM,[l,lv,11+lv,14,.3]);o=r["out"]
      ck(f"{l} niv {lv} : aucune erreur",not r["er"],r["er"])
      bad=[]
      for st in o:
        qs=st["qs"]
        if qs and len(qs)!=10 and not any(q["p2"] for q in qs):bad.append(("longueur",st["id"],len(qs)))
        rp=[q for q in qs if q["rpz"]]
        if len(rp)>3:bad.append(("plus de 3",st["id"]))
        ks=[q["key"] for q in rp]
        if len(ks)!=len(set(ks)):bad.append(("deux fois",st["id"],ks))
        for q in rp:
          prev=[x for x in qs if x["n"]<q["n"] and x["key"]==q["key"] and x.get("ko") and not x["rpz"]]
          if not prev:bad.append(("sans erreur avant",st["id"],q));continue
          e=prev[0]
          if q["n"]-e["n"]<2:bad.append(("trop tôt",st["id"],e["n"],q["n"]))
          if not q["rvb"] or q["rpl"] not in ("On y revient","Retour sur ce point","Encore une fois","Revoyons ça"):bad.append(("libellé",q))
          ttl["rep"]+=1;ttl["same"]+=q["ty"]==e["ty"]
        # notions retenues pour une reprise (erreur sur la notion cible, avec de la place dans la séance) : reposées ou non
        for k in st["rpd"]:
          ttl["elig"]+=1;m=not any(y["rpz"] and y["key"]==k for y in qs);ttl["miss"]+=m
          if m and os.environ.get("DBG"):print("  manque",l,lv,st["id"],k,[(y["n"],y["ty"],y["key"]==k,y.get("ko"),y["ap"],y["rvw"],y["p2"]) for y in qs])
        for x in qs:
          if x.get("ko") and x["why"]:ttl["why_ko"]+=1;ttl["why_ko_open"]+=x["why"]=="open"
          if x.get("ko") is False and x["why"]=="open":ttl["why_ok_open"]+=1
        # première erreur sur une notion, assez tôt, hors mise en situation : retenue pour une reprise (sauf plafond de 3)
        if not st["zs"]:
          f=[x["key"] for x in qs if x.get("ko") and x["key"] and not x["rpz"] and x["n"]<=7]
          ttl["first"]+=len(set(f));ttl["noted"]+=len(st["rpd"])
      ck(f"{l} niv {lv} : reprises conformes (10 questions, ≤3, une fois, ≥2 questions après l'erreur, libellé)",not bad,bad[:3])
  ck(f"notions ratées retenues pour une reprise : {ttl['noted']}/{ttl['first']} (erreur sur la notion cible, plafond de 3 par séance)",ttl["first"]>20 and ttl["noted"]>=.5*ttl["first"],ttl)
  ck(f"notions retenues effectivement reposées dans la séance : {ttl['elig']-ttl['miss']}/{ttl['elig']}",ttl["elig"]>20 and ttl["miss"]<=.15*ttl["elig"],ttl)
  ck(f"reprise sous une autre forme : {ttl['rep']-ttl['same']}/{ttl['rep']}",ttl["rep"]>0 and ttl["same"]<=.25*ttl["rep"],ttl)
  ck(f"après une erreur, l'explication est ouverte ({ttl['why_ko_open']}/{ttl['why_ko']}) ; jamais après une réussite ({ttl['why_ok_open']})",ttl["why_ko"]>5 and ttl["why_ko_open"]==ttl["why_ko"] and ttl["why_ok_open"]==0,ttl)
  # mode test et séance libre sans clé : aucune reprise
  r=pg.evaluate("""()=>{SEED_(5);CLR_("es",2);R={mode:"test",n:0};rpNote({ty:"es2fr"},"x",0);const a=!R.rpq;R={mode:"lesson",n:8};rpNote({ty:"es2fr"},"x",0);return [a,!R.rpq]}""")
  ck("aucune reprise en mode test ni sans place (erreur à la question 9)",r==[True,True],r)
  # traductions des libellés dans les 4 interfaces traduites (le français est la source)
  K=["On y revient","Retour sur ce point","Encore une fois","Revoyons ça","Cette fois, c'est bon ! 💪","Bien rattrapé ! 💪","Corrigé ! 💪"]
  miss=[(u,k) for u in ["en","de","it","pt"] for k in K if not json.load(open(os.path.join(D,"..","tr",u+".json"),encoding="utf-8")).get(k)]
  ck("libellés traduits (en, de, it, pt)",not miss,miss)
  ck("aucune erreur JavaScript",not pe,pe[:3])
  b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
