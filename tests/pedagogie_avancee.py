"""Contrôles des quatre améliorations pédagogiques en contexte mobile.
Aucun appel à l'IA et aucun accès réel au micro.
"""
def run_avancee(b, base, ck):
    ctx=b.new_context(locale="fr-FR",viewport={"width":360,"height":640},service_workers="block")
    pg=ctx.new_page();err=[]
    pg.on("pageerror",lambda e:err.append(str(e)))
    pg.goto(base+"index.html")
    pg.wait_for_function("typeof brStart==='function' && typeof axLab==='function'")
    pg.evaluate("""()=>{S.ob=0;S.lang='es';S.lvl=3;build();S.sr={};FX.play=()=>{};FX.confetti=()=>{};aud=()=>{};axPre=()=>{};axUnlock=()=>{};}""")
    z=pg.evaluate("""()=>{const t=dayN(),mk=()=>({b:5,p:5,m:1.3,ri:35,d:t,s:t-35}),
      a=mk(),c=mk(),f=mk(),e=mk();
      const p={ok:true,half:false,due:true,nw:false,a:4,el:35,oldI:35};
      mkSchedule(a,1,t,p);mkSchedule(c,1,t,{...p,a:1});mkSchedule(f,1,t,{...p,ok:false,half:true});mkSchedule(e,1,t,{...p,due:false});
      return {a:a.ri,c:c.ri,f:f.d-t,e:e.ri,cap:mkInterval({ri:300},1)}}""")
    ck("Mémoire longue : rappel autonome, reconnaissance, hésitation, même jour, plafond",z["a"]>35 and z["a"]>z["c"] and z["f"]==1 and z["e"]==35 and z["cap"]==120,z)
    z=pg.evaluate("""()=>{const ans=[];
      for(const l of Object.keys(LANGS))for(let L=1;L<=5;L++){S.lang=l;S.lvl=L;build();
        for(const cap of [0,1]){const qs=ptList(L,cap),ks={};for(const q of qs){const k=TYK[q.ty];ks[k]=(ks[k]||0)+1}
          ans.push({l,L,cap,ks,ok:['ce','co','ee'].every(k=>ks[k]>=2),oral:qs.filter(q=>q.ptVoice).length})}}
      return ans}""")
    ck("Tests A1–C1 : preuve CE/CO/EE, 5 langues, placement et passage",len(z)==50 and all(q["ok"] and q["oral"]<=2 for q in z),[q for q in z if not q["ok"]])
    z=pg.evaluate("""()=>{const old=tend,r=[];
      tend=()=>{};try{for(const [sc,k] of [[.7,{ce:{n:2,c:2},co:{n:2,c:2},ee:{n:2,c:2}}],[.9,{ce:{n:2,c:2},co:{n:2,c:0},ee:{n:2,c:2}}],[.95,{ce:{n:2,c:2},co:{n:1,c:1},ee:{n:2,c:2}}],[.9,{ce:{n:2,c:2},co:{n:2,c:2},ee:{n:2,c:2},eo:{n:2,c:0}}]]){T={cap:1,l:2,list:Array(10),skip:0,p:sc*100,m:100,pass:0,k,res:{}};tstage();r.push(T.pass)}}finally{tend=old}
      return r}""")
    ck("Passage : 70 %, chaque compétence attestée, preuve orale faible non masquée",z==[2,0,0,0],z)
    z=pg.evaluate("""()=>{const result=[];for(const l of Object.keys(BRANCH)){S.lang=l;S.lvl=2;build();
      for(const id of ['resto','viaje'])for(let i=0;i<3;i++){brStart(id);const d=CV.branch.d;
        brSend(d[1]);const open=CV.branch.at===1;
        brSend('???');const clar=CV.branch.at===1&&CV.branch.tries===1;
        brSend(d[3+i]);result.push({l,id,i,open,clar,fin:CV.branch.at===2&&CV.msgs.at(-1).t===d[6+i],overflow:document.documentElement.scrollWidth>innerWidth+1});}}
      return result}""")
    ck("Immersions : 30 dénouements saisis librement, clarification et mobile",len(z)==30 and all(q["open"] and q["clar"] and q["fin"] and not q["overflow"] for q in z),[q for q in z if not(q["open"] and q["clar"] and q["fin"] and not q["overflow"])])
    pg.evaluate("""()=>{CV=null;S.lang='es';S.lvl=1;build();axLab()}""")
    z=pg.evaluate("""()=>{const a=LAB.i;axLabRate(.8);const speed=axRate();const prev=axVaried();axLabVar();const varOK=axVaried()!==prev;axLabNext();const next=LAB.i!==a;axLabStop();return {speed,varOK,next,stopped:LAB===null}}""")
    ck("Atelier oral : contrôle vitesse, variété, phrase suivante, abandon",z=={"speed":.8,"varOK":True,"next":True,"stopped":True},z)
    ck("Améliorations pédagogiques sans exception JavaScript",not err,err)
    ctx.close()
