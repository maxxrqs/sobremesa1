# Phase 2 pédagogique (12/12) : production personnelle, missions, histoires (situations chaînées), transfert réel,
# consolidation par réemploi, adaptation. Vérifie la diversité des réponses acceptées dans les 5 langues, les faux positifs
# de transfert, la progression des histoires, l'adaptativité, les sauvegardes et l'interface (3 langues d'interface, 360 px).
# Usage : python3 tests/phase2_pedagogie.py URL   (serveur : python3 tests/rangesrv.py 8774 .)
import sys,json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8774/"
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# réponses libres variées (même consigne, formulations différentes), dans les 5 langues
SM={"es":{"hier":["Ayer trabajé toda la mañana y por la tarde fui al cine con mi hermana.","Ayer me levanté tarde, comí en casa y después leí un libro.","No hice nada especial: estuve en casa y vi una película con mis amigos."],"pres":"Todos los días trabajo en la oficina y como en casa con mi familia.","pic":["Hola, ¿quieres hacer un picnic el sábado? Yo llevo pan, queso y fruta.","El domingo por la mañana vamos al parque. Tú puedes traer agua y tomates, ¿vale?","¿Te va bien el viernes a las cinco? Compro bocadillos y zumo de naranja."]},
"va":{"hier":["Ahir vaig treballar tot el matí i per la vesprada vaig anar al cine amb la meua germana.","Ahir em vaig alçar tard, vaig dinar a casa i després vaig llegir un llibre.","No vaig fer res especial: vaig estar a casa i vaig veure una pel·lícula amb els meus amics."],"pres":"Tots els dies treballe a l'oficina i dine a casa amb la meua família.","pic":["Hola, vols fer un pícnic dissabte? Jo porte pa, formatge i fruita.","Diumenge de matí anem al parc. Tu pots portar aigua i tomaques, val?","Et va bé divendres a les cinc? Compre entrepans i suc de taronja."]},
"ca":{"hier":["Ahir vaig treballar tot el matí i a la tarda vaig anar al cinema amb la meva germana.","Ahir em vaig llevar tard, vaig dinar a casa i després vaig llegir un llibre.","No vaig fer res especial: vaig estar a casa i vaig veure una pel·lícula amb els meus amics."],"pres":"Cada dia treballo a l'oficina i dino a casa amb la meva família.","pic":["Hola, vols fer un pícnic dissabte? Jo porto pa, formatge i fruita.","Diumenge al matí anem al parc. Tu pots portar aigua i tomàquets, d'acord?","Et va bé divendres a les cinc? Compro entrepans i suc de taronja."]},
"gl":{"hier":["Onte traballei toda a mañá e pola tarde fun ao cine coa miña irmá.","Onte erguinme tarde, xantei na casa e despois lin un libro.","Non fixen nada especial: estiven na casa e vin unha película cos meus amigos."],"pres":"Todos os días traballo na oficina e como na casa coa miña familia.","pic":["Ola, queres facer un pícnic o sábado? Eu levo pan, queixo e froita.","O domingo pola mañá imos ao parque. Ti podes traer auga e tomates, vale?","Venche ben o venres ás cinco? Merco bocadillos e zume de laranxa."]},
"eu":{"hier":["Atzo goiz osoan lan egin nuen eta arratsaldean zinemara joan nintzen nire ahizparekin.","Atzo berandu jaiki nintzen, etxean bazkaldu nuen eta gero liburu bat irakurri nuen.","Ez nuen ezer berezirik egin: etxean egon nintzen eta film bat ikusi nuen nire lagunekin."],"pres":"Egunero bulegoan lan egiten dut eta etxean bazkaltzen dut nire familiarekin.","pic":["Kaixo, piknik bat egin nahi duzu larunbatean? Nik ogia, gazta eta fruta eramango ditut.","Igandean goizean parkera joango gara. Zuk ura eta tomateak ekar ditzakezu, ados?","Ondo datorkizu ostiralean bostetan? Ogitartekoak eta laranja zukua erosiko ditut."]}}
BAD={"fr":"Hier j'ai mangé une paella avec mon ami à la plage et c'était très bon.","gib":"asdf qwer zxcv tyui ghjk lkjh poiu mnbv","short":{"es":"Ayer fui.","va":"Ahir vaig anar.","ca":"Ahir vaig anar.","gl":"Onte fun.","eu":"Atzo joan nintzen."},
     "list":{"es":"pan queso fruta agua sábado parque playa tomate","va":"pa formatge fruita aigua dissabte parc platja","ca":"pa formatge fruita aigua dissabte parc platja","gl":"pan queixo froita auga sábado parque praia","eu":"ogia gazta fruta ura larunbata parkea hondartza"}}
