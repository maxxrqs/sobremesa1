# Lot C1 (phase 2) : adaptativité A2/B1 mesurée sur des apprenants simulés qui suivent le vrai parcours.
# Chaque réponse passe par fin() (comme un utilisateur), avec le hasard (Math.random) et l'horloge (Date.now) contrôlés :
# deux exécutions donnent les mêmes résultats. Profils : erreurs fréquentes (30 % des notions presque toujours ratées),
# maîtrise rapide (97 % de réussite), résultats mixtes (réussite propre à chaque notion, de 35 à 95 %).
# Un exercice plus exigeant que le palier de la notion est un peu plus souvent raté (× 0,85 par cran).
# Profil arrivé par le parcours : grammaire et expressions des niveaux précédents déjà rencontrées.
# 5 langues × A2 et B1. Contrôles : les erreurs reviennent vite et plus que les réussites ; consolidation réservée aux
# notions réellement ratées ; révisions qui montent d'un cran après une réussite ; aucune question répétée à l'excès dans
# une étape ; notions maîtrisées peu reposées ; aucun mot au-dessus du niveau ; délais de révision croissants.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/c1_adaptatif.py http://127.0.0.1:8772/ [page]   (graines : C1SEEDS=4321,1111,2222 par défaut)
import sys,json
from collections import Counter
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
STEPS=16
import os
# 12/12 : chaque parcours (langue × niveau × profil) est simulé avec plusieurs graines et les journaux sont regroupés avant les
# contrôles par parcours (mêmes seuils qu'avant). Avec une seule graine (16 étapes, ~160 questions), un parcours isolé franchissait
# parfois un seuil par simple hasard : 937aab2 et 0f09b93 échouaient chacun 1 à 2 contrôles différents selon la graine (voir rapport
# personnalisation-12-12). C1SEEDS="4321" rejoue l'ancienne mesure à une graine.
SEEDS=[int(x) for x in os.environ.get("C1SEEDS",os.environ.get("C1SEED","4321,1111,2222")).split(",")]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
H=r"""
window.SEED_=s=>{let a=s>>>0;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
window.OFF_=0;if(!window._dn){window._dn=Date.now;Date.now=()=>window._dn()+window.OFF_}
window.HSH_=k=>{let h=2166136261;for(const c of String(k)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return (h>>>0)/4294967296};
window.CLR_=(lang,lvl)=>{OFF_=0;S.lang=lang;S.lvl=lvl;S.sr={};S.sc={};S.mi={};S.cns={};S.pth={};S.pthAll=0;S.ds={};S.sk={};S.md={};S.rq={};S.fl={};S.fm={};S.pa={};S.ad=null;
  try{MKDC.clear()}catch(e){};PLC=null;build();XDIRTY=1;xens();ADP.now=()=>Date.now();
  /* apprenant arrivé par le parcours : grammaire et expressions des niveaux précédents déjà rencontrées, acquises il y a 30 jours, pas encore échues */
  const t=dayN();EQ.filter(x=>x.l<lvl).forEach(x=>S.sr['q:'+x.k]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30});XP.filter(x=>x.l<lvl).forEach(x=>S.sr['e:'+x.e]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30})};
window.SIMP_=(lang,lvl,prof,steps,seed)=>{
  SEED_(seed);CLR_(lang,lvl);
  const log=[],cnt={},sl=[],offers=[],errs=[];let day=0;
  const pOK=q=>{const k=q.key;if(prof==="rapide")return .97;if(prof==="frequentes"){if(!k)return .75;return HSH_(k)<.3?(cnt[k]>=4?.6:.15):.9}
    if(!k)return .7;return .35+.6*HSH_(k)};
  for(let s=0;s<steps;s++){
    if(s>0&&s%2===0){OFF_+=864e5;day++}
    const it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null));if(!it)break;
    const st=pathPlan().map[it.id];if(st.sit){S.pth[pthK(it.id)]=10;continue}
    DISC=null;R={mode:"x"};pstart(it.id);if(DISC)discGo();
    /* consolidation proposée : l'apprenant suit la recommandation */
    if(document.querySelector('.cns')){const ld=adLoad();offers.push([it.id,ld.frag,ld.fl.filter(c=>!((S.sr[c.key]||{}).k)).length]);consStart(it.id)}
    let g=0;
    while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q,k=q.key||null;let p0=null,due=null;
      try{if(k){const e=mkGet(k);p0=e?e.p:null;due=!(S.sr||{})[k]||S.sr[k].d<=dayN()}}catch(e){}
      const dif=Math.max(0,(MKA[q.ty]||2)-Math.max(p0||0,1)),v=Math.random()<pOK(q)*Math.pow(.85,dif)?1:0;if(k)cnt[k]=(cnt[k]||0)+1;
      log.push({s,d:day,ty:q.ty,k,rv:!!q.rvw,p0,due,v,a:MKA[q.ty]||2,wl:q.w?(+q.w[2]||1):null,c:!!R.cons});
      try{R.done=false;fin(v===1,q.sol||"",k)}catch(e){errs.push(String(e).slice(0,120))}
      R.n++;try{next()}catch(e){errs.push('next '+String(e).slice(0,120));break}}
    sl.push([it.id,R.ok,R.pid||null])}
  const iv={};for(const k in S.sr){const e=S.sr[k];if(e.s!=null&&e.d>e.s)(iv[e.b]=iv[e.b]||[]).push(e.d-e.s)}
  return {log,sl,offers,errs:errs.slice(0,5),st:mkStats(),iv}};
0;
"""
def ana(r,lvl):
    L=r["log"];o={}
    def reap(cond):
        a=b=0
        for i,x in enumerate(L):
            if not x["k"] or not cond(x):continue
            a+=1
            if any(L[j]["k"]==x["k"] for j in range(i+1,min(len(L),i+31))):b+=1
        return (b/a if a else None,a)
    o["err"]=reap(lambda x:x["v"]==0);o["ok"]=reap(lambda x:x["v"]==1)
    rv=[x for x in L if x["rv"] and x["k"] and x["p0"] is not None]
    o["rv"]=len(rv);o["monte"]=sum(1 for x in rv if x["a"]>x["p0"])
    per=Counter((x["s"],x["k"]) for x in L if x["k"] and not x["c"] and (x["k"].startswith("q:") or x["k"].startswith("e:")))
    o["rep"]=max(per.values()) if per else 0
    o["maitr"]=sum(1 for x in L if x["k"] and x["p0"] is not None and x["p0"]>=4 and not x["due"])
    o["q"]=len(L);o["haut"]=sum(1 for x in L if x["wl"] and x["wl"]>lvl)
    o["valid"]=sum(1 for x in r["sl"] if x[2] and x[1]>=7);o["nst"]=sum(1 for x in r["sl"] if x[2]);o["off"]=len(r["offers"]);o["off_err"]=sum(1 for x in r["offers"] if x[2]==0)
    return o
