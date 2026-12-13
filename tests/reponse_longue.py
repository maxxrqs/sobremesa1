# Réponses libres plus longues dans les scènes écrites (13/12) : une bonne réponse avec des ajouts naturels est acceptée,
# une réponse qui nie, contredit ou reprend une mauvaise proposition reste refusée. Toutes les étapes T et W, 5 langues cibles.
# Usage : python3 tests/rangesrv.py 8774 .  puis  python3 tests/reponse_longue.py [URL]   (défaut http://localhost:8774/castellano.html)
import sys,json
from playwright.sync_api import sync_playwright
URL=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8774/castellano.html"
R=[]
def ck(n,c,info=""):
    R.append(bool(c));print(("OK  " if c else "FAIL")+" "+n+("" if c else "  "+str(info)[:900]),flush=True)
JS="""(L)=>{setLang(L);const SUF={es:'Gracias.',ca:'Gràcies.',va:'Gràcies.',gl:'Grazas.',eu:'Eskerrik asko.'}[L],PRE={es:'Pues',ca:'Doncs',va:'Doncs',gl:'Pois',eu:'Beno'}[L],NG=negL(L)[0];
  const sc=immP(L),st=[];sc.forEach(s=>s.st.forEach(x=>{if(x.k==='T'||x.k==='W')st.push(Object.assign({},x,{k:'W',g:x.m,sid:s.id}))}));
  const ok=(v,x)=>sitWOk(v,x),r={n:st.length,exact:0,suf:[],pre:[],mid:[],neg:[],wrong:[],wrongSuf:[],mixW:[],other:[],forme:[],nW:0,nMix:0,nForme:0};
  const has=(a,w)=>EV.raw(a).split(' ').map(EV.fold).includes(EV.fold(w));
  st.forEach((x,k)=>{const m=x.m.trim();if(ok(m,x))r.exact++;
    if(!ok(m+' '+SUF,x))r.suf.push(m);
    if(!ok(PRE+', '+m.charAt(0).toLowerCase()+m.slice(1),x))r.pre.push(m);
    const w=m.split(' ');if(w.length>=3){const mm=[...w.slice(0,-1),L==='eu'?'orain':(L==='es'?'ahora':L==='gl'?'agora':'ara'),w[w.length-1]].join(' ');if(!ok(mm,x))r.mid.push(mm)}
    const ngv=(w=>[w[0],NG,...w.slice(1)].join(' '))(m.split(' '));if(!has(m,NG)&&(ok(ngv+' '+SUF,x)||ok(NG+', '+m.charAt(0).toLowerCase()+m.slice(1),x)&&!negL(L).concat(EV.NGW[L]).includes(EV.fold(EV.raw(m).split(' ')[0]))))r.neg.push(ngv);
    (x.o||[]).forEach(o=>{r.nW++;if(ok(o,x))r.wrong.push(o);if(ok(o+' '+SUF,x))r.wrongSuf.push(o+' '+SUF);
      const dist=EV.raw(o).split(' ').map(EV.fold).filter(t=>t.length>=3&&![m,...x.va].some(a=>has(a,t)));if(dist.length){r.nMix++;if(ok(m+' '+o,x))r.mixW.push(m+' '+o)}});
    const y=st[(k*7+13)%st.length];if(y.sid!==x.sid&&!ok(SUF,x)&&!EV.raw(y.m).includes(EV.raw(m))&&ok(y.m+' '+SUF,x))r.other.push([m,y.m]);
    const kw=(x.kw||[]).find(t=>t.length>=4&&/[oa]$/.test(t)),alt=kw&&kw.slice(0,-1)+(kw.endsWith('o')?'a':'o');if(kw&&L!=='eu'&&EV.voc().A.has(EV.fold(alt))&&new RegExp(kw,'i').test(m)){if(!x.va.concat(m).some(a=>has(a,alt))){r.nForme++;const v=m+' '+SUF+' '+m.replace(new RegExp(kw,'i'),alt);if(ok(v,x))r.forme.push(v)}}
  });return r}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)[:200]))
    pg.goto(URL);pg.wait_for_timeout(1500)
    for L in ["es","ca","va","gl","eu"]:
        r=pg.evaluate(JS,L);n=r["n"]
        ck(f"{L} : {n} étapes écrites, modèle exact accepté partout",n>20 and r["exact"]==n,r["exact"])
        ck(f"{L} : modèle + formule finale accepté ({n-len(r['suf'])}/{n})",len(r["suf"])==0,r["suf"][:5])
        ck(f"{L} : mot d'attaque + modèle accepté ({n-len(r['pre'])}/{n})",len(r["pre"])<=n*0.02,r["pre"][:5])
        ck(f"{L} : un mot intercalé (« maintenant ») accepté ({len(r['mid'])} refus)",len(r["mid"])<=n*0.05,r["mid"][:5])
        ck(f"{L} : négation ajoutée refusée ({len(r['neg'])} acceptées)",len(r["neg"])==0,r["neg"][:5])
        ck(f"{L} : mauvaises propositions refusées, seules ({len(r['wrong'])}/{r['nW']}) et avec un ajout ({len(r['wrongSuf'])})",len(r["wrong"])==0 and len(r["wrongSuf"])==0,r["wrong"][:3]+r["wrongSuf"][:3])
        ck(f"{L} : modèle suivi d'une mauvaise proposition refusé ({len(r['mixW'])}/{r['nMix']} acceptés)",len(r["mixW"])==0,r["mixW"][:5])
        ck(f"{L} : réponse d'une autre scène + ajout refusée ({len(r['other'])} acceptées)",len(r["other"])==0,r["other"][:5])
        ck(f"{L} : mot clé repris à une autre forme (genre) refusé ({len(r['forme'])}/{r['nForme']} acceptés)",len(r["forme"])==0,r["forme"][:5])
    # cas observé le 12/12 dans Chrome
    r=pg.evaluate("""()=>{setLang('es');const s=immP('es').find(s=>s.id==='a2trabajo'),x=Object.assign({},s.st.find(t=>t.k==='T'),{k:'W'});
      return{max:sitWOk('Hola Pablo, soy Max. Soy nuevo en la oficina.',x),yo:sitWOk('Hola Pablo, yo soy Max y soy nuevo aquí.',x),typo:sitWOk('Hola Pablo, soy Max. Soy nuebo en la oficina.',x),
        viejo:sitWOk('Hola Pablo, soy Max. Soy nuevo en la oficina, soy viejo.',x),no:sitWOk('Hola Pablo, soy Max. No soy nuevo en la oficina.',x),eres:sitWOk('Hola Pablo. Eres Max, eres nuevo en la oficina.',x),
        loin:sitWOk('Hola Pablo, hoy hace mucho sol y quiero ir a la playa con mis amigos porque soy Max y soy nuevo.',x)}}""")
    ck("cas du 12/12 : « Hola Pablo, soy Max. Soy nuevo en la oficina. » accepté, avec « yo … aquí » et avec une faute de frappe",r["max"] and r["yo"] and r["typo"],r)
    ck("cas du 12/12 refusés : « … soy viejo », « No soy nuevo … », « Eres Max … »",not r["viejo"] and not r["no"] and not r["eres"],r)
    ck("attendu noyé dans un long hors-sujet refusé",not r["loin"],r)
    # une étape orale (T en mode oral) à laquelle on répond par écrit suit la même règle
    r=pg.evaluate("""()=>{const o={};for(const L of ['es','ca','va','gl','eu']){setLang(L);const st=immP(L).flatMap(s=>s.st).filter(t=>t.k==='T'&&t.m.split(' ').length>=3).map(t=>Object.assign({},t,{k:'O'}));
      const SUF={es:'Gracias.',ca:'Gràcies.',va:'Gràcies.',gl:'Grazas.',eu:'Eskerrik asko.'}[L],N=negL(L)[0];let a=0,n=0,w=0,nw=0;
      st.forEach(x=>{if(sitWOk(x.m+' '+SUF,x))a++;if(![x.m,...x.va].some(a=>EV.raw(a).split(' ').includes(N))&&sitWOk((w=>[w[0],N,...w.slice(1)].join(' '))(x.m.split(' ')),x))n++;(x.o||[]).forEach(y=>{nw++;if(sitWOk(y+' '+SUF,x))w++})});o[L]={total:st.length,a,n,w,nw}}return o}""")
    ck("étape orale écrite : modèle + formule finale accepté, négation ajoutée et mauvaise proposition refusées (5 langues)",all(v["a"]>=v["total"]*0.98 and v["n"]==0 and v["w"]==0 for v in r.values()),r)
    # dans l'écran réel de la scène : saisie dans le champ puis validation (imW), réponse du 12/12 acceptée et affichée comme réussie
    r=pg.evaluate("""()=>{setLang('es');const s0=immP('es').find(s=>s.id==='a2trabajo'),t0=s0.st.find(t=>t.k==='T');
      imStart('a2trabajo');(IM.s.st.find(t=>t.k==='T'&&t.m===t0.m).ks||[]).forEach(k=>{const d=mkDif(k),c=[1,2,3,4].map(P=>P<=2?MKN[d][P]:0);S.sr[k]={b:1,d:dayN()+5,p:2,m:1,c,n:3,k:0,s:dayN()-2};if(d===3)S.sr[k].j=[0,0,0,0]});
      const s=IM.s,k=s.st.findIndex(t=>t.k==='T'&&t.m===t0.m);const out={};
      for(const [n,v] of [['max','Hola Pablo, soy Max. Soy nuevo en la oficina.'],['viejo','Hola Pablo, soy Max. Soy nuevo en la oficina, soy viejo.']]){
        IM.i=k;IM.done=false;imShow();IM.typed=true;imDraw();const e=document.getElementById('ti');if(!e)return{err:'pas de champ',k:IM.cur.k};e.value=v;imW();out[n]=[IM.cur.k,IM.g]}
      return out}""")
    ck("écran de la scène : réponse longue du 12/12 réussie, avec « soy viejo » ratée",r.get("max",[0,0])[1] is True and r.get("viejo",[0,1])[1] is False,r)
    ck("aucune erreur JavaScript",not err,err)
    b.close()
print(f"{sum(R)}/{len(R)}")
sys.exit(0 if all(R) else 1)