H=r"""
window.FRESH_=()=>{S.sr={};S.sc={};S.mi={};S.p2={};MKDC.clear()};
window.ENT_=(p,ago)=>({b:Math.min(5,p),d:dayN()+3,p,m:1,c:[1,1,p>=3?2:0,p>=4?2:0],n:4,k:0,s:dayN()-(ago==null?3:ago)});
window.LANG_=(l,v)=>{S.lang=l;S.lvl=v||2;build();XDIRTY=1;xens()};
window.HIER_="Raconte ce que tu as fait hier.";
0;
"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(service_workers="block");pg=c.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(BASE+"index.html");pg.wait_for_timeout(2500);ev=pg.evaluate
    ev("()=>{S.ob=0;save()}");ev(H)

    # ---------- A. production libre : plusieurs formulations acceptées, aucune réponse modèle ----------
    for l,d in SM.items():
        r=ev("""([l,d,B])=>{LANG_(l,2);const J=(t,g)=>p2Judge(p2An(t,{g,min:7})).s;
          return {hier:d.hier.map(t=>J(t,['past'])),pic:d.pic.map(t=>J(t,['time','food','q'])),pres:J(d.pres,['past']),
            fr:J(B.fr,[]),gib:J(B.gib,[]),short:J(B.short[l],['past']),list:J(B.list[l],[])}}""",[l,d,BAD])
        ck(f"{l} : 3 récits du passé différents acceptés, 3 messages de mission différents acceptés",r["hier"]==[1,1,1] and r["pic"]==[1,1,1],r)
        ck(f"{l} : objectif non rempli (présent au lieu du passé) → « presque », jamais accepté",r["pres"]==0.5,r)
        ck(f"{l} : refusé : texte français, charabia, trop court, liste de mots sans verbe",r["fr"]==0 and r["gib"]==0 and r["short"]<1 and r["list"]<1,r)

    # ---------- B. transfert : faux positifs écartés, confirmation exigée ----------
    ev("()=>LANG_('es',2)")
    TX="Ayer yo comí paella con el amigo en la playa, pero no tenía hambre porque desayuné mucho."
    r=ev("""(T)=>{FRESH_();for(const k of ['v:comer','la playa','pero','porque','ayer','el amigo','hola','v:tener'])S.sr[k]=ENT_(4);
      const a=p2An(T,{g:['past'],min:7}),ok=p2Judge(a).s,u=p2Use(a.keys,{pr:'',fr:HIER_,shown:new Set(),ctx:'p:pp_hier'});
      return {ok,keys:a.keys,tq:u.tq,T:u.T,ayer:!!(S.sr.ayer.tq||[]).length,cut:mkCUT('v:comer')}}""",TX)
    ck("jeu d'essai : réponse acceptée, notions repérées",r["ok"]==1 and "v:comer" in r["keys"] and "la playa" in r["keys"],r)
    ck("1er réemploi spontané : « à confirmer » seulement, aucun transfert compté (état U)",("v:comer" in r["tq"]) and not r["T"] and r["cut"]=="U",r)
    ck("notion suggérée par la consigne française (« hier » → ayer) : écartée",not r["ayer"],r)
    r=ev("""(T)=>{const a=p2An(T,{g:['past'],min:7});const o=c=>p2Use(a.keys,{pr:'',fr:HIER_,shown:new Set(),ctx:c});
      S.sr['v:comer']=ENT_(4);o('p:pp_hier');S.sr['v:comer'].tq.forEach(x=>x.d--);const r2=o('p:pp_hier');
      S.sr['v:comer']=ENT_(4);o('p:pp_hier');const r3=o('p:pp_weekend');const t3=S.sr['v:comer'].t||0;
      S.sr['v:comer'].tq.forEach(x=>x.d--);const r4=o('p:pp_voyage');const e=S.sr['v:comer'];
      return {r2:r2.T,r3:r3.T,t3,r4:r4.T,t:e.t,tc:e.tc,cut:mkCUT('v:comer'),tq:e.tq}}""",TX)
    ck("même contexte rejoué un autre jour : pas de transfert",not r["r2"],r)
    ck("autre contexte le même jour que le 1er réemploi : pas encore de transfert",r["t3"]==0 and "v:comer" not in r["r3"],r)
    ck("réemploi dans un autre contexte, un autre jour : transfert confirmé (T), contextes notés",("v:comer" in r["r4"]) and r["t"]==1 and r["cut"]=="T" and "p:pp_voyage" in r["tc"],r)
    r=ev("""(T)=>{const a=p2An(T,{g:['past'],min:7}),k='la playa',run=(e,o)=>{S.sr={};S.sr[k]=e;S.sr[k].tq=[{c:'p:old',d:dayN()-2}];return p2Use(a.keys,Object.assign({pr:'',fr:HIER_,shown:new Set(),ctx:'p:new'},o||{}))};
      const z=u=>u.T.includes(k)||u.tq.includes(k);
      return {today:z(run(ENT_(4,0))),p2:z(run(ENT_(2))),est:z(run(Object.assign(ENT_(4),{g:1}))),shown:z(run(ENT_(4),{shown:new Set([k])})),
        prompt:z(run(ENT_(4),{pr:'Estás en la playa con tu amiga.'})),pol:(()=>{S.sr={hola:ENT_(4)};S.sr.hola.tq=[{c:'p:old',d:dayN()-2}];const u=p2Use(sitNo('es','Hola, ¿qué tal?'),{pr:'',fr:'',shown:new Set(),ctx:'p:new'});return u.T.length+u.tq.length>0})(),
        ok:z(run(ENT_(4)))}}""",TX)
    ck("transfert refusé : notion pratiquée aujourd'hui, palier 2, palier estimé, montrée dans les idées, présente dans le texte affiché, formule de politesse",
       not any([r["today"],r["p2"],r["est"],r["shown"],r["prompt"],r["pol"]]) and r["ok"],r)
    # production refusée (texte français, deux essais) : aucune preuve, historique noté
    r=ev("""()=>{FRESH_();S.sr['la playa']=ENT_(4);p2Go('pp',P2T.find(t=>t.id==='pp_hier'));document.getElementById('p2t').value="Hier je suis allé à la plage avec mon ami.";p2Chk();
      document.getElementById('p2t').value="Hier je suis allé à la plage avec mon ami, c'était bien.";p2Chk();const h=p2St().h;return {s:h[h.length-1].s,tq:S.sr['la playa'].tq||[],btn:!!document.querySelector('.p2 .btn[onclick="p2Cont()"]')}}""")
    ck("production refusée deux fois : rien dans le carnet, essai noté (score 0), on peut continuer",r["s"]==0 and r["tq"]==[] and r["btn"],r)
    # mise en situation guidée (consigne qui décrit la réponse) : jamais de transfert
    r=ev("""()=>{FRESH_();const s=immP('es').find(x=>x.id==='a1mercado');s.st.forEach(st=>{(sitNo('es',st.m||st.g)||[]).forEach(k=>{S.sr[k]=ENT_(4)})});const b0=JSON.stringify(Object.values(S.sr).map(e=>[e.t||0,(e.tq||[]).length]));
      imStart('a1mercado');for(let i=0;i<12&&IM&&IM.s.st[IM.i];i++){const st=IM.cur;if(st.k==='R')imR(IM.opts.indexOf(st.g));else{IM.typed=true;imDraw();document.getElementById('ti').value=st.m;imW()}IM.i++;imShow()}
      return {same:JSON.stringify(Object.values(S.sr).map(e=>[e.t||0,(e.tq||[]).length]))===b0,n:Object.keys(S.sr).length}}""")
    ck("mise en situation guidée réussie en entier : aucune preuve de transfert (ni T, ni « à confirmer »)",r["same"] and r["n"]>3,r)
    # discussion libre avec l'IA : seule une phrase tapée, sans erreur relevée, compte
    r=ev("""()=>{FRESH_();S.sr['la playa']=ENT_(4);const c={s:CVS[0],guided:false},t='Ayer fui a la playa con mi hermana y comimos allí.';
      const z=()=>!!(S.sr['la playa'].tq||[]).length;
      p2Cv({w:'me',t,hint:true,pr:''},c);const h=z();p2Cv({w:'me',t,pr:''},Object.assign({},c,{guided:true}));const g=z();
      p2Cv({w:'me',t,pr:'¿Te gusta la playa?'},c);const pr=z();p2Cv({w:'me',t,pr:''},c);const ok=z();
      return {h,g,pr,ok,wired:String(cvTurn).includes('p2Cv(lm,c)')&&String(cvTurn).includes('!fx')&&String(cvSend).includes('hint:txt!=null')}}""")
    ck("discussion IA : proposition cliquée, mode guidé ou mot repris de l'IA → rien ; phrase tapée sans erreur → « à confirmer »",not r["h"] and not r["g"] and not r["pr"] and r["ok"] and r["wired"],r)

    r=ev("""()=>{FRESH_();S.sr['la playa']=ENT_(4);S.sr['la playa'].tq=[{c:'p:old',d:dayN()-2}];p2Seen(['la playa']);
      const u=p2Use(sitNo('es','Ayer fui a la playa con mi hermana.'),{pr:'',fr:'',shown:new Set(),ctx:'p:new'});const st=p2St();st.sd={'la playa':dayN()-1};
      const u2=p2Use(sitNo('es','Ayer fui a la playa con mi hermana.'),{pr:'',fr:'',shown:new Set(),ctx:'p:new'});return {a:u.T.length+u.tq.length,b:u2.T}}""")
    ck("notion travaillée en mise en situation aujourd'hui : pas de transfert ; travaillée la veille : transfert possible",r["a"]==0 and r["b"]==["la playa"],r)
    # justesse : seules les formes vérifiables sans IA prouvent quelque chose ; une erreur locale annule toute preuve
    r=ev("""()=>{FRESH_();const t=dayN();for(const k of ['v:comer','la playa','el queso','pero','v:ir','con'])S.sr[k]=Object.assign(ENT_(4),{d:t-1});
      const E=x=>{const a=p2An(x,{g:[],min:4});return {s:p2Judge(a).s,est:p2Est(a),err:a.gr.err}};
      const nosub=E('Ayer comí paella en casa con mi hermana.'),sub=E('Ayer yo comí paella en casa con mi hermana.'),bad=E('Ayer yo comió en la playa con mi hermana.'),
        det=E('Quiero la queso y pan para mi hermana.'),ok=E('Quiero el queso y pan, pero no tengo dinero.');
      p2Go('pp',P2T.find(x=>x.id==='pp_hier'));document.getElementById('p2t').value='Ayer yo comió en la playa con mi hermana, pero no fui al cine.';p2Chk();
      const ui={s:P2.res.j.s,msg:document.querySelector('.p2').innerText.includes('yo comió')};document.getElementById('p2t').value='Ayer yo comió en la playa con mi hermana, pero no fui al cine nunca.';p2Chk();
      const d0=S.sr['la playa'].d,tq0=(S.sr['la playa'].tq||[]).length+(S.sr.pero.tq||[]).length;P2=null;
      return {nosub:nosub.est.includes('v:comer'),sub:sub.est.includes('v:comer'),bad:[bad.s,bad.est.length,bad.err],det:[det.s,det.est.length],ok:[ok.s,ok.est.includes('el queso'),ok.est.includes('pero'),ok.est.includes('con')],ui,d0:d0-t,tq0,
        adp:JSON.stringify(adpFmt({ty:'p2W'}))}}""")
    ck("justesse : verbe sans sujet exprimé → mobilisé mais sans preuve ; avec son pronom sujet accordé → vérifiable",not r["nosub"] and r["sub"],r)
    ck("erreur locale (« yo comió », « la queso ») → « presque », message d'accord, aucune notion prouvée",r["bad"][0]==0.5 and r["bad"][1]==0 and r["det"]==[0.5,0] and r["ui"]["s"]==0.5 and r["ui"]["msg"],r)
    ck("phrase sans erreur : nom accordé et connecteur prouvés, préposition courte jamais",r["ok"]==[1,True,True,False],r)
    ck("production avec erreur, deux essais : ni révision consolidée, ni transfert « à confirmer » (dates intactes)",r["d0"]==-1 and r["tq0"]==0,r)
    ck("profil de compétences : une production libre non corrigée pèse peu et ne compte pas comme production",r["adp"]=='{"w":0.3,"prod":false}',r)
    # ---------- C. consolidation : le réemploi remplace la révision ----------
    r=ev("""()=>{FRESH_();const t=dayN();S.sr['la playa']=Object.assign(ENT_(3,5),{d:t-1,b:3});S.sr['el amigo']=Object.assign(ENT_(3,5),{d:t+5});
      const u=p2Use(sitNo('es','Ayer fui a la playa con el amigo de mi hermana.'),{pr:'',fr:'',shown:new Set(),ctx:'p:x'}),a=S.sr['la playa'],f=S.sr['el amigo'];
      return {cr:u.cr,d:a.d-t,b:a.b,p:a.p,u:a.u===t,fd:f.d-t,due:mkDue().some(x=>x.key==='la playa')}}""")
    ck("notion échue réemployée spontanément : révision faite (date repoussée), ni boîte ni palier changés ; notion non échue intacte",
       r["cr"]==["la playa"] and r["d"]>=1 and r["b"]==3 and r["p"]==3 and r["u"] and r["fd"]==5 and not r["due"],r)
    r=ev("""()=>{FRESH_();const t=dayN();['el pan','el queso','la fruta','el agua','el tomate','la naranja','la leche','el café'].forEach(k=>{S.sr[k]={b:0,d:t,p:1,m:1,c:[1,0,0,0],n:3,k:2,s:t-1}});
      for(let i=0;i<30;i++)S.sr['x'+i]=ENT_(3);let food=0;for(let i=0;i<40;i++){const T=p2Pick('pp');if(T.g.includes('food'))food++}
      const ld=adLoad();return {food,frag:ld.frag}}""")
    ck(f"consolidation dans un autre contexte : notions fragiles (nourriture) → consigne qui y fait penser choisie {r['food']}/40",r["frag"]>=5 and r["food"]>=28,r)

    # ---------- D. adaptation ----------
    r=ev("""()=>{FRESH_();const mi=P2T.find(t=>t.id==='mi_picnic'),o={};for(const l of [1,3,5]){S.lvl=l;o[l]=p2Goals(mi).length}S.lvl=2;
      const st=p2St();st.h=[];const e0=p2Ease();st.h=[{s:0,n:3,need:7},{s:.5,n:5,need:7}];const e1=p2Ease();st.h=[{s:1,n:20,need:7},{s:1,n:15,need:7},{s:1,n:12,need:7}];const e2=p2Ease();
      st.h=[{s:0,n:3,need:7},{s:.5,n:5,need:7}];p2Go('pp');const m1=P2.min;st.h=[];p2Go('pp');const m0=P2.min;P2=null;
      return {g:o,e:[e0,e1,e2],m:[m1,m0]}}""")
    ck("mission : 2 objectifs en A1, 3 en B1, 4 en C1",r["g"]=={"1":2,"3":3,"5":4},r)
    ck("difficulté ajustée : après des échecs la longueur attendue baisse, après des réussites amples elle monte",r["e"]==[1,0.75,1.25] and r["m"][0]<r["m"][1],r)
    r=ev("""()=>{FRESH_();S.lvl=2;const a=p2Next();for(let i=0;i<6;i++)S.sr['k'+i]=ENT_(3);const b=p2Next();const st=p2St();st.h=[{id:'pp_hier',k:'pp',d:dayN(),s:1,n:9,need:7}];const c=p2Next();
      st.h=[];S.mode='cl';home();const card=!!document.querySelector('.p2h');st.h=[{id:'pp_hier',k:'pp',d:dayN(),s:1,n:9,need:7}];home();const card2=!!document.querySelector('.p2h');return {a,b:b&&b.k,c,card,card2}}""")
    # intégration au parcours (12/12) : plus de suggestion séparée sur l'accueil, les activités sont dans le chemin (tests/integration_parcours.py)
    ck("fréquence : rien tant qu'il n'y a pas 6 notions utilisables, une par jour ; aucune suggestion séparée sur l'accueil (tout passe par le chemin)",r["a"] is None and r["b"] in ("pp","mi","ep") and r["c"] is None and not r["card"] and not r["card2"],r)
    r=ev("""()=>{FRESH_();S.lvl=1;const all=P2T.filter(t=>t.l[0]<=1&&1<=t.l[1]);S.lvl=5;const c1=P2T.filter(t=>t.l[0]<=5&&5<=t.l[1]);S.lvl=2;
      return {a1:all.map(t=>t.g.filter(g=>['past','cond','society'].includes(g)).length).reduce((a,b)=>a+b,0),c1:c1.length,a1n:all.length}}""")
    ck("progressivité : aucune consigne A1 n'exige le passé, le conditionnel ou un thème abstrait ; consignes disponibles à chaque niveau",r["a1"]==0 and r["a1n"]>=6 and r["c1"]>=6,r)

    # ---------- E. histoires : épisodes chaînés, rappel libre de l'épisode précédent ----------
    r=ev("""()=>{const o={};for(const l of LK){const ids=new Set(immP(l).map(s=>s.id));o[l]=P2E.every(a=>a.s.every(id=>ids.has(id)))}
      const used=P2E.flatMap(a=>a.s);return {o,dup:used.length!==new Set(used).size,lv:P2E.every(a=>a.s.every(id=>immP('es').find(s=>s.id===id).l===a.L))}}""")
    ck("histoires : épisodes présents dans les 5 langues, sans doublon, au niveau de leur histoire",all(r["o"].values()) and not r["dup"] and r["lv"],r)
    r=ev("""()=>{FRESH_();S.lvl=1;for(let i=0;i<6;i++)S.sr['k'+i]=ENT_(3);const so=window.sitOK;window.sitOK=()=>true;
      const E=p2Eps(P2E[0]);const n0=p2EpNext();p2Go('ep');const play0=!!IM&&IM.s.id===E[0].id&&IM.ep&&IM.ep.i===0;IM.ok=5;IM.n=6;imEnd();const btn=document.body.innerHTML.includes('p2Hub()');
      const n1=p2EpNext();const ed=p2St().ed===dayN(),nx=p2Next();
      p2Go('ep');const rap=document.querySelector('.p2 h2').textContent,goals=P2.g.slice();
      document.getElementById('p2t').value='Hola, me llamo Marta. Soy de Francia y vivo aquí. Mi amiga es muy simpática.';p2Chk();const s=P2.res.j.s;p2Cont();
      const play1=!!IM&&IM.s.id===E[1].id&&IM.ep&&IM.ep.i===1;IM=null;window.sitOK=so;
      return {i0:n0.i,prev0:n0.prev,play0,btn,i1:n1.i,prev1:n1.prev&&n1.prev.id,e0:E[0].id,ed,nx,rap,goals,s,play1,h:p2St().h.map(x=>x.k)}}""")
    ck("épisode 1 : directement la mise en situation (format adapté au palier), fin → « Continuer l'histoire », épisode suivant débloqué",
       r["i0"]==0 and r["prev0"] is None and r["play0"] and r["btn"] and r["i1"]==1 and r["prev1"]==r["e0"],r)
    ck("pas d'autre suggestion le jour d'un épisode joué",r["ed"] and r["nx"] is None,r)
    ck("épisode 2 : rappel libre de l'épisode précédent (personnage récurrent, A1 sans exigence de passé), puis la situation suivante",
       "Lucía" in r["rap"] and r["goals"]==[] and r["s"]==1 and r["play1"] and r["h"]==["ep"],r)
    r=ev("""()=>{const so=window.sitOK;window.sitOK=()=>true;const res={};for(const ago of [0,2]){FRESH_();S.lvl=1;for(let i=0;i<6;i++)S.sr['k'+i]=ENT_(3);
        const E=p2Eps(P2E[0]),prev=E[0],ks=[];prev.st.forEach(st=>sitNo('es',st.n+' '+(st.m||st.g)).forEach(k=>ks.push(k)));
        const k=ks.find(x=>!/^[ev]:/.test(x)&&!(p2Fld('es').get(x)||new Set()).has('polite'))||ks[0];S.sr[k]=ENT_(4,3);
        p2St().ep={h1:{i:1,d:dayN()-ago,x:{[prev.id]:dayN()-ago}}};p2Go('ep');const f=sitLab(k);document.getElementById('p2t').value='Hoy estoy bien. '+f.charAt(0).toUpperCase()+f.slice(1)+' es muy bonito y yo vivo aquí con mi familia.';p2Chk();
        res[ago]={k,s:P2.res.j.s,tq:(P2.res.u||{tq:[]}).tq.includes(k)};P2=null;IM=null}window.sitOK=so;return res}""")
    ck("rappel d'épisode : notion de l'épisode précédent réemployée 2 jours après → « à confirmer » ; épisode joué le jour même → rien",r["2"]["s"]==1 and r["2"]["tq"] and not r["0"]["tq"],r)
    r=ev("""()=>{FRESH_();S.lvl=1;p2St().ep={h1:{i:2,d:dayN()-3}};const nx=p2EpNext().sc.id;imStart(nx);IM.ok=4;IM.n=6;imEnd();const a=p2St().ep.h1.i;
      const E=p2Eps(P2E[0]),o=E.find(s=>!p2EpDn(P2E[0],s.id)&&s.id!==p2EpNext().sc.id);imStart(o.id);IM.ok=4;IM.n=6;imEnd();IM=null;
      const y=sitLayout('es')[o.id];return {nx,a,b:p2St().ep.h1.i,skip:p2EpNext().sc.id!==o.id,pth:S.pth['es:'+y.L+':s'+o.id]}}""")
    ck("intégration : toute situation de l'histoire jouée (parcours, Discuter, liste) compte pour son épisode et note son étape du parcours (aucun doublon)",r["a"]==3 and r["b"]==4 and r["skip"] and r["pth"]==7,r)
    r=ev("""()=>{FRESH_();S.lvl=2;const so=window.sitOK;window.sitOK=()=>true;p2St().ep={h2:{i:3,d:dayN()-1}};p2Go('ep');const g=P2.g.slice(),t=P2.T.id;P2=null;window.sitOK=so;return {g,t}}""")
    ck("histoire A2 : le rappel demande de raconter au passé (contexte propre à l'épisode)",r["g"]==["past"] and r["t"].startswith("ep:h2:"),r)

    # micro : dictée (reconnaissance vocale simulée) → texte ajouté, production orale ; refus du micro → message, saisie possible ; aucune IA requise
    r=ev("""async()=>{FRESH_();LANG_('es',2);for(let i=0;i<8;i++)S.sr['k'+i]=ENT_(3);const P0=SR.prototype.start,P1=SR.prototype.stop,MP=window.micPre;
      SR.prototype.start=function(){const me=this;setTimeout(()=>{me.onresult&&me.onresult({resultIndex:0,results:[Object.assign([{transcript:'Ayer fui a la playa con mi hermana y comimos paella',confidence:.9}],{isFinal:true,length:1})]});me.onend&&me.onend()},50)};SR.prototype.stop=function(){};
      window.micPre=async()=>"";micPre=window.micPre;p2Go('pp',P2T.find(t=>t.id==='pp_hier'));await p2Rec();await new Promise(r=>setTimeout(r,400));
      const v=document.getElementById('p2t').value,oral=P2.oral;p2Chk();const adK=Object.keys((adpSt().e||{}).eo||{}).length;
      window.micPre=async()=>"not-allowed";micPre=window.micPre;P2.res=null;P2.rec=0;P2.att=0;p2Draw();await p2Rec();const fb=document.getElementById('p2f').innerText;
      const ta=!document.getElementById('p2t').disabled;SR.prototype.start=P0;SR.prototype.stop=P1;window.micPre=MP;micPre=MP;P2=null;
      return {v,oral,adK,fb:fb.length>5,ta,ai:typeof claude==='undefined'}}""")
    ck("micro : dictée ajoutée au texte et comptée comme production orale ; micro refusé → message et saisie au clavier possible ; sans IA",
       "playa" in r["v"] and r["oral"] and r["adK"]>=1 and r["fb"] and r["ta"],r)
    # deux onglets : historiques réunis, histoire au plus loin, preuves « à confirmer » réunies, aucun conflit signalé
    r=ev("""()=>{const A={id:'pp_hier',k:'pp',d:1,s:1},B={id:'mi_fete',k:'mi',d:2,s:1},C={id:'pp_voyage',k:'pp',d:2,s:.5};
      const b={p2:{es:{h:[A],ep:{h1:{i:1,d:5}},ed:5}},PL:{es:{sr:{'la playa':{p:4,tq:[{c:'p:a',d:1}]}}}}},l={p2:{es:{h:[A,B],ep:{h1:{i:2,d:6}},ed:6}},PL:{es:{sr:{'la playa':{p:4,tq:[{c:'p:a',d:1},{c:'p:b',d:2}]}}}}},
        rr={p2:{es:{h:[A,C],ep:{h1:{i:3,d:7}},ed:7}},PL:{es:{sr:{'la playa':{p:4,tq:[{c:'p:a',d:1},{c:'c:cafe',d:2}]}}}}},cf=[];const o=m3(b,l,rr,'',cf);
      return {h:o.p2.es.h.map(x=>x.id).sort(),i:o.p2.es.ep.h1.i,ed:o.p2.es.ed,tq:o.PL.es.sr['la playa'].tq.map(x=>x.c).sort(),cf}}""")
    ck("fusion entre onglets : historiques réunis, histoire et jour au plus loin, preuves « à confirmer » réunies, sans conflit",
       r["h"]==["mi_fete","pp_hier","pp_voyage"] and r["i"]==3 and r["ed"]==7 and r["tq"]==["c:cafe","p:a","p:b"] and r["cf"]==[],r)
    # ---------- F. interface : 5 langues étudiées × 3 langues d'interface, mobile ----------
    bad=[]
    for ui in ["fr","en","de"]:
        ev(f"()=>setUI('{ui}')");pg.wait_for_timeout(700)
        for l in ["es","va","ca","gl","eu"]:
            o=ev("""(l)=>{LANG_(l,3);FRESH_();for(let i=0;i<8;i++)S.sr['k'+i]=ENT_(3);S.mode='im';home();const c=!document.querySelector('.p2c');
              p2Go('mi');const m=document.querySelector('.p2');const mt=m?m.innerText:'';p2Go('pp');const pt=(document.querySelector('.p2')||{}).innerText||'';P2=null;
              return {c:!!c,m:mt.length>40,p:pt.length>40,txt:mt+' '+pt}}""",l)
            fr_left=ui!="fr" and any(w in o["txt"] for w in ["Objectifs (à toi","Réponds en","Environ ","Vérifier"])
            if not(o["c"] and o["m"] and o["p"]) or fr_left:bad.append((ui,l,o["txt"][:160]))
    ck("Discuter allégé (plus de carte « Utiliser ce que tu sais »), mission et « Parle de toi » affichés dans les 5 langues, interface fr/en/de traduite",not bad,bad)
    ev("()=>setUI('fr')");pg.wait_for_timeout(500)
    pg.set_viewport_size({"width":360,"height":640})
    r=ev("""()=>{LANG_('es',2);FRESH_();for(let i=0;i<8;i++)S.sr['k'+i]=ENT_(3);p2Go('mi');const a=document.documentElement.scrollWidth<=window.innerWidth;
      const els=[...document.querySelectorAll('.p2 button,.p2 textarea')].filter(e=>e.offsetParent);const small=els.filter(e=>e.getBoundingClientRect().height<40).map(e=>e.textContent.trim());
      S.mode='cl';home();const b=document.documentElement.scrollWidth<=window.innerWidth;S.mode='im';home();const c=document.documentElement.scrollWidth<=window.innerWidth;P2=null;return {a,b,c,small}}""")
    ck("360 px : aucun défilement horizontal (activité, accueil, Discuter), boutons ≥ 40 px de haut",r["a"] and r["b"] and r["c"] and not r["small"],r)
    pg.set_viewport_size({"width":1280,"height":720})

    # ---------- G. sauvegarde : profil réel rechargé, ancien profil compatible ----------
    PRO=json.dumps({"v":2,"xp":40,"streak":0,"last":"","sc":{"hola":2},"lvl":2,"lang":"es","PL":{},"bd":{},"nt":[],"t":1793000000000,"ob":1,"masSeen":1,"sr":{"hola":{"b":3,"d":1}}})
    c2=b.new_context(service_workers="block");pg=c2.new_page();pg.on("pageerror",lambda e:errs.append(str(e)));ev=pg.evaluate
    pg.goto(BASE+"index.html");pg.wait_for_timeout(1500)
    ev("(P)=>{localStorage.clear();localStorage.setItem('cast_user','moi2');localStorage.setItem('acct:moi2',JSON.stringify({h:'z'}));localStorage.setItem('cast:moi2',P)}",PRO)
    pg.reload();pg.wait_for_timeout(2500);ev(H)
    r=ev("""()=>{const old={p2:S.p2,hola:JSON.stringify(S.sr.hola)};S.mode='im';home();const card=!document.querySelector('.p2c')&&!!document.querySelector('.cvc')&&pathItems().length>0;const cut=mkCUT('hola');
      for(const k of ['la playa','el amigo','v:comer','pero','porque','v:tener'])S.sr[k]=ENT_(4);
      const a=p2An('Ayer comí en la playa con el amigo de mi hermana, pero no tenía hambre.',{g:[],min:7});p2Use(a.keys,{pr:'',fr:'',shown:new Set(),ctx:'p:pp_hier'});
      p2St().h=[{id:'pp_hier',k:'pp',d:dayN(),s:1,n:12,need:7}];p2St().ep={h2:{i:2,d:dayN()}};save();return {old,card,cut}}""")
    ck("ancien profil (sans données de phase 2) : chargé tel quel, Discuter et chemin affichés, état C inchangé",r["old"]["p2"] is None and r["old"]["hola"]=='{"b":3,"d":1}' and r["card"] and r["cut"]=="C",r)
    pg.wait_for_timeout(800);pg.reload();pg.wait_for_timeout(2500)
    r=ev("()=>({h:(S.p2.es||{}).h,ep:(S.p2.es||{}).ep,tq:(S.sr['la playa']||{}).tq,p:(S.sr['la playa']||{}).p,hola:S.sr.hola})")
    ck("sauvegarde et rechargement : historique, histoire et preuves « à confirmer » conservés ; paliers intacts",r["h"] and r["h"][0]["id"]=="pp_hier" and r["ep"]["h2"]["i"]==2 and r["tq"] and r["tq"][0]["c"]=="p:pp_hier" and r["p"]==4,r)
    r=ev("()=>{setLang('ca');const a=JSON.stringify(p2St());setLang('es');return [a,(p2St().h||[]).length]}")
    ck("données de phase 2 séparées par langue étudiée",r[0]=='{"h":[],"ep":{}}' and r[1]==1,r)
    ck("aucune erreur JavaScript",not errs,errs[:3])
    b.close()
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
