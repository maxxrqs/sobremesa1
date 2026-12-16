# « Complète la phrase » (ctxP, 16/12) : l'article repris devant le mot attendu est accepté (« la esquina » pour « en la ___ »,
# « el castellano » pour « Aprendo ___ ») ; un article du mauvais genre, un mauvais mot ou un article devant un verbe restent refusés. 5 langues.
# Usage : python3 tests/rangesrv.py 8774 .  puis  python3 tests/article_trou.py [URL]   (défaut http://localhost:8774/castellano.html)
import sys
from playwright.sync_api import sync_playwright
URL=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8774/castellano.html"
R=[]
def ck(n,c,info=""):
    R.append(bool(c));print(("OK  " if c else "FAIL")+" "+n+("" if c else "  "+str(info)[:900]),flush=True)
JS="""(L)=>{setLang(L);xens();const A=(EV.ART[L==='va'?'ca':L]||'').split(' ').filter(Boolean),OPP=EART[L]||{},G=nxNounG(L);
  const ok=(v,q)=>EV.grade(v,q).s===1,r={n:0,base:[],rep:[],nRep:0,opp:[],nOpp:0,add:[],nAdd:0,addOpp:[],nAddOpp:0,wrong:[],nWrong:0,verb:[],nVerb:0,eu:[]};
  const qs=[];[...ALL,...LP].forEach(w=>{const e=ctxOf(w);if(!e||/^-|suffixe|…|\\.\\.\\./.test(w[0]))return;const p=ctxParts(e.s),g=p[1].replace(/^[¿¡"«(]+|[?!.,;:"»)]+$/g,'');if(g)qs.push({ty:'ctxP',w,p,es:g,lv:2})});
  qs.forEach((q,k)=>{r.n++;const g=q.es,pv=EV.raw(q.p[0]).split(' ').filter(Boolean).pop(),one=EV.raw(g).split(' ').length===1;
    if(!ok(g,q))r.base.push(g);
    if(L==='eu'){if(ok('el '+g,q))r.eu.push(g);return}
    if(A.includes(EV.raw(g).split(' ')[0]))return;
    const o=qs[(k*7+13)%qs.length].es;if(EV.raw(o)!==EV.raw(g)&&!ok(o,q)&&pv&&A.includes(pv)){r.nWrong++;if(ok(pv+' '+o,q))r.wrong.push([q.p[0],pv+' '+o,g])}
    if(pv&&A.includes(pv)&&pv!=='l'){r.nRep++;if(!ok(pv+' '+g,q))r.rep.push(q.p[0]+'|'+g);if(OPP[pv]){r.nOpp++;if(ok(OPP[pv]+' '+g,q))r.opp.push(q.p[0]+'|'+OPP[pv]+' '+g)}}
    else if(one&&(!pv||!A.includes(pv))){const n=EV.fold(EV.raw(g));if(G[n]){const a=GART[L][G[n]==='m'?0:1];r.nAdd++;if(!ok(a+' '+g,q))r.add.push(a+' '+g);r.nAddOpp++;if(ok(EART[L][a]+' '+g,q))r.addOpp.push(EART[L][a]+' '+g)}
      else if(/(ar|er|ir|re|or)$/.test(n)&&!G[n]){r.nVerb++;if(ok(GART[L][0]+' '+g,q))r.verb.push(GART[L][0]+' '+g)}}
  });return r}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)[:200]))
    pg.goto(URL);pg.wait_for_timeout(1500)
    for L in ["es","ca","va","gl","eu"]:
        r=pg.evaluate(JS,L);n=r["n"]
        ck(f"{L} : {n} phrases à trou, mot seul accepté",n>50 and not r["base"],r["base"][:5])
        if L=="eu":
            ck("eu : pas d'article à retirer (« el » + mot refusé)",not r["eu"],r["eu"][:5]);continue
        ck(f"{L} : article du trou repris accepté ({r['nRep']-len(r['rep'])}/{r['nRep']})",r["nRep"]>10 and not r["rep"],r["rep"][:5])
        ck(f"{L} : article de l'autre genre refusé ({len(r['opp'])}/{r['nOpp']} acceptés)",not r["opp"],r["opp"][:5])
        ck(f"{L} : article ajouté qui s'accorde accepté ({r['nAdd']-len(r['add'])}/{r['nAdd']})",not r["add"],r["add"][:5])
        ck(f"{L} : article ajouté de l'autre genre refusé ({len(r['addOpp'])}/{r['nAddOpp']} acceptés)",not r["addOpp"],r["addOpp"][:5])
        ck(f"{L} : article + mauvais mot refusé ({len(r['wrong'])}/{r['nWrong']} acceptés)",not r["wrong"],r["wrong"][:5])
        ck(f"{L} : article devant un verbe refusé ({len(r['verb'])}/{r['nVerb']} acceptés)",not r["verb"],r["verb"][:5])
    r=pg.evaluate("""()=>{setLang('es');const g=(v,p0,es)=>EV.grade(v,{ty:'ctxP',p:[p0,es,'.'],es,lv:2}).s;
      return[g('la esquina','Te espero en la ','esquina'),g('el castillano','Aprendo ','castellano'),g('el castellano','Aprendo ','castellano'),g('la castellano','Aprendo ','castellano'),g('el esquina','Te espero en la ','esquina')]}""")
    ck("cas de Max : « la esquina », « el castillano » (faute de frappe), « el castellano » acceptés ; « la castellano », « el esquina » refusés",r[:3]==[1,1,1] and r[3]<1 and r[4]<1,r)
    ck("aucune erreur JS",not err,err[:3])
    b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
