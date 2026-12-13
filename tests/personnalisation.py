# Personnalisation dynamique du chemin de l'accueil (12/12) : apprenants simulés aux profils contrastés qui suivent SEULEMENT
# le chemin (pstart, fin, imEnd réels ; hasard et horloge contrôlés, deux exécutions identiques). La réussite dépend de la
# compétence exercée (ADP_MODL) et, pour le profil « lacunes grammaticales », des notions de grammaire / conjugaison.
# Mesure : ateliers choisis (étape k de chaque unité), part des compétences et des paliers de difficulté des formats, tâches
# finales, états du profil ; compare les parcours entre profils du même niveau et vérifie la couverture (mêmes étapes de contenu,
# dans le même ordre, 10 questions par étape, 4 compétences pratiquées), la stabilité (atelier figé), les acquis d'un ancien
# carnet, la réévaluation (progrès), la distinction faible / pas assez évalué, l'absence d'IA, 5 langues × A1–C1.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/personnalisation.py http://127.0.0.1:8772/ [page] [sortie.json|-] [ancienne_page]
import sys,json
from collections import Counter
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
OUT=sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!="-" else None
OLD=sys.argv[4] if len(sys.argv)>4 else None  # ancienne page (ex. git show 0f09b93:index.html > _old0f0.html) : référence sans personnalisation
LANGS=["es","ca","va","gl","eu"]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
TXT={"es":"Todos los días trabajo en la oficina y como en casa con mi familia. ¿Y tú?","va":"Tots els dies treballe a l'oficina i dine a casa amb la meua família. I tu?",
 "ca":"Cada dia treballo a l'oficina i dino a casa amb la meva família. I tu?","gl":"Todos os días traballo na oficina e como na casa coa miña familia. E ti?",
 "eu":"Egunero bulegoan lan egiten dut eta etxean bazkaltzen dut nire familiarekin. Eta zu?"}
