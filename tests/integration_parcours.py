# Intégration de la pédagogie au parcours principal (12/12) : apprenants simulés qui suivent SEULEMENT le chemin de l'accueil.
# Mesure, sur le vrai parcours (pstart, fin, imEnd réels ; hasard et horloge contrôlés), la fréquence et la place des activités
# ouvertes (tâche finale des bilans d'unité, épisodes d'histoire avec rappel), du rappel actif et des révisions ; vérifie la
# cohérence avec le niveau et l'unité, l'absence d'allongement (mêmes étapes, 10 questions par étape), la préservation des
# acquis d'un ancien carnet, l'indépendance vis-à-vis de l'IA et la compatibilité 5 langues × A1–C1 × 4 compétences.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/integration_parcours.py http://127.0.0.1:8772/ [page] [ancienne_page]
# (ancienne page facultative, ex. git show 937aab2:index.html > _old.html : comparaison avant/après du parcours)
import sys,json,statistics as stt
from collections import Counter
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
OLD=sys.argv[3] if len(sys.argv)>3 else None
import os,random
# 12/12 (personnalisation) : l'écart entre activités ouvertes est mesuré sur plusieurs graines par parcours (INTSEEDS) ; seuil inchangé (15),
# appliqué à la médiane des graines pour les parcours qui valident au moins la moitié de leurs étapes (toutes graines regroupées) ;
# avec l'ancienne page, test de permutation unilatéral sur les écarts : une hausse significative (p < 0,05) est une régression.
SEEDS=[int(x) for x in os.environ.get("INTSEEDS","1234,2001,3003").split(",")]
LANGS=["es","ca","va","gl","eu"]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
TXT={"es":"Todos los días trabajo en la oficina y como en casa con mi familia. ¿Y tú?","va":"Tots els dies treballe a l'oficina i dine a casa amb la meua família. I tu?",
 "ca":"Cada dia treballo a l'oficina i dino a casa amb la meva família. I tu?","gl":"Todos os días traballo na oficina e como na casa coa miña familia. E ti?",
 "eu":"Egunero bulegoan lan egiten dut eta etxean bazkaltzen dut nire familiarekin. Eta zu?"}