def pool(P):
    """regroupe les mesures de plusieurs graines d'un même parcours (sommes des comptes ; proportions recalculées sur l'ensemble)"""
    if len(P)==1:return P[0]
    o={}
    for k in ("err","ok"):
        a=sum(x[k][1] for x in P);b=sum((x[k][0] or 0)*x[k][1] for x in P);o[k]=(b/a if a else None,a)
    for k in ("rv","monte","maitr","q","haut","valid","nst","off","off_err"):o[k]=sum(x[k] for x in P)
    # répétition = maximum par étape (statistique de queue) : regrouper 3 graines en prenant le maximum rendrait le contrôle plus sévère
    # qu'avant (3 tirages) ; on garde l'exigence d'une graine en prenant la médiane des maxima (seuil 4 inchangé)
    rp=sorted(x["rep"] for x in P);o["rep"]=rp[len(rp)//2];o["rep_all"]=rp;o["errs"]=[e for x in P for e in x["errs"]][:5]
    iv={}
    for x in P:
        for bx,v in x["iv"].items():iv.setdefault(bx,[]).extend(v)
    o["iv"]=iv;return o
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page()
    perr=[];pg.on("pageerror",lambda e:perr.append(str(e)))
    pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
    pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{}}catch(e){}}")
    pg.evaluate(H)
    ev=lambda js,*a:pg.evaluate(js,*a)
    # ---------- règles unitaires ----------
    r=ev("""()=>{CLR_('es',2);const ws=ALL.filter(w=>(w[2]||1)===2).slice(0,12).map(w=>w[0]),t=dayN();
      ws.slice(0,6).forEach(k=>S.sr[k]={b:1,d:t+1,p:1,m:1,c:[1,0,0,0],n:1,k:0,s:t});          /* nouvelles, jamais ratées */
      ws.slice(6,9).forEach(k=>S.sr[k]={b:1,d:t+1,p:1,m:1,c:[1,0,0,0],n:3,k:1,s:t});          /* ratées puis reconnues */
      ws.slice(9,12).forEach(k=>S.sr[k]={b:0,d:t,p:3,m:.9,c:[1,1,2,0],n:5,k:1,s:t});         /* palier 3, dernière réponse ratée */
      const ld=adLoad(),f=new Set(ld.fl.map(c=>c.key));return {frag:ld.frag,nouv:ws.slice(0,6).filter(k=>f.has(k)).length,rat:ws.slice(6).filter(k=>f.has(k)).length}}""")
    ck("fragilité : une notion nouvelle jamais ratée n'est pas fragile ; ratée et restée au palier 1, ou dernière réponse ratée, oui",r["nouv"]==0 and r["rat"]==6 and r["frag"]==6,r)
    r=ev("""()=>{const out={};for(const l of ['es','ca','va','gl','eu'])for(const L of [2,3]){CLR_(l,L);
        const st=Object.values(pathPlan().map).find(s=>s.t==='Exceptions'&&s.qs&&s.qs.size===1)||Object.values(pathPlan().map).find(s=>s.t==='Exceptions'&&s.qs&&s.qs.size===2);if(!st)continue;
        R={mode:'lesson',t:st.t,n:0,ok:0,xp:0,pid:st.id,qs:st.qs,kn:st.kn,pt:st.pt};const p=excPool(),own=p.filter(x=>st.qs.has(x.k)).length;
        const k=[...st.qs][0],e=EQ.find(x=>x.k===k);S.sr['q:'+k]={b:0,d:dayN(),p:1,m:1,c:[1,0,0,0],n:2,k:1,s:dayN()};
        const rvk=new Set();for(let i=0;i<8;i++){let q=null;try{q=mkRvQ({key:'q:'+k,t:'q',x:e},[])}catch(x){}if(q)rvk.add(q.key)}
        out[l+L]={n:st.qs.size,pool:p.length,own,rv:[...rvk].length===1&&rvk.has('q:'+k)}}return out}""")
    ck("étape de grammaire à 1–2 points : réserve complétée à 3 par des acquis, points de l'étape gardés ; la révision ciblée d'un point ne pose que lui",
       r and all(v["pool"]==3 and v["own"]==v["n"] and v["rv"] for v in r.values()),r)
    # ---------- apprenants simulés ----------
    A={}
    for l in ["es","ca","va","gl","eu"]:
        for L in [2,3]:
            for pr in ["frequentes","rapide","mixte"]:
                parts=[]
                for sd in SEEDS:
                    x=ev("([l,v,p,n,s])=>SIMP_(l,v,p,n,s)",[l,L,pr,STEPS,sd]);a=ana(x,L);a["errs"]=x["errs"];a["iv"]=x["iv"];parts.append(a)
                A[(l,L,pr)]=a=pool(parts)
                print(f"   {l} {'A2' if L==2 else 'B1'} {pr:10s} q={a['q']} erreurs revues={a['err'][0]:.2f} ({a['err'][1]}) réussites revues={a['ok'][0]:.2f} révisions={a['rv']} dont montée={a['monte']} consolidations={a['off']} rép.max={a['rep']} maîtrisées reposées={a['maitr']} étapes validées={a['valid']}/{a['nst']}",flush=True)
    ok=lambda f:all(f(k,v) for k,v in A.items())
    ck(f"aucune erreur JavaScript pendant les 30 parcours simulés (5 langues × A2/B1 × 3 profils, {len(SEEDS)} graine(s) chacun)",not perr and ok(lambda k,v:not v["errs"]),[perr[:2],{k:v["errs"] for k,v in A.items() if v["errs"]}])
    E=[v for k,v in A.items() if k[2]!="rapide"];er=sum(v["err"][0]*v["err"][1] for v in E)/sum(v["err"][1] for v in E)
    ck(f"les erreurs influencent la suite : {er:.0%} des notions ratées reviennent dans les 30 questions suivantes (≥ 85 %, ≥ 75 % dans chaque parcours), toujours plus souvent que les notions réussies (profils erreurs fréquentes et mixte)",
       er>=.85 and all(v["err"][0]>=.75 and v["err"][0]>v["ok"][0] for v in E),{k:(round(v["err"][0],2),round(v["ok"][0],2)) for k,v in A.items() if k[2]!="rapide" and (v["err"][0]<.75 or v["err"][0]<=v["ok"][0])})
    ck("consolidation réservée aux notions ratées : à chaque proposition, toutes les notions comptées comme fragiles ont été ratées",
       ok(lambda k,v:v["off_err"]==v["off"]),{k:(v["off"],v["off_err"]) for k,v in A.items()})
    tot=lambda pr,f:sum(f(v) for k,v in A.items() if k[2]==pr)
    ck("plus de consolidations pour les profils qui se trompent que pour celui qui réussit",tot("frequentes",lambda v:v["off"])+tot("mixte",lambda v:v["off"])>tot("rapide",lambda v:v["off"]),
       {pr:tot(pr,lambda v:v["off"]) for pr in ["frequentes","mixte","rapide"]})
    mt=tot("rapide",lambda v:v["monte"])/max(1,tot("rapide",lambda v:v["rv"]))
    ck(f"révisions progressives : après des réussites, l'exercice de révision vise le palier suivant ({mt:.0%} des révisions du profil maîtrise rapide au-dessus du palier, ≥ 25 %)",mt>=.25,{k:(v["monte"],v["rv"]) for k,v in A.items() if k[2]=="rapide"})
    ck("pas de répétition excessive : un point de grammaire ou une expression au plus 4 fois dans une étape",ok(lambda k,v:v["rep"]<=4),{k:v["rep"] for k,v in A.items()})
    mq=sum(v["maitr"] for v in A.values())/sum(v["q"] for v in A.values())
    ck(f"notions maîtrisées (palier ≥ 4) non échues peu reposées : {mq:.1%} des questions (≤ 2 %, ≤ 5 % dans chaque parcours)",mq<=.02 and ok(lambda k,v:v["maitr"]<=.05*v["q"]),{k:v["maitr"] for k,v in A.items() if v["maitr"]>.05*v["q"]})
    ck("cohérence avec le niveau : aucun mot au-dessus du niveau étudié",ok(lambda k,v:v["haut"]==0),{k:v["haut"] for k,v in A.items() if v["haut"]})
    def croiss(v):
        m=[sum(v["iv"][b])/len(v["iv"][b]) for b in ["1","2","3"] if b in v["iv"] and v["iv"][b]]
        return all(m[i]<m[i+1] for i in range(len(m)-1))
    ck("espacement : délai moyen de révision croissant avec la boîte (1 → 2 → 3)",ok(lambda k,v:croiss(v)),{k:{b:round(sum(x)/len(x),1) for b,x in v["iv"].items()} for k,v in list(A.items())[:4]})
    vr=tot("rapide",lambda v:v["valid"])/max(1,tot("rapide",lambda v:v["nst"]))
    ck(f"seuil de 7/10 : le profil maîtrise rapide valide {vr:.0%} des étapes tentées (≥ 85 %)",vr>=.85,{k:(v["valid"],v["nst"]) for k,v in A.items() if k[2]=="rapide"})
    V={pr:(tot(pr,lambda v:v["valid"]),tot(pr,lambda v:v["nst"])) for pr in ["frequentes","rapide","mixte"]}
    print("   étapes du parcours validées (validées/tentées) :",V)
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
