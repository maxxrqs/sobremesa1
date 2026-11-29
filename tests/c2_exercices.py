# Lot C2 (phase 2) : qualité pédagogique des exercices.
# 1. Audit des questions réellement générées dans chaque étape du parcours (5 langues × A1–C1, profil où tout le niveau est
#    introduit) : bonne réponse présente une seule fois, aucune option en double, aucun intrus synonyme ou autre sens du mot,
#    vrai/faux cohérent avec le sens affiché, réponse écrite attendue acceptée, correction non vide, aucune question nulle.
# 2. Interfaces anglais, allemand, italien, portugais : une question de grammaire dont les options sont en français a ses
#    options traduites (avant : consigne traduite, quatre options restées en français, 34 questions).
# 3. Première étape de grammaire du B1 espagnol (hiatus) : 3 points au lieu d'un seul, plus de question posée 10 fois sur 10
#    à l'apprenant qui n'a encore rien rencontré ; les deux nouvelles questions viennent des exemples de la règle.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/c2_exercices.py http://127.0.0.1:8772/ [page]
import sys,collections
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
H=r"""
window.SEED_=s=>{let a=s>>>0;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
window.NZ_=x=>String(x==null?"":x).normalize("NFC").replace(/[’']/g,"'").replace(/\s+/g," ").trim();
window.LV_=(l,L)=>{S.lang=l;S.lvl=L;S.ob=0;PLC=null;build();XDIRTY=1;xens();MKDC.clear()};
window.AUD_=(l,L,nq,seed)=>{SEED_(seed);LV_(l,L);S.sr={};S.sc={};S.mi={};S.ds={};S.pth={};S.cns={};const t=dayN(),E0={b:1,d:t+3,p:2,m:1,c:[1,1,0,0],n:3,k:0,s:t-2};
  ALL.concat(LP).filter(w=>(w[2]||1)<=L).forEach(w=>{S.sc[w[0]]=1;S.sr[w[0]]={...E0}});XP.filter(x=>x.l<=L).forEach(x=>S.sr['e:'+x.e]={...E0});
  EQ.filter(x=>x.l<L).forEach(x=>S.sr['q:'+x.k]={...E0});Object.keys(VD[l]||{}).filter(v=>vLvl(l,v)<=L).forEach(v=>{S.sc[v]=1;S.sr['v:'+v]={...E0}});
  PLC=null;const pl=pathPlan(),W=new Map();ALL.concat(LP).forEach(w=>{if(w&&w[0]){const a=W.get(w[0])||[];a.push(w);W.set(w[0],a)}});
  const bad=[];let n=0;
  for(const st of Object.values(pl.map)){if(st.sit||st.test)continue;
    R={mode:"lesson",t:st.t||"Chunk",n:0,ok:0,xp:0,cat:null,pid:st.id,pt:st.pt||null,ws:st.ws||null,dp:st.dp||null,gp:st.gp||null,go:st.go||null,xs:st.xs||null,qs:st.qs||null,vs:st.vs||null,pp:st.pp||null,kn:st.kn||null,tn:st.tn||null};
    for(let i=0;i<nq;i++){R.n=i;let q=null,ty=null;try{ty=pickType();ADP.cur=adpSk(ty);q=mkQ(ty,0)}catch(e){bad.push([st.id,ty,'exception',String(e).slice(0,90)]);continue}finally{ADP.cur=null}
      if(!q){bad.push([st.id,ty,'question nulle']);continue}n++;const E=(c,m)=>bad.push([st.id,q.ty,c,m]);
      if(Array.isArray(q.o)&&q.o.length){const o=q.o.map(NZ_),g=NZ_(q.g);
        if(q.g!=null&&!o.includes(g))E('bonne réponse absente des options',[q.g,q.o]);
        if(new Set(o).size!==o.length)E('options en double',q.o);
        if(q.w&&["es2fr","listen","fr2es","pic"].includes(q.ty)){const w=q.w;
          for(const op of q.o){if(NZ_(op)===g)continue;
            if(q.ty==="es2fr"){if(gOv(op,w[1]))E('intrus = sens de la bonne réponse',[w[0],w[1],op]);if((W.get(w[0])||[]).some(x=>gOv(x[1],op)))E('intrus = autre sens du même mot',[w[0],op])}
            else{if((W.get(op)||[]).some(x=>gOv(x[1],w[1])))E('intrus synonyme de la bonne réponse',[w[0],w[1],op]);if(tC(op)===tC(w[0]))E('intrus = même mot',[w[0],op])}}}}
      if(q.ty==="tf"&&q.w&&q.g===tr("Faux")&&(gOv(q.m,q.w[1])||(W.get(q.w[0])||[]).some(x=>gOv(x[1],q.m))))E('vrai/faux : « Faux » alors que le sens affiché est juste',[q.w[0],q.w[1],q.m]);
      if(!q.sol&&q.ty!=="pair")E('correction vide','');
      if(Array.isArray(q.acc)&&q.g!=null&&!q.acc.map(z=>NZ_(z).toLowerCase()).includes(NZ_(String(q.g).split("|")[0]).toLowerCase()))E('réponse attendue non acceptée',[q.g,q.acc]);
    }}
  return {n,bad}};0;
"""
FRQ=["Que signifie « un viejo amigo » ?","Que désigne « la sección de sucesos » dans un journal ?","Que signifie « peu » en catalan ?","Que signifie « avió » ?","Que signifie « gerra » ?",
     "Que signifie « moix » aux Baléares ?","Comment se prononce la fin de « passeig » ?","Que signifie « enguany » ?","Quel est le registre de « tanmateix » ?","Que signifie « pis » à València ?",
     "Que signifie apelido ?","Que signifie « Acordei ás sete » ?","Que signifie « pois » dans « Non saio hoxe, pois teño moito traballo » ?","Comment se prononce gizon (homme) ?","Hegoalde désigne :","Que signifie nortasuna ?"]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_context(service_workers="block",locale="fr-FR").new_page()
    perr=[];pg.on("pageerror",lambda e:perr.append(str(e)))
    pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
    pg.evaluate("()=>{try{FX.play=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{}}catch(e){}}");pg.evaluate(H)
    # ---------- 1. questions générées ----------
    tot=0;bad=[]
    for l in ["es","ca","va","gl","eu"]:
        for L in [1,2,3,4,5]:
            r=pg.evaluate("([l,L])=>AUD_(l,L,10,7)",[l,L]);tot+=r["n"];bad+=[[l,L]+x for x in r["bad"]]
            print(f"   {l} {['A1','A2','B1','B2','C1'][L-1]} : {r['n']} questions, {len(r['bad'])} écart(s)",flush=True)
    C=collections.Counter(x[4] for x in bad)
    ck(f"{tot} questions générées dans toutes les étapes (5 langues × A1–C1) : aucune nulle ni exception",not any(x[4] in ("exception","question nulle") for x in bad),[x for x in bad if x[4] in ("exception","question nulle")][:6])
    for c in ["bonne réponse absente des options","options en double","intrus = sens de la bonne réponse","intrus = autre sens du même mot","intrus synonyme de la bonne réponse","intrus = même mot","vrai/faux : « Faux » alors que le sens affiché est juste","correction vide","réponse attendue non acceptée"]:
        ck(f"aucune question avec : {c}",C[c]==0,[x for x in bad if x[4]==c][:6])
    # ---------- 2. options traduites dans les autres langues d'interface ----------
    r=pg.evaluate("""async(F)=>{const out={};for(const ui of ["en","de","it","pt"]){await trLoad(ui);setUI2(ui);const D=TR[ui];const bad=[],seen=new Set();
        for(const l of ["es","ca","va","gl","eu"]){LV_(l,5);EQ.forEach(x=>{if(F.includes(x.k)){seen.add(x.k);if(x.a===x.as||x.q===x.k)bad.push([l,x.k,x.a])}
          /* garde-fou général : jamais de mélange (une partie des options traduite, l'autre non) */
          const o=[x.as].concat((XC[l].split("\\n").find(L=>L.split("|")[2]===x.k)||"").split("|").slice(4,7));const tr2=[x.a].concat(x.w);if(tr2.some((v,i)=>v!==o[i])&&tr2.some((v,i)=>v===o[i]&&D[o[i]]!=null&&D[o[i]]!==o[i]))bad.push([l,x.k,'mélange'])})}
        out[ui]={bad,seen:seen.size}}await trLoad('fr');setUI2('fr');return out}""",FRQ)
    ck("anglais, allemand, italien, portugais : les options en français des questions de sens et de prononciation sont traduites (consigne et options dans la même langue)",
       all(not v["bad"] and v["seen"]==len(FRQ) for v in r.values()),r)
    ex=pg.evaluate("""async()=>{await trLoad('en');setUI2('en');LV_('eu',1);const x=EQ.find(x=>x.k==='Comment se prononce gizon (homme) ?');const o=[x.a,...x.w];LV_('gl',2);const y=EQ.find(x=>x.k==='Que signifie « Acordei ás sete » ?');const r={q:x.q,o,q2:y.q,o2:[y.a,...y.w]};setUI2('fr');return r}""")
    print("    exemple (interface anglaise) :",ex)
    # ---------- 3. première étape de grammaire B1 espagnol ----------
    r=pg.evaluate("""()=>{const res={};LV_('es',3);S.sr={};S.sc={};S.ds={};S.pth={};PLC=null;const it=pathItems(),m=pathPlan().map;const st=it.map(x=>m[x.id]).find(s=>s&&s.qs&&s.t==='Exceptions');
        res.id=st.id;res.n=st.qs.size;res.pts=[...st.qs];const cnt={};SEED_(3);
        for(let s=0;s<20;s++){R={mode:"lesson",t:st.t,n:0,ok:0,xp:0,pid:st.id,pt:st.pt,qs:st.qs,kn:st.kn,ru:st.ru};const c={};
          for(let i=0;i<10;i++){R.n=i;const ty=pickType();const q=mkQ(ty,0);c[q.key]=(c[q.key]||0)+1}res.max=Math.max(res.max||0,...Object.values(c))}
        const z=EQ.filter(x=>/syllabes a le mot/.test(x.k)).map(x=>[x.k,x.a,x.w,x.x]);res.syl=z;
        res.rule=EX.some(r=>r.ts==="deux voyelles fortes forment un hiatus"&&/teatro/.test(r.e.map(e=>e[0]).join(" "))&&/poeta/.test(r.e.map(e=>e[0]).join(" ")));return res}""")
    ck(f"B1 espagnol, 1re étape de grammaire ({r['id']}) : {r['n']} points ; apprenant sans acquis : une même question au plus {r['max']} fois sur 10 (≤ 5)",r["n"]>=3 and r["max"]<=5,r)
    ok=all(x[1]=="3" and x[2]==["2","4","1"] and x[3].split(" :")[0].count("-")==2 for x in r["syl"]) and len(r["syl"])==3 and r["rule"]
    ck("questions de syllabes : réponse 3, découpage en 3 syllabes dans l'explication, mots tirés des exemples de la règle (teatro, poeta)",ok,r["syl"])
    ck("aucune erreur JavaScript",not perr,perr[:3])
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
