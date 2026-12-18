"""Ateliers complémentaires : 5 langues × 5 niveaux, profils, audio simulé et parcours UI."""
def run_situation(b, base, ck):
    ctx=b.new_context(locale='fr-FR',viewport={'width':360,'height':640},service_workers='block')
    pg=ctx.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
    pg.goto(base+'index.html');pg.wait_for_function("typeof jeMenu==='function' && typeof xcItems==='function'")
    pg.evaluate("()=>{S.ob=0;S.lang='es';S.lvl=3;build();S.je={};S.apx={};S.xc={};axWarm=()=>{};axUnlock=()=>{};}")
    rows=pg.evaluate("""()=>{const out=[];for(const l of Object.keys(LANGS))for(let L=1;L<=5;L++){
      S.lang=l;S.lvl=L;build();const a=lxItems(l,L),b=rfBank(l,L).filter(x=>x.l===L),q=a.flatMap(x=>x.a.map((_,j)=>lxQ(x,j)));
      out.push({l,L,full:a.filter(x=>x.full).length,short:a.filter(x=>!x.full&&x.L===L).length,rf:b.length,ok:q.every(q=>q.o.length>=2&&q.o.includes(q.g)&&new Set(q.o).size===q.o.length)&&b.every(x=>rfMatch(x.s,x)==='same'&&rfMatch(x.m,x)==='known'&&rfMatch('???',x)==='compare')})}return out}""")
    ck('Écoute + reformulation : couverture A1–C1, 5 langues, alternatives distinctes',len(rows)==25 and all(x['full']>=1 and x['short']>=5 and x['rf']>=3 and x['ok'] for x in rows),rows)
    z=pg.evaluate("""async()=>{S.lang='es';S.lvl=2;build();lxMenu();lxStart(0);const a=LX;lxAnswer(0);const lock=a.i===0&&document.querySelector('.lxWorkshop .opt').disabled;
      const oldMan=vxMan,oldGet=axGet,oldV=AX.manv,calls=[];let plan,miss;
      try{vxMan=async()=>({es:[{id:'one'},{id:'two'}]});axGet=async(l,t,v)=>{calls.push(v);return {b:{duration:1}}};plan=await lxPlan(a);axGet=async()=>null;miss=await lxPlan(a)}finally{vxMan=oldMan;axGet=oldGet;AX.manv=oldV}
      a.heard=true;lxDraw();while(a.i<a.questions.length){const q=a.questions[a.i];lxAnswer(q.o.indexOf(q.g))}
      const done=a.answers.every(Boolean)&&a.answers.length===3&&S.apx.es.listen===dayN();lxMenu();lxStart(0);lxReveal();lxAnswer(0);
      return {lock,done,miss:miss===null,voices:plan.nv,alternating:calls.length===8&&calls.every((v,i)=>v===calls[i%2]),noGrade:LX.answers.length===0,progressive:[1,2,3,4,5].every(n=>n===1||lxNoiseGain(n)>lxNoiseGain(n-1)),overflow:document.documentElement.scrollWidth>innerWidth+1}}""")
    ck('Écoute : deux voix alternées, verrou avant audio, manque non noté, transcription et mobile',z=={'lock':True,'done':True,'miss':True,'voices':2,'alternating':True,'noGrade':True,'progressive':True,'overflow':False},z)
    z=pg.evaluate("""()=>{S.lang='es';S.lvl=2;build();R={mode:'lesson'};const q={ty:'type',key:'café',fr:'café',es:'café'};jeObserve(q,0,'xxx','café',null);const once=jeDue().length;jeObserve(q,0,'xxx','café',null);const e=jeDue()[0].e,d=dayN();const repeats=e.n===2&&e.items.length===1;
      jeMenu();jeStart(0);document.getElementById('jein').value='café';jeAnswer();jeNext();const done=JE.pass&&e.due===d+1&&e.wins===1;jeResult(e,true,d);const same=e.wins===1;jeResult(e,true,d+1);const next=e.wins===2&&e.due===d+4;jeResult(e,false,d+4);const reset=e.wins===0&&e.due===d+4;
      S.lang='ca';const isolated=jeDue().length===0;S.lang='es';const persisted=JSON.parse(JSON.stringify(S.je)).es['n:café:ee'].n===2;
      return {once,repeats,done,same,next,reset,isolated,persisted}}""")
    ck('Journal : récurrence, rappel écrit, échéances espacées, isolation et persistance JSON',z=={'once':0,'repeats':True,'done':True,'same':True,'next':True,'reset':True,'isolated':True,'persisted':True},z)
    z=pg.evaluate("""()=>{S.lang='es';S.lvl=3;build();rfStart();let r=RF,x=r.a[r.i];document.getElementById('rfin').value=x.s;rfCheck();const copy=r.result==='same'&&r.known===0;rfNext(false);x=r.a[r.i];document.getElementById('rfin').value=x.m;rfCheck();const ref=r.known===1;rfNext(false);document.getElementById('rfin').value='???';rfCheck();const unknown=r.result==='compare'&&r.known===1;rfNext(false);while(r.i<r.a.length){rfSkip();rfNext(false)}return {copy,ref,unknown,done:S.apx.es.reform===dayN(),own:r.own,overflow:document.documentElement.scrollWidth>innerWidth+1}}""")
    ck('Reformulation : copie non validée, référence reconnue, libre non noté, mobile',z=={'copy':True,'ref':True,'unknown':True,'done':True,'own':0,'overflow':False},z)
    ck('Ateliers complémentaires sans exception JavaScript',not err,err)
    ctx.close()
