# Lot C3 (phase 2) : structure des parcours, 5 langues × A1–C1.
# 1. Temps nouveaux : chaque étape « Conjugaison : <temps> » d'un niveau présente un temps qui n'a été ni introduit à un niveau
#    précédent ni acquis d'emblée en A1 (avant : le C1 basque réintroduisait ses 8 temps, déjà enseignés de l'A1 au B2).
# 2. Questions de grammaire : une clé de carnet par question (avant : « Quelle phrase est correcte ? » désignait 3 questions
#    différentes en castillan, A1, A2 et B1 ; idem en catalan et en basque) ; une étape ne puise que dans ses propres questions,
#    les explications restent rattachées.
# 3. Structure : toute étape (hors situations, évaluation, mélange) a des exercices ; 4 compétences présentes dans chaque niveau.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/c3_parcours.py http://127.0.0.1:8772/ [page]
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
LANGS=["es","ca","va","gl","eu"]
J=r"""(l)=>{S.lang=l;const out={tn:{},redo:[],empty:[],skills:{},dupk:[],stepmix:[],qr:0,qrN:0};S.sr={};S.sc={};S.ds={};S.pth={};S.rat={};
  const seen=new Set((TLAD[l]||[])[0]||[]);
  for(let L=1;L<=5;L++){S.lvl=L;PLC=null;build();XDIRTY=1;xens();MKDC.clear();const pl=pathPlan();
    const tn=pl.flat.filter(x=>x.tn).map(x=>x.tn[0]);out.tn[L]=tn;tn.forEach(k=>{if(seen.has(k))out.redo.push(L+":"+k)});tn.forEach(k=>seen.add(k));
    const sk=new Set();pl.flat.forEach(st=>{if(!st.sit&&!st.test&&st.id!=="BM"&&!(st.pt&&st.pt.length))out.empty.push(L+":"+st.id);(st.pt||[]).forEach(t=>sk.add(TYK[t]))});
    out.skills[L]=["co","ce","ee","eo"].filter(k=>sk.has(k));
    if(L===5){const m={};EQ.forEach(x=>{m[x.k]=(m[x.k]||0)+1});out.dupk=Object.keys(m).filter(k=>m[k]>1);
      EQ.forEach(x=>{out.qrN++;const h=qrMap(l).get(xpH((x.k0||x.k)+"|"+x.as));if(h!=null)out.qr++})}
    /* étapes de grammaire : excPool ne renvoie que des questions de l'étape (ou de sa catégorie, en complément) */
    pl.flat.filter(st=>st.qs&&st.qs.size&&st.t==="Exceptions").forEach(st=>{R={mode:"lesson",t:st.t,n:0,ok:0,pid:st.id,qs:st.qs,kn:st.kn,pt:st.pt};
      const p=excPool(),c=new Set(p.filter(x=>st.qs.has(x.k)).map(x=>x.c));if(c.size>1)out.stepmix.push(L+":"+st.id)})}
  return out}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_context(service_workers="block",locale="fr-FR").new_page()
    perr=[];pg.on("pageerror",lambda e:perr.append(str(e)))
    pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
    res={l:pg.evaluate(J,l) for l in LANGS}
    for l in LANGS:print("   ",l,"temps introduits par niveau :",res[l]["tn"])
    ck("aucun temps présenté comme nouveau alors qu'il a déjà été introduit (5 langues × A2–C1)",all(not r["redo"] for r in res.values()),{l:r["redo"] for l,r in res.items() if r["redo"]})
    ck("C1 basque : aucun temps réintroduit (avant : 8)",res["eu"]["tn"]["5"]==[],res["eu"]["tn"])
    ck("tous les temps de l'échelle d'une langue restent introduits une fois",all(len(sum(r["tn"].values(),[]))==len(set(sum(r["tn"].values(),[]))) and len(sum(r["tn"].values(),[]))>=4 for r in res.values()),{l:r["tn"] for l,r in res.items()})
    ck("questions de grammaire : une clé de carnet par question dans chaque langue",all(not r["dupk"] for r in res.values()),{l:r["dupk"] for l,r in res.items()})
    ck("explications : chaque question garde son rattachement (y compris les énoncés identiques)",all(r["qr"]==r["qrN"] for r in res.values()),{l:(r["qr"],r["qrN"]) for l,r in res.items()})
    ck("étapes de grammaire : les questions de l'étape sont toutes de sa catégorie (aucune autre tirée par un énoncé identique)",all(not r["stepmix"] for r in res.values()),{l:r["stepmix"][:5] for l,r in res.items()})
    ck("toute étape a des exercices (5 langues × A1–C1)",all(not r["empty"] for r in res.values()),{l:r["empty"][:5] for l,r in res.items()})
    ck("compréhension orale et écrite, expression écrite et orale présentes dans chaque niveau",all(len(v)==4 for r in res.values() for v in r["skills"].values()),{l:r["skills"] for l,r in res.items()})
    # carnet : deux questions de même énoncé ne partagent plus leur entrée
    r=pg.evaluate("""()=>{S.lang='es';S.lvl=3;PLC=null;build();XDIRTY=1;xens();const q=EQ.filter(x=>x.q===G('Quelle phrase est correcte ?'));
      S.sr={};S.sr['q:'+q[0].k]={b:3,d:dayN()+5,p:3,m:1,c:[1,1,1,0],n:3,k:0,s:dayN()-1};return {n:q.length,lv:q.map(x=>x.l),keys:q.map(x=>x.k),in:q.map(x=>adIn('q:'+x.k)),txt:q.map(x=>x.q)}}""")
    ck(f"castillan : les {r['n']} questions « Quelle phrase est correcte ? » (niveaux {r['lv']}) gardent le même énoncé mais un suivi distinct (maîtriser l'A1 ne marque pas la B1 comme acquise)",
       r["n"]==3 and len(set(r["keys"]))==3 and r["in"]==[True,False,False] and len(set(r["txt"]))==1,r)
    ck("aucune erreur JavaScript",not perr,perr[:3])
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