H=r"""
window.SEED_=s=>{let a=s>>>0;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
window.OFF_=0;if(!window._dn){window._dn=Date.now;Date.now=()=>window._dn()+window.OFF_}
/* parcours guidé (13/12) : les apprenants simulés touchent aussitôt « C'est parti » / « On révise » des cartes de guidage (sauf GDMAN_ : test des cartes elles-mêmes) */
if(typeof gdCard==='function'&&!window._gdc){window._gdc=gdCard;gdCard=function(){window._gdc.apply(this,arguments);if(!window.GDMAN_)gdGo()}}
/* découverte des nouveautés affichée en cours d'étape (après les questions de rappel) : touchée aussitôt elle aussi */
if(typeof gdCard==='function'&&!window._dsc){window._dsc=discShow;discShow=function(){window._dsc.apply(this,arguments);if(!window.GDMAN_&&R&&R.mode==='lesson'&&R.n>0)discGo()}}
window.HSH_=k=>{let h=2166136261;for(const c of String(k)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return (h>>>0)/4294967296};
window.CLR_=(lang,lvl)=>{OFF_=0;S.lang=lang;S.lvl=lvl;S.sr={};S.sc={};S.mi={};S.cns={};S.pth={};S.pthAll=0;S.ds={};S.sk={};S.md={};S.rq={};S.fl={};S.fm={};S.pa={};S.ad=null;S.p2={};S.imm={};S.rat={};
  try{MKDC.clear()}catch(e){};PLC=null;build();XDIRTY=1;xens();ADP.now=()=>Date.now();
  const t=dayN();EQ.filter(x=>x.l<lvl).forEach(x=>S.sr['q:'+x.k]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30});XP.filter(x=>x.l<lvl).forEach(x=>S.sr['e:'+x.e]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30})};
/* apprenant qui suit uniquement le chemin : « C'est parti ! » sur l'étape en cours, 3 étapes par jour */
window.SIMI_=(lang,lvl,prof,steps,seed,txt,perDay)=>{
  SEED_(seed);CLR_(lang,lvl);const ev=[],errs=[];let day=0;
  const pOK=q=>{const k=q.key;if(prof==="rapide")return .97;if(prof==="frequentes"){if(!k)return .75;return HSH_(k)<.3?.2:.88}if(!k)return .7;return .35+.6*HSH_(k)};
  const pTask=()=>{const r=Math.random();return prof==="rapide"?(r<.9?1:.5):prof==="frequentes"?(r<.15?"skip":r<.45?0:r<.75?.5:1):(r<.6?1:r<.85?.5:0)};
  for(let s=0;s<steps;s++){
    if(s>0&&s%perDay===0){OFF_+=864e5;day++}
    let it=null;try{it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null))}catch(e){errs.push('items '+e)}if(!it)break;
    const st=pathPlan().map[it.id];
    if(st.sit){let n=null;try{n=p2EpNext()}catch(e){}const exp=!!(n&&!n.done&&n.sc.id===st.sit),ep=p2EpOf(st.sit),rdy=p2Ready()>=P2CFG.uMin;P2=null;IM=null;let rc=0,rcs=null;
      try{pstart(it.id);
        if(P2&&P2.k==="ep"&&!IM){rc=1;const t=document.getElementById('p2t');if(prof==="frequentes"&&Math.random()<.3){P2.att=1;p2Skip();rcs="skip"}else{t.value=txt;p2Chk();if(!(P2.res&&P2.res.j.s>=1)&&P2.att<2){document.getElementById('p2t').value=txt+' '+txt;p2Chk()}rcs=P2.res.j.s;p2Cont()}}
        if(IM){const p=prof==="rapide"?.95:prof==="frequentes"?.55:.75;IM.n=8;IM.ok=Math.round(8*p);imEnd()}else errs.push('pas de situation '+st.sit)}catch(e){errs.push('sit '+String(e).slice(0,120))}
      ev.push({s,d:day,t:"ep",id:st.sit,u:it.u,exp,rc,rcs,epi:ep?ep.i:null,arc:ep?ep.a.id:null,rdy,prev:!!(n&&n.prev)});continue}
    DISC=null;R={mode:"x"};try{pstart(it.id);if(DISC)discGo();if(document.querySelector('.cns'))consStart(it.id)}catch(e){errs.push('pstart '+String(e).slice(0,120))}
    const x={s,d:day,t:"step",id:it.id,u:it.u,n:0,rv:0,rc:0,task:null,cons:!!(R&&R.cons)};let g=0;
    while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q;x.n++;
      try{if(q.p2){const v=pTask(),U=p2UFld(st);if(v==="skip")p2LSkip();else p2LFin(p2An(txt,{g:q.g,min:q.min}),{s:v,c:[],gm:0});
          x.task={k:q.k,id:q.T.id,g:q.g,min:q.min,v,at:R.n,Lmin:q.T.l[0],Lmax:q.T.l[1],uf:Object.keys(U),fr:Object.keys(p2Fields().fr)}}
        else{if(q.rvw)x.rv++;if(q.rc)x.rc++;const dif=Math.max(0,(MKA[q.ty]||2)-1),v=Math.random()<pOK(q)*Math.pow(.9,dif)?1:0;R.done=false;fin(v===1,q.sol||"",q.key||null)}}catch(e){errs.push('fin '+q.ty+' '+String(e).slice(0,120))}
      R.n++;try{next()}catch(e){errs.push('next '+String(e).slice(0,120));break}}
    x.ok=R&&R.ok;ev.push(x)}
  return {ev,errs:errs.slice(0,5),ready:p2Ready(),cut:mkCUTStats()}};
0;
"""
def ana(r):
    E=r["ev"];o={}
    steps=[e for e in E if e["t"]=="step" and not e["cons"]];o["steps"]=len(E)
    tasks=[e for e in steps if e["task"]];eps=[e for e in E if e["t"]=="ep"]
    o["tasks"]=len(tasks);o["eps"]=len(eps);o["rc_ep"]=sum(e["rc"] for e in eps)
    # 13/12 : l'écart se compte en étapes du parcours ; une séance facultative de consolidation ou de mise en pratique (mots pas encore
    # utilisés dans une phrase), proposée avant une étape de nouveautés, n'est pas une étape du parcours et n'allonge pas l'écart
    EP=[e for e in E if not (e["t"]=="step" and e["cons"])]
    op=[i for i,e in enumerate(EP) if e.get("task") or e["t"]=="ep"]
    o["first"]=op[0] if op else None
    gaps=[b-a for a,b in zip(op,op[1:])];o["gmax"]=max(gaps) if gaps else None;o["gmin"]=min(gaps) if gaps else None
    o["perday"]=max(Counter(e["d"] for e in tasks).values()) if tasks else 0
    o["kinds"]=Counter(e["task"]["k"] for e in tasks)
    ids=[e["task"]["id"] for e in tasks];o["rep8"]=sum(1 for i,t in enumerate(ids) if t in ids[max(0,i-8):i])
    o["qn"]=[e["n"] for e in steps];o["rv"]=sum(e["rv"] for e in steps);o["rc"]=sum(e["rc"] for e in steps);o["q"]=sum(e["n"] for e in steps)
    o["mstep"]=sum(1 for e in steps if e["id"][0]=="m");o["mtask"]=sum(1 for e in tasks if e["id"][0]=="m")
    o["coh"]=sum(1 for e in tasks if not e["task"]["g"] or set(e["task"]["g"])&set(e["task"]["uf"]+e["task"]["fr"]+["past","fut","cond","q","link"]))
    o["lvok"]=all(e["task"]["Lmin"]<=r["lvl"]<=e["task"]["Lmax"] for e in tasks)
    o["at"]=all(e["task"]["at"]==9 for e in tasks);o["inm"]=all(e["id"][0] in "mr" or e["id"] in ("BM","BR1","BR2") for e in tasks);o["inr"]=sum(1 for e in tasks if e["id"][0]=="r" or e["id"] in ("BR1","BR2"))
    o["dist"]=len(set(e["id"] for e in E))
    o["rcmiss"]=sum(1 for e in eps if e["prev"] and e["rdy"] and not e["rc"]);o["epexp"]=sum(1 for e in eps if e["exp"]);o["epord"]=all(a["epi"] is not None and (b["arc"]!=a["arc"] or b["epi"]>a["epi"]) for a,b in zip(eps,eps[1:]))
    o["valid"]=sum(1 for e in steps if e["ok"]>=7);o["nst"]=len(steps)
    o["errs"]=r["errs"]
    return o
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page()
    perr=[];pg.on("pageerror",lambda e:perr.append(str(e)))
    ext=[];pg.on("request",lambda rq:ext.append(rq.url) if not rq.url.startswith(BASE) and not rq.url.startswith("data:") and not rq.url.startswith("blob:") else None)
    pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
    pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}")
    pg.evaluate(H);ev=lambda js,*a:pg.evaluate(js,*a)

    # ---------- A. compatibilité : 5 langues × 5 niveaux ----------
    r=ev("""()=>{const o={};for(const l of LK)for(let L=1;L<=5;L++){CLR_(l,L);const pl=pathPlanMain(),ms=pl.flat.filter(x=>x.id[0]==='m'||x.id==='BM');
        const a=P2E.find(x=>x.L===L),E=p2Eps(a),sit=pl.flat.filter(x=>x.sit).map(x=>x.sit);
        const kinds=new Set(P2T.filter(T=>T.l[0]<=L&&L<=T.l[1]).map(T=>T.k));
        o[l+L]={m:ms.length,eps:E.length,ord:JSON.stringify(E.map(s=>s.id).filter(id=>sit.includes(id)))===JSON.stringify(sit.filter(id=>E.some(s=>s.id===id))),kinds:[...kinds].sort().join(''),
          lab:pathItems().filter(x=>x.id[0]==='s').every(x=>x.ic==='📖'&&/\\d+\\/\\d+/.test(x.sub))}}return o}""")
    ck("5 langues × A1–C1 : chaque niveau a ses bilans d'unité, des consignes « Parle de toi » et des missions, une histoire avec des épisodes",
       all(v["m"]>=10 and v["kinds"]=="mipp" and v["eps"]>=4 for v in r.values()),{k:v for k,v in r.items() if not(v["m"]>=10 and v["kinds"]=="mipp" and v["eps"]>=4)})
    ck("histoires : les épisodes suivent l'ordre du parcours, et chaque situation du parcours s'affiche comme épisode numéroté",
       all(v["ord"] and v["lab"] for v in r.values()),{k:v for k,v in r.items() if not(v["ord"] and v["lab"])})

    # ---------- B. pas d'allongement : mêmes étapes qu'avant ----------
    if OLD:
        pg2=c.new_page();pg2.goto(BASE+OLD);pg2.wait_for_timeout(2500)
        J="""()=>{const o={};for(const l of LK)for(let L=1;L<=5;L++){S.lang=l;S.lvl=L;S.rat={};PLC=null;build();XDIRTY=1;xens();o[l+L]=pathPlanMain().flat.map(x=>x.id).join(',')}return o}"""
        a1=pg2.evaluate(J);a2=ev(J);pg2.close()
        ck("aucune étape ajoutée ni retirée : parcours identique à l'ancienne version (5 langues × 5 niveaux)",a1==a2,[k for k in a1 if a1[k]!=a2.get(k)])

    # ---------- C. acquis d'un ancien carnet préservés ----------
    r=ev("""()=>{CLR_('es',1);const pl=pathPlanMain(),f=pl.flat.filter(x=>!x.test);
        f.slice(0,40).forEach(x=>{if(!x.sit){S.pth[pthK(x.id)]=8;S.pa[pthK(x.id)]=8}});S.pth[pthK('m0')]=9;
        S.p2={es:{h:[{id:'pp_moi',k:'pp',d:dayN()-2,s:1,n:6,need:4}],ep:{h1:{i:2,d:dayN()-1}},ed:dayN()-1}};
        const before=JSON.stringify({pth:S.pth,pa:S.pa}),cur0=pathItems().find(x=>!x.done).id;home();save();
        const after=JSON.stringify({pth:S.pth,pa:S.pa}),cur1=pathItems().find(x=>!x.done).id;p2EpNext();const e=p2St().ep.h1;
        const a=P2E[0];return {same:before===after,cur:cur0===cur1,x:Object.keys(e.x).sort(),i:e.i,dn:p2Eps(a).filter(s=>p2EpDn(a,s.id)).map(s=>s.id).sort(),
          slot:p2Slot('m0',pl.map.m0),h:p2St().h.length}}""")
    ck("ancien carnet : notes du parcours et étape en cours inchangées ; avancée de l'histoire reprise (2 épisodes faits) ; aucune tâche en rejouant un bilan déjà validé",
       r["same"] and r["cur"] and r["x"]==["a1piso","a1presentar"] and r["dn"]==["a1piso","a1presentar"] and r["slot"] is None and r["h"]==1,r)

    # ---------- D. tâche finale : réponse guidée ≠ transfert ; production orale ; sans IA ----------
    r=ev("""(txt)=>{CLR_('es',2);S.pthAll=1;const t=dayN(),ws=ALL.filter(w=>(w[2]||1)<=1).slice(0,40);
        ws.forEach(w=>S.sr[w[0]]={b:3,d:t+5,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-3});S.sr['v:trabajar']={b:3,d:t+5,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-3};
        const pl=pathPlanMain(),m=pl.map.m0;DISC=null;pstart('m0');if(DISC)discGo();while(R.n<9){R.done=false;fin(true,'',null);R.n++;next()}
        const q=R.q,p2=!!q.p2;p2LIdea();const shown=[...q.shown];q.oral=true;
        document.getElementById('p2t').value=txt;p2LChk();if(!R.done)p2LChk();
        const ty=q.ty,sk=JSON.stringify(S.sk),u=q.u||{T:[],tq:[],cr:[]};
        const leak=u.tq.concat(u.T).filter(k=>shown.includes(k));
        return {p2,ty,done:R.done,leak,ok:R.ok,html:document.querySelector('.q').innerText.includes('🏆')}}""",TXT["es"])
    ck("tâche finale : 10e question du bilan, dictée possible (production orale p2O), notée localement ; une notion montrée par « Idées » n'est jamais un transfert",
       r["p2"] and r["ty"]=="p2O" and r["done"] and not r["leak"] and r["html"],r)
    ck("aucune requête vers l'IA ni vers un service externe pendant les tests (progression indépendante de l'IA)",not [u for u in ext if "workers.dev" in u or "googleapis" in u or "gemini" in u],ext[:5])

    # ---------- D2. histoires dans le chemin : épisodes successifs, rappel, étape notée, Discuter cohérent ----------
    r=ev("""(txt)=>{CLR_('es',1);const pl=pathPlanMain(),t=dayN();ALL.filter(w=>(w[2]||1)<=1).slice(0,60).forEach(w=>S.sr[w[0]]={b:3,d:t+9,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-5});
        const out=[];let guard=0;
        for(const x of pl.flat){if(x.test)break;if(!x.sit){S.pth[pthK(x.id)]=8;S.pa[pthK(x.id)]=8;continue}
          if(guard++>=4)break;OFF_+=864e5;const it=pathItems().find(y=>!y.done&&!y.lock&&!(y.opt&&y.last!=null));const lab=it.sub;P2=null;IM=null;pstart(it.id);let rc=!!(P2&&P2.k==='ep'&&!IM),q='';
          if(rc){q=document.querySelector('.q h2').innerText;document.getElementById('p2t').value=txt;p2Chk();if(P2.att<2&&!(P2.res.j.s>=1))p2Chk();p2Cont()}
          const sid=IM&&IM.s.id;IM.n=6;IM.ok=5;imEnd();out.push({id:it.id,sid,lab,rc,q,sc:S.pth[pthK(it.id)]})}
        const n=p2EpNext();S.mode='im';home();const card=document.body.innerText;S.mode='';return {out,next:n&&n.sc.id,card:card.includes(scT(n.sc).t)}}""",TXT["es"])
    o=r["out"];nums=[int(x["lab"].split(" ")[1].split("/")[0]) if x["lab"].split(" ")[0] in ("Episode","Épisode") else None for x in o]
    ck("histoires : 4 situations suivies sur le chemin = épisodes 1, 2, 3, 4 ; rappel libre de l'épisode précédent dès le 2e ; étape du parcours notée ; épisode suivant proposé par le chemin (carte retirée de Discuter le 13/12, commit 4731417)",
       len(o)==4 and nums==[1,2,3,4] and [x["rc"] for x in o]==[False,True,True,True] and all(x["sc"]==8 and x["sid"]==x["id"][1:] for x in o),r)

    # ---------- E. apprenants simulés ----------
    A={}
    for l in LANGS:
        for L in [1,2,3,4,5]:
            for pr in (["mixte"] if L in (1,4,5) else ["frequentes","rapide","mixte"]):
                n=150 if L==1 else 60
                x=ev("([l,v,p,n,t])=>SIMI_(l,v,p,n,1234,t,3)",[l,L,pr,n,TXT[l]]);x["lvl"]=L;a=ana(x);A[(l,L,pr)]=a
                print(f"   {l} {['A1','A2','B1','B2','C1'][L-1]} {pr:10s} étapes={a['steps']:3d} tâches={a['tasks']:2d} {dict(a['kinds'])} épisodes={a['eps']} (rappel {a['rc_ep']}) 1re activité ouverte={a['first']} écart max={a['gmax']} min={a['gmin']} tâches/jour≤{a['perday']} rappel actif={a['rc']} révisions={a['rv']}/{a['q']} validées={a['valid']}/{a['nst']}",flush=True)
    ok=lambda f:all(f(k,v) for k,v in A.items())
    def gaps_of(page_ev):
        out={}
        for k in A:
            l,L,pr=k;n=150 if L==1 else 60;rs=[]
            for sd in SEEDS:
                if sd==1234 and page_ev is ev:a=A[k]
                else:
                    x=page_ev("([l,v,p,n,s,t])=>SIMI_(l,v,p,n,s,t,3)",[l,L,pr,n,sd,TXT[l]]);x["lvl"]=L;a=ana(x)
                rs.append((a["gmax"],a["valid"],a["nst"],a["coh"],a["tasks"]))
            out[k]=rs
        return out
    GN=gaps_of(ev)
    def elig(rs):return sum(r[2] for r in rs) and sum(r[1] for r in rs)>=.5*sum(r[2] for r in rs)
    def med(rs):
        g=sorted(r[0] for r in rs if r[0] is not None);return g[len(g)//2] if g else None
    MN={k:med(rs) for k,rs in GN.items() if elig(rs)}
    if OLD:
        po=c.new_page();po.goto(BASE+OLD);po.wait_for_timeout(2500);po.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");po.evaluate(H)
        GO=gaps_of(lambda js,*a:po.evaluate(js,*a));po.close()
        xn=[r[0] for rs in GN.values() for r in rs if r[0] is not None];xo=[r[0] for rs in GO.values() for r in rs if r[0] is not None]
        d0=sum(xn)/len(xn)-sum(xo)/len(xo);pool=xn+xo;rng=random.Random(7);hit=0;NP=5000
        for _ in range(NP):
            rng.shuffle(pool);a_,b_=pool[:len(xn)],pool[len(xn):]
            if sum(a_)/len(a_)-sum(b_)/len(b_)>=d0:hit+=1
        pv=(hit+1)/(NP+1);MO={k:med(rs) for k,rs in GO.items() if elig(rs)}
        ck(f"pas de régression de l'écart entre activités ouvertes : moyenne {sum(xn)/len(xn):.1f} (nouvelle) contre {sum(xo)/len(xo):.1f} (ancienne), {len(xn)}/{len(xo)} parcours × graines, permutation unilatérale p = {pv:.2f} (régression si p < 0,05) ; parcours éligibles au-dessus de 15 (médiane) : {sum(1 for v in MN.values() if v and v>15)} contre {sum(1 for v in MO.values() if v and v>15)}",pv>=.05)
    ck("aucune erreur JavaScript pendant les parcours simulés",not perr and ok(lambda k,v:not v["errs"]),[perr[:2],{k:v["errs"] for k,v in A.items() if v["errs"]}])
    ck("pas d'allongement : chaque étape garde 10 questions notées (la tâche finale remplace la 10e)",ok(lambda k,v:all(n==10 for n in v["qn"])),{k:Counter(v["qn"]) for k,v in A.items() if any(n!=10 for n in v["qn"])})
    ck(f"tâche finale dans les bilans d'unité / du niveau (et en révision après 8 étapes sans activité ouverte : {sum(v['inr'] for v in A.values())} fois), en dernière position, adaptée au niveau",ok(lambda k,v:v["inm"] and v["at"] and v["lvok"]))
    ck("au plus 2 tâches finales par jour ; aucune consigne reprise parmi les 8 précédentes",ok(lambda k,v:v["perday"]<=2 and v["rep8"]==0),{k:(v["perday"],v["rep8"]) for k,v in A.items() if v["perday"]>2 or v["rep8"]})
    T2=[v for k,v in A.items() if k[1]>=2]
    fr=sum(v["mtask"] for v in T2)/max(1,sum(v["mstep"] for v in T2))
    ck(f"ni trop fréquentes ni trop rares : tâche finale dans {fr:.0%} des bilans d'unité joués (A2–C1, cible 60–100 %)",.6<=fr<=1,{k:(v["mtask"],v["mstep"]) for k,v in A.items()})
    gm=[v["gmax"] for k,v in A.items() if v["gmax"] is not None]
    ck(f"activité ouverte (tâche ou épisode) au moins toutes les 15 étapes une fois prêt, pour les apprenants qui valident au moins la moitié de leurs étapes ({len(SEEDS)} graines par parcours, médiane ; plus grande médiane : {max([v or 0 for v in MN.values()] or [0])} ; graine 1234 seule, tous profils : {max(gm)})",all(v is None or v<=15 for v in MN.values()),{k:[r[0] for r in GN[k]] for k,v in MN.items() if v and v>15})
    dens=sum(v["tasks"]+v["eps"] for v in T2)/sum(v["dist"] for v in T2);dr=sum(v["tasks"]+v["eps"] for v in T2)/sum(v["steps"] for v in T2)
    ck(f"équilibre acquisition / intégration : activité ouverte pour {dens:.0%} des étapes distinctes parcourues (A2–C1, cible 8–25 %) ; {dr:.0%} des étapes jouées, reprises comprises",.08<=dens<=.25)
    K=Counter();[K.update(v["kinds"]) for v in A.values()]
    ck(f"enchaînement non rigide : « Parle de toi » et missions toutes deux présentes, ni l'une ni l'autre > 75 % ({dict(K)})",min(K.values())>0 and max(K.values())<=.75*sum(K.values()))
    cn=(sum(r[3] for rs in GN.values() for r in rs),sum(r[4] for rs in GN.values() for r in rs));co=cn[0]/max(1,cn[1])
    co1=sum(v["coh"] for v in A.values())/max(1,sum(v["tasks"] for v in A.values()))
    msg=""
    if OLD:
        cO=(sum(r[3] for rs in GO.values() for r in rs),sum(r[4] for rs in GO.values() for r in rs));p1,p0=co,cO[0]/max(1,cO[1])
        pp=(cn[0]+cO[0])/max(1,cn[1]+cO[1]);se=(pp*(1-pp)*(1/max(1,cn[1])+1/max(1,cO[1])))**.5;z=(p1-p0)/se if se else 0
        import math;pz=.5*(1+math.erf(z/2**.5));msg=f" ; ancienne version {p0:.0%} ({cO[0]}/{cO[1]}), baisse significative si p < 0,05 : p = {pz:.2f}"
    ck(f"cohérence : {co:.0%} des tâches ({cn[0]}/{cn[1]}, {len(SEEDS)} graines ; graine 1234 seule : {co1:.0%}) visent un champ de l'unité, une notion fragile ou un objectif grammatical (≥ 90 %){msg}",co>=.9 and (not OLD or pz>=.05))
    a1=[v for k,v in A.items() if k[1]==1]
    ck("A1 débutant : aucune tâche avant d'avoir des acquis à mobiliser, puis tâches et épisodes apparaissent dans le parcours",all(v["first"] is None or v["first"]>=10 for v in a1) and sum(v["tasks"] for v in a1)>0,{k:(v["first"],v["tasks"],v["eps"]) for k,v in A.items() if k[1]==1})
    E=[v for v in A.values() if v["eps"]]
    ck("histoires : chaque situation rencontrée sur le chemin est l'épisode suivant de l'histoire, numéros croissants ; rappel avant chaque épisode qui en suit un autre",
       all(v["epexp"]==v["eps"] and v["epord"] and v["rcmiss"]==0 for v in E),{k:(v["epexp"],v["eps"],v["epord"],v["rc_ep"],v["rcmiss"]) for k,v in A.items() if v["eps"]})
    rcq=sum(v["rc"] for v in T2)/max(1,sum(v["q"] for v in T2));rvq=sum(v["rv"] for v in T2)/max(1,sum(v["q"] for v in T2))
    ck(f"rappel actif et révisions dans le chemin : rappel de mémoire sur {rcq:.1%} des questions, révisions {rvq:.1%} (A2–C1 : chacun ≥ 2 %, révisions ≤ 40 %)",rcq>=.02 and .02<=rvq<=.4)
    vr={pr:(sum(v["valid"] for k,v in A.items() if k[2]==pr),sum(v["nst"] for k,v in A.items() if k[2]==pr)) for pr in ["frequentes","rapide","mixte"]}
    ck(f"seuil 7/10 toujours atteignable : le profil maîtrise rapide valide ≥ 85 % des étapes ({vr})",vr["rapide"][0]>=.85*vr["rapide"][1])
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