H=r"""
/* parcours guidé (13/12) : les apprenants simulés touchent aussitôt « C'est parti » / « On révise » des cartes de guidage (sauf GDMAN_ : test des cartes elles-mêmes) */
if(typeof gdCard==='function'&&!window._gdc){window._gdc=gdCard;gdCard=function(){window._gdc.apply(this,arguments);if(!window.GDMAN_)gdGo()}}
/* découverte des nouveautés affichée en cours d'étape (après les questions de rappel) : touchée aussitôt elle aussi */
if(typeof gdCard==='function'&&!window._dsc){window._dsc=discShow;discShow=function(){window._dsc.apply(this,arguments);if(!window.GDMAN_&&R&&R.mode==='lesson'&&R.n>0)discGo()}}
window.SEED_=s=>{let a=s>>>0;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
window.OFF_=0;if(!window._dn){window._dn=Date.now;Date.now=()=>window._dn()+window.OFF_}
window.CLR_=(lang,lvl)=>{OFF_=0;S.lang=lang;S.lvl=lvl;S.sr={};S.sc={};S.mi={};S.cns={};S.pth={};S.pthAll=0;S.ds={};S.sk={};S.md={};S.rq={};S.fl={};S.fm={};S.pa={};S.ad=null;S.p2={};S.imm={};S.rat={};
  try{MKDC.clear()}catch(e){};PLC=null;build();XDIRTY=1;xens();ADP.now=()=>Date.now();
  const t=dayN();EQ.filter(x=>x.l<lvl).forEach(x=>S.sr['q:'+x.k]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30});XP.filter(x=>x.l<lvl).forEach(x=>S.sr['e:'+x.e]={b:3,d:t+20,p:3,m:1,c:[1,1,2,0],n:4,k:0,s:t-30})};
/* réussite par compétence (co, ce, ee, eo) ; g = réussite sur la grammaire et la conjugaison (null = comme la compétence) */
window.PROF_={debutant:{co:.72,ce:.72,ee:.72,eo:.72},rapide:{co:.97,ce:.97,ee:.97,eo:.97},oral:{co:.55,ce:.92,ee:.9,eo:.5},
  ecrit:{co:.92,ce:.65,ee:.5,eo:.9},gram:{co:.9,ce:.88,ee:.88,eo:.9,g:.5},equilibre:{co:.82,ce:.82,ee:.82,eo:.82},peu:{co:.8,ce:.8,ee:.8,eo:.8}};
const GR=q=>/^(conj|conjT|exc|excV|excT)$/.test(q.ty)||/^(q:|v:|t:)/.test(q.key||'');
window.SIMQ_=(lang,lvl,prof,steps,seed,txt,perDay,prof2,sw)=>{
  SEED_(seed);CLR_(lang,lvl);const ev=[],errs=[];let day=0;
  for(let s=0;s<steps;s++){
    const P=PROF_[s>=(sw||1e9)?prof2:prof];
    if(s>0&&s%perDay===0){OFF_+=864e5;day++}
    let it=null;try{it=pathItems().find(x=>!x.done&&!x.lock&&!x.test&&!(x.opt&&x.last!=null))}catch(e){errs.push('items '+e)}if(!it)break;
    const st=pathPlan().map[it.id];
    if(st.sit){P2=null;IM=null;try{pstart(it.id);if(P2&&P2.k==='ep'&&!IM){document.getElementById('p2t').value=txt;p2Chk();if(!(P2.res&&P2.res.j.s>=1)&&P2.att<2){document.getElementById('p2t').value=txt+' '+txt;p2Chk()}p2Cont()}
        if(IM){IM.n=8;IM.ok=Math.round(8*(P.co+P.ce)/2);imEnd()}}catch(e){errs.push('sit '+String(e).slice(0,120))}
      ev.push({s,d:day,t:"ep",id:it.id});continue}
    DISC=null;R={mode:"x"};try{pstart(it.id);if(DISC)discGo();if(document.querySelector('.cns'))consStart(it.id)}catch(e){errs.push('pstart '+String(e).slice(0,120))}
    const x={s,d:day,t:"step",id:it.id,sk:st.sk||null,sub:st.sub||"",n:0,q:[],task:null,cons:!!(R&&R.cons)};let g=0;
    while(R&&R.mode==="lesson"&&R.q&&R.n<10&&g++<12){const q=R.q;x.n++;
      try{if(q.p2){const v=Math.random()<(P.ee+P.eo)/2?1:.5;p2LFin(p2An(txt,{g:q.g,min:q.min}),{s:v,c:[],gm:0});x.task={k:q.k,at:R.n}}
        else{const k=adpSk(q.ty)||'ce',base=P.g!=null&&GR(q)?P.g:P[k],dif=Math.max(0,(MKA[q.ty]||2)-1),v=Math.random()<base*Math.pow(.92,dif)?1:0;
          x.q.push([q.ty,k,typeof PFT==='undefined'||PFT[q.ty]==null?-1:PFT[q.ty],v,q.key||null,!!q.rvw]);R.done=false;fin(v===1,q.sol||"",q.key||null)}}catch(e){errs.push('fin '+q.ty+' '+String(e).slice(0,120))}
      R.n++;try{next()}catch(e){errs.push('next '+String(e).slice(0,120));break}}
    x.ok=R&&R.ok;ev.push(x)}
  const P=typeof pfProf==='function'?pfProf():null;
  let rl=0;try{rl=Object.values((adpSt().pk)||{}).filter(z=>z.why==='relax').length}catch(e){}
  return {ev,errs:errs.slice(0,5),prof:P,rl,plan:pathPlanMain().flat.filter(z=>!z.test&&!z.opt).map(z=>z.id)}};
0;
"""
SK=["co","ce","ee","eo"]
def ana(r):
    E=r["ev"];st=[e for e in E if e["t"]=="step"];o={}
    o["k"]=[(e["sk"],e["sub"]) for e in st if e["id"][0]=="k" and e["ok"]>=7]
    ks=[];seen=set();o["ks"]=[]
    for e in st:
        if e["id"][0]=="k" and e["id"] not in seen:seen.add(e["id"]);ks.append(e["sk"]);o["ks"].append((e["s"],e["sk"],e["sub"]))
    o["kseq"]=ks
    Q=[q for e in st for q in e["q"]];o["nq"]=len(Q)
    o["share"]={k:sum(1 for q in Q if q[1]==k)/max(1,len(Q)) for k in SK}
    o["tier"]={k:[sum(1 for q in Q if q[1]==k and q[2]==t)/max(1,sum(1 for q in Q if q[1]==k and q[2]>=0)) for t in (0,1,2)] for k in SK}
    o["tasks"]=sum(1 for e in st if e["task"]);o["tasks_r"]=sum(1 for e in st if e["task"] and (e["id"][0]=="r" or e["id"] in("BR1","BR2")))
    o["mi"]=sum(1 for e in st if e["task"] and e["task"]["k"]=="mi")
    o["qn"]=[e["n"] for e in st if not e["cons"]]
    vis=[];[vis.append(e["id"]) for e in E if e["id"] not in vis]
    pl=[i for i in r["plan"]];o["prefix"]=[i for i in vis if i in pl]==pl[:len([i for i in vis if i in pl])]
    o["content"]=[i for i in vis if i[0] in "vegt"]
    o["valid"]=sum(1 for e in st if e["ok"]>=7);o["nst"]=len(st)
    o["prof"]={k:r["prof"][k]["s"] for k in SK} if r["prof"] else {};o["gram"]=r["prof"]["gram"] if r["prof"] else 0
    o["errs"]=r["errs"];o["dist"]=len(vis);o["rl"]=r.get("rl",0)
    gq=[q for q in Q if q[4] and q[4][:2] in ("v:","q:","t:")];a=b=0
    for i,q in enumerate(Q):
        if q[4] and q[4][:2] in ("v:","q:","t:") and q[3]==0:
            a+=1
            if any(Q[j][4]==q[4] for j in range(i+1,min(len(Q),i+31))):b+=1
    o["gret"]=(b,a);o["grv"]=sum(1 for q in gq if q[5])
    return o
def tv(a,b):return .5*sum(abs(a[k]-b[k]) for k in SK)
def kdiff(a,b):
    n=min(len(a),len(b));return sum(1 for i in range(n) if a[i]!=b[i])/max(1,n),n
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page()
    perr=[];pg.on("pageerror",lambda e:perr.append(str(e)))
    ext=[];pg.on("request",lambda rq:ext.append(rq.url) if not rq.url.startswith(BASE) and not rq.url.startswith("data:") and not rq.url.startswith("blob:") else None)
    pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
    pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}")
    pg.evaluate(H);ev=lambda js,*a:pg.evaluate(js,*a)

    # ---------- 1. faible ≠ pas assez évalué (règles unitaires sur le profil ADP) ----------
    r=ev("""()=>{CLR_('es',2);const q=ty=>({ty,key:null,lv:2});
        for(let i=0;i<2;i++)adpRec(q('dict'),0);                        /* écoute : 2 échecs seulement */
        for(let d=0;d<3;d++){OFF_=d*864e5;for(let i=0;i<5;i++)adpRec(q('type'),i<1?1:0)}  /* écriture : 15 réponses, 80 % d'échecs, 3 jours */
        for(let d=0;d<3;d++){OFF_=d*864e5;for(let i=0;i<5;i++)adpRec(q('read'),1)}       /* lecture : 15 réussites */
        const P=pfProf();return {co:P.co.s,ee:P.ee.s,ce:P.ce.s,eo:P.eo.s,dwCo:[pfDW('listen',P),pfDW('dict',P)],dwEe:[pfDW('build',P),pfDW('type',P)],dwCe:[pfDW('es2fr',P),pfDW('read',P)],gap:pfGap()}}""")
    ck("faible ≠ pas assez évalué : 2 échecs en écoute = « à évaluer » (difficulté standard) ; 15 réponses ratées sur 3 jours en écriture = faible (formats guidés favorisés) ; lecture réussie = solide (formats exigeants)",
       r["co"]=="unk" and r["eo"]=="unk" and r["ee"]=="weak" and r["ce"]=="strong" and r["dwCo"]==[1,1] and r["dwEe"][0]>1>r["dwEe"][1] and r["dwCe"][0]<1<r["dwCe"][1] and r["gap"]==5,r)
    r=ev("""()=>{CLR_('es',2);const q=ty=>({ty,key:null,lv:2});for(let d=0;d<3;d++){OFF_=d*864e5;for(let i=0;i<5;i++)adpRec(q('type'),0)}const a=pfProf().ee.s;
        OFF_=4*864e5;for(let i=0;i<6;i++)adpRec(q('type'),1);const b=pfProf().ee;return {a,b:b.s,rm:b.rm}}""")
    ck("réévaluation continue : une compétence faible qui réussit nettement ses 6 dernières réponses sort du renforcement (pas d'enfermement)",r["a"]=="weak" and r["b"]!="weak",r)

    # ---------- 2. profils contrastés : A2, 5 langues ----------
    PR=["debutant","rapide","oral","ecrit","gram","equilibre"];A={}
    for l in LANGS:
        for pr in PR:
            lvl=1 if pr=="debutant" else 2;n=120 if lvl==1 else 90
            x=ev("([l,v,p,n,t])=>SIMQ_(l,v,p,n,777,t,3)",[l,lvl,pr,n,TXT[l]]);a=ana(x);a["lvl"]=lvl;A[(l,pr)]=a
            sh=" ".join(f"{k}={a['share'][k]:.0%}" for k in SK)
            print(f"   {l} {pr:9s} étapes={a['dist']:3d} ateliers={''.join((k or '?')[:2]+'·' for k in a['kseq'])} parts: {sh} tâches={a['tasks']} (hors bilan {a['tasks_r']}, missions {a['mi']}) profil={a['prof']} gram={a['gram']} validées={a['valid']}/{a['nst']}",flush=True)
    ok=lambda f:all(f(k,v) for k,v in A.items())
    ck("aucune erreur JavaScript pendant les parcours simulés",not perr and ok(lambda k,v:not v["errs"]),[perr[:2],{k:v["errs"] for k,v in A.items() if v["errs"]}])
    ck("pas d'allongement : 10 questions par étape, et chaque profil suit les étapes du parcours dans l'ordre (aucune sautée ni ajoutée)",ok(lambda k,v:all(n==10 for n in v["qn"]) and v["prefix"]),{k:(Counter(v["qn"]),v["prefix"]) for k,v in A.items() if not v["prefix"] or any(n!=10 for n in v["qn"])})
    def ksh(pr,keys):
        a=[s for l in LANGS for s in A[(l,pr)]["kseq"]];return sum(1 for s in a if s in keys)/max(1,len(a)),len(a)
    base={"oral":2/6,"ecrit":2/6,"gram":1/6}
    so,no=ksh("oral",("co","eo"));se,ne=ksh("ecrit",("ce","ee"));sg,ng=ksh("gram",("cj",));
    ck(f"renforcement des compétences faibles : ateliers écoute + parole = {so:.0%} pour « difficultés orales » ; lecture + écriture = {se:.0%} pour « difficultés écrites » (rotation fixe : 33 %) ; conjugaison = {sg:.0%} pour « lacunes grammaticales » (rotation : 17 %)",
       so>=.45 and se>=.45 and sg>=.25,(no,ne,ng))
    sor,_=ksh("ecrit",("co","eo"));ser,_=ksh("oral",("ce","ee"))
    ck(f"profils opposés, ateliers opposés : écoute + parole = {so:.0%} (oral faible) contre {sor:.0%} (écrit faible) ; lecture + écriture = {se:.0%} contre {ser:.0%}",so>sor+.15 and se>ser+.15)
    def runs(seq):
        bad=0
        for i in range(1,len(seq)):
            if seq[i]==seq[i-1]:bad+=1
        for i in range(2,len(seq)):
            if seq[i]==seq[i-1]==seq[i-2]:bad+=1
        return bad
    ck("pas d'enfermement : jamais deux ateliers de suite sur la même compétence",ok(lambda k,v:runs(v["kseq"])==0),{k:v["kseq"] for k,v in A.items() if runs(v["kseq"])})
    def gaps(seq):
        """plus long écart (en ateliers) sans une compétence donnée, pour les 4 compétences, une fois que la séquence a 5 ateliers"""
        if len(seq)<5:return 0
        m=0
        for k in SK:
            last=-1
            for i,x in enumerate(seq+[k]):
                if x==k:m=max(m,i-last-1);last=i
        return m
    allk=lambda pr:Counter(s for l in LANGS for s in A[(l,pr)]["kseq"])
    B={}
    if OLD:
        po=c.new_page();po.goto(BASE+OLD);po.wait_for_timeout(2500);po.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};S.ob=0}catch(e){}}");po.evaluate(H)
        for (l,pr),v in A.items():
            x=po.evaluate("([l,v,p,n,t])=>SIMQ_(l,v,p,n,777,t,3)",[l,v["lvl"],pr,120 if v["lvl"]==1 else 90,TXT[l]]);B[(l,pr)]=ana(x)
        po.close()
        for pr in PR:
            sh=lambda D:{k:round(sum(D[(l,pr)]["share"][k] for l in LANGS)/5,3) for k in SK}
            print(f"   parts moyennes {pr:9s} avant : {sh(B)}  après : {sh(A)}  étapes distinctes avant/après : {sum(B[(l,pr)]['dist'] for l in LANGS)}/{sum(A[(l,pr)]['dist'] for l in LANGS)}  validées avant/après : {sum(B[(l,pr)]['valid'] for l in LANGS)}/{sum(A[(l,pr)]['valid'] for l in LANGS)}",flush=True)
    floor=lambda k:min(.06,min(B[k]["share"].values())-.01) if k in B else .06
    ck("entretien des points forts : aucune compétence absente de plus de 5 ateliers de suite (comme la rotation fixe) ; chaque compétence ≥ 6 % des questions dans chaque parcours (ou pas moins qu'avant la personnalisation, à 1 point près)",
       ok(lambda k,v:gaps(v["kseq"])<=5) and ok(lambda k,v:min(v["share"].values())>=floor(k)),[{pr:dict(allk(pr)) for pr in PR},{k:(gaps(v["kseq"]),round(min(v["share"].values()),3)) for k,v in A.items() if gaps(v["kseq"])>5 or min(v["share"].values())<floor(k)}])
    # difficulté adaptée : formats plus guidés dans la compétence faible, plus exigeants dans la forte
    r=ev("""()=>{const out={};const q=ty=>({ty,key:null,lv:2});
      for(const [name,res] of [['weak',0],['mid',.5],['strong',1]]){CLR_('es',2);
        for(let d=0;d<3;d++){OFF_=d*864e5;for(let i=0;i<8;i++){adpRec(q('type'),name==='mid'?(i%4?1:0):res);adpRec(q('read'),.78);adpRec(q('listen'),.78);adpRec(q('speakF'),.78)}}
        const st=Object.values(pathPlanMain().map).find(x=>x.id[0]==='v'&&x.pt.includes('type'));SEED_(3);
        R={mode:'lesson',t:'Chunk',n:3,ok:0,xp:0,pid:st.id,pt:st.pt,ws:st.ws,dp:st.dp,kn:st.kn,hist:[]};let ee=0,hard=0,easy=0;
        for(let i=0;i<3000;i++){const t=pickType();if(MODL[t]==='ee'){ee++;if(PFT[t]===2)hard++;if(PFT[t]===0)easy++}}
        out[name]={s:pfProf().ee.s,hard:hard/Math.max(1,ee),easy:easy/Math.max(1,ee)}}
      return out}""")
    ck(f"difficulté adaptée (même étape, 3000 tirages) : écriture en production libre {r['weak']['hard']:.0%} si faible < {r['mid']['hard']:.0%} si moyenne < {r['strong']['hard']:.0%} si solide (formats guidés ou de reconnaissance : l'inverse)",
       r["weak"]["s"]=="weak" and r["strong"]["s"]=="strong" and r["weak"]["hard"]<r["mid"]["hard"]<r["strong"]["hard"],r)
    # divergence entre profils du même niveau
    pairs=[("oral","ecrit"),("oral","gram"),("ecrit","gram"),("rapide","oral"),("rapide","ecrit"),("equilibre","oral"),("equilibre","gram")]
    dv={};
    for a_,b_ in pairs:
        d=[kdiff(A[(l,a_)]["kseq"],A[(l,b_)]["kseq"]) for l in LANGS];t=[tv(A[(l,a_)]["share"],A[(l,b_)]["share"]) for l in LANGS]
        dv[a_+"/"+b_]=(round(sum(x[0] for x in d)/len(d),2),round(sum(t)/len(t),3))
    print("   divergence (part d'ateliers différents, distance des parts de compétences) :",dv,flush=True)
    ck("deux apprenants du même niveau reçoivent des activités sensiblement différentes : ≥ 40 % d'ateliers différents entre profils contrastés (oral/écrit/grammaire/rapide), en moyenne sur 5 langues",
       all(dv[k][0]>=.4 for k in ["oral/ecrit","oral/gram","ecrit/gram","rapide/oral","rapide/ecrit"]),dv)
    cov=lambda pr:[A[(l,pr)]["content"] for l in LANGS]
    ck("même couverture : à étapes jouées égales, les étapes de contenu (mots, expressions, grammaire, temps) sont les mêmes et dans le même ordre pour tous les profils A2",
       all(all(a[:min(len(a),len(b))]==b[:min(len(a),len(b))] for a,b in zip(cov(pr),cov("equilibre"))) for pr in PR if pr!="debutant"))
    if B:
        ck("pas d'allongement ni de ralentissement : étapes distinctes atteintes avec le même nombre d'étapes jouées ≥ 95 % de l'ancienne version pour chaque profil",
           all(sum(A[(l,pr)]["dist"] for l in LANGS)>=.95*sum(B[(l,pr)]["dist"] for l in LANGS) for pr in PR),{pr:(sum(B[(l,pr)]["dist"] for l in LANGS),sum(A[(l,pr)]["dist"] for l in LANGS)) for pr in PR})
    gr=lambda D:(sum(D[(l,"gram")]["gret"][0] for l in LANGS),sum(D[(l,"gram")]["gret"][1] for l in LANGS))
    gn=gr(A);go=gr(B) if B else None;rl=sum(A[(l,"gram")]["rl"] for l in LANGS);grv=sum(A[(l,"gram")]["grv"] for l in LANGS)
    ck(f"renforcement grammatical maintenu : profil « lacunes grammaticales », {gn[0]}/{gn[1]} = {gn[0]/max(1,gn[1]):.0%} des notions de grammaire ou de conjugaison ratées reviennent dans les 30 questions suivantes (≥ 75 %"+(f", avant : {go[0]/max(1,go[1]):.0%}" if go else "")+f") ; {grv} révisions ciblées de grammaire ; {rl} retour(s) à l'atelier par défaut",
       gn[1]>0 and gn[0]>=.75*gn[1] and grv>0 and (not go or gn[0]/gn[1]>=go[0]/max(1,go[1])-.05),(gn,go,rl,grv))
    tr_=lambda pr:sum(A[(l,pr)]["tasks_r"] for l in LANGS)
    ck(f"fréquence des tâches finales hors bilan selon la production : écrit faible {tr_('ecrit')} ≥ rapide {tr_('rapide')}",tr_("ecrit")>=tr_("rapide"),{pr:tr_(pr) for pr in PR})
    deb=[A[(l,"debutant")] for l in LANGS]
    r=ev("""()=>{CLR_('es',1);const P=pfProf(),o=[];for(let u=0;u<6;u++){const c=pfChoose(u,P);o.push([c.c,c.tag]);const z=adpSt();z.ph=(z.ph||[]).concat(c.c)}return {P:ADP.SKS.map(k=>P[k].s),o}}""")
    nr=sum(1 for v in deb for x in v["ks"] if x[2]=="Renforcement");nk=sum(len(v["ks"]) for v in deb)
    ck(f"débutant : sans preuves, les ateliers suivent la rotation par défaut en mode « Évaluation » ; ensuite profil homogène = peu de renforcement ({nr}/{nk} ateliers) ; à la fin, au plus 1 débutant sur 5 avec une compétence jugée faible (dans ce modèle, les formats de production sont plus durs à réussir : un écart réel peut apparaître)",
       r["P"]==["unk"]*4 and [x[0] for x in r["o"]]==["co","ph","ee","ce","cj","eo"] and all(x[1] in ("Évaluation","") for x in r["o"]) and nr<=nk/3 and sum(1 for v in deb if "weak" in v["prof"].values())<=1 and all(list(v["prof"].values()).count("weak")<=1 for v in deb),[r,[v["ks"] for v in deb],[v["prof"] for v in deb]])
    rp=[A[(l,"rapide")] for l in LANGS]
    ck("apprenant rapide : aucune compétence jugée faible ; valide ≥ 85 % des étapes",all("weak" not in v["prof"].values() for v in rp) and sum(v["valid"] for v in rp)>=.85*sum(v["nst"] for v in rp),[v["prof"] for v in rp])
    rf=lambda pr,keys,l:any(x[1] in keys and x[2]=="Renforcement" for x in A[(l,pr)]["ks"])
    ck("profils détectés : un atelier « Renforcement » en écoute ou parole pour « difficultés orales », en lecture ou écriture pour « difficultés écrites », en conjugaison (ou lacune de grammaire relevée) pour « lacunes grammaticales », dans chaque langue",
       all(rf("oral",("co","eo"),l) and rf("ecrit",("ce","ee"),l) and (rf("gram",("cj",),l) or A[(l,"gram")]["gram"]>0) for l in LANGS),{l:(A[(l,"oral")]["ks"],A[(l,"ecrit")]["ks"],A[(l,"gram")]["ks"]) for l in LANGS})
    # ---------- 3. profil insuffisamment évalué ----------
    r=[ev("([l,t])=>{const x=SIMQ_(l,2,'peu',4,99,t,3);return {P:x.prof,k:pathItems().filter(i=>i.id[0]==='k').slice(0,2).map(i=>i.sub)}}",[l,TXT[l]]) for l in LANGS]
    ck("profil peu évalué (4 étapes) : aucune compétence jugée faible ; au moins une encore « à évaluer »",all(not any(x["P"][k]["s"]=="weak" for k in SK) and any(x["P"][k]["s"]=="unk" for k in SK) for x in r),[{k:x["P"][k]["s"] for k in SK} for x in r])

    # ---------- 4. réévaluation : un apprenant oral faible qui progresse ----------
    mix=[]
    for l in LANGS[:3]:
        v=ana(ev("([l,t])=>SIMQ_(l,2,'oral',150,555,t,3,'rapide',60)",[l,TXT[l]]))
        f=lambda a:round(sum(1 for x in a if x[1] in("co","eo"))/max(1,len(a)),2)
        mix.append((f([x for x in v["ks"] if x[0]<60]),f([x for x in v["ks"] if x[0]>=75]),v["prof"]["co"],v["prof"]["eo"],len(v["ks"])))
    ck("réévaluation : après des progrès à l'oral (étape 60), les ateliers oraux reculent (après l'étape 75 < avant l'étape 60) et l'oral n'est plus jugé faible",all(a>b and "weak" not in (c_,d_) for a,b,c_,d_,n in mix),mix)

    # ---------- 5. stabilité et acquis ----------
    r=ev("""()=>{CLR_('es',2);const pl=pathPlanMain(),f=pl.flat.filter(x=>!x.test&&!x.opt);const k0=f.find(x=>x.id[0]==='k');
        /* ancien carnet : étapes faites jusqu'au 2e atelier inclus, sans choix figé */
        const i2=f.indexOf(f.filter(x=>x.id[0]==='k')[1]);f.slice(0,i2+1).forEach(x=>{S.pth[pthK(x.id)]=8;S.pa[pthK(x.id)]=8});
        const before=JSON.stringify(S.pth),labs0=pathItems().filter(x=>x.done&&x.id[0]==='k').map(x=>x.lab).join('|');PLC=null;
        const labs1=pathItems().filter(x=>x.done&&x.id[0]==='k').map(x=>x.lab).join('|');
        /* l'atelier en cours se fige, et ne change plus même si le profil change */
        const k3=f.filter(x=>x.id[0]==='k')[2];f.slice(i2+1,f.indexOf(k3)).forEach(x=>{S.pth[pthK(x.id)]=8});pathItems();const c1=pfGet(k3.id);
        for(let i=0;i<30;i++)adpRec({ty:'dict',key:null,lv:2},0);for(let i=0;i<30;i++)adpRec({ty:'speakF',key:null,lv:2},0);PLC=null;pathItems();const c2=pfGet(k3.id),lab=pathItems().find(x=>x.id===k3.id);
        return {same:before===JSON.stringify(Object.fromEntries(Object.entries(S.pth).filter(([k])=>before.includes(k)))),labs:labs0===labs1&&labs0.length>0,c1,c2,lab:lab.lab,sub:lab.sub,st:pathPlanMain().map[k3.id].sk}}""")
    ck("chemin stable : ateliers déjà faits par un ancien carnet inchangés ; atelier figé quand il devient l'étape en cours (même compétence après un changement de profil), libellé = compétence choisie",
       r["same"] and r["labs"] and r["c1"] and r["c2"] and r["c1"]["c"]==r["c2"]["c"] and r["st"]==r["c1"]["c"],r)
    ck("aucune requête vers l'IA ni vers un service externe (personnalisation sans IA)",not [u for u in ext if "workers.dev" in u or "googleapis" in u or "gemini" in u],ext[:5])

    # ---------- 6. compatibilité : 5 langues × A1–C1, sans micro ----------
    r=ev("""()=>{const o={};for(const l of LK)for(let L=1;L<=5;L++){CLR_(l,L);const pl=pathPlanMain(),ks=pl.flat.filter(x=>x.id[0]==='k');const bad=[];
        for(const k of ks){S.pth[pthK(k.id)]=0;pfFreeze(k.id);const st=pl.map[k.id];if(!st.pt||!st.pt.length||!PFK.includes(st.sk))bad.push(k.id)}
        o[l+L]={n:ks.length,bad:bad.length,fz:ks.filter(k=>pfGet(k.id)).length}}return o}""")
    pn=c.new_page();pn.add_init_script("delete window.SpeechRecognition;delete window.webkitSpeechRecognition;window.webkitSpeechRecognition=undefined;window.SpeechRecognition=undefined;")
    pn.goto(BASE+PAGE);pn.wait_for_timeout(2500);pn.evaluate(H)
    r2=pn.evaluate("""()=>{CLR_('es',2);const q=ty=>({ty,key:null,lv:2});for(let d=0;d<3;d++){OFF_=d*864e5;for(let i=0;i<5;i++){adpRec(q('type'),0);adpRec(q('read'),1)}}const P=pfProf();
        const cs=[0,1,2,3,4,5,6,7,8,9,10,11].map(u=>{const c=pfChoose(u,P);const z=adpSt();z.ph=(z.ph||[]).concat(c.c);return c.c});CLR_('es',2);const pl=pathPlanMain(),ks=pl.flat.filter(x=>x.id[0]==='k');let ept=null;for(const k of ks){pfFreeze(k.id);const st=pl.map[k.id];if(st.sk==='eo'){ept={pt:st.pt,t:st.t,tag:st.sub||''};break}S.pth[pthK(k.id)]=8}return {sr:!!SR,eo:P.eo.s,cs,ept}}""");pn.close()
    r={"o":r,"eo":r2["eo"],"ch":r2["cs"],"sr":r2["sr"],"ept":r2["ept"]}
    ck("5 langues × A1–C1 : chaque atelier peut se figer et garde des formats valides ; sans micro, la parole est « non disponible » mais l'atelier oral reste dans la rotation (décision de Max, 13/12), en exercices écrits, sans étiquette de renforcement",
       all(v["bad"]==0 and v["fz"]==v["n"] and v["n"]>=5 for v in r["o"].values()) and not r["sr"] and r["eo"]=="na" and 1<=r["ch"].count("eo")<=3
       and r["ept"] and r["ept"]["t"]=="EO" and not r["ept"]["tag"] and not [x for x in r["ept"]["pt"] if x in ("speak","rep","speakF","speakC","speakQ")],{"sr":r["sr"],"eo":r["eo"],"ch":r["ch"],"ept":r["ept"],"bad":{k:v for k,v in r["o"].items() if v["bad"] or v["fz"]!=v["n"]}})
    if OUT:json.dump({"/".join(k):v for k,v in A.items()},open(OUT,"w"),ensure_ascii=False,indent=0)
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
