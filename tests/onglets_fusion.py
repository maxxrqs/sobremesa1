# B1 : plusieurs onglets sur le même profil — aucune progression perdue ni écrasée (fusion des modifications concurrentes).
# Chaque scénario ouvre deux onglets A et B sur le même profil, provoque des modifications concurrentes, puis vérifie
# que le profil enregistré ET les deux onglets contiennent toutes les modifications (mots, XP, langues), sans mélange entre langues.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/onglets_fusion.py [URL]   (URL par défaut http://localhost:8772/)
import sys,json
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8772/"
R=[]
def ck(n,c,info=""):
    R.append(bool(c));print(("OK  " if c else "FAIL")+" "+n+("" if c else "  "+str(info)[:900]),flush=True)
U="moi1";K="cast:"+U
def prof(w=True,**k):
    o=dict({"v":2,"xp":40,"streak":0,"last":"","sc":{"hola":2},"lvl":1,"lang":"es","PL":{},"bd":{},"nt":[],"t":1793000000000,"ob":1,"masSeen":1},**k)
    if w:o["_w"]={"i":"racine0","h":[]}
    return json.dumps(o)
# __freeze : l'onglet ne reçoit plus les événements « storage » (onglet en arrière-plan suspendu, ou propagation entre processus pas encore arrivée)
# __stale : lecture périmée du profil (l'écriture de l'autre onglet n'est pas encore visible : écritures quasi simultanées)
INIT="""(()=>{const ae=window.addEventListener.bind(window);window.addEventListener=function(t,f,o){if(t==='storage'){return ae(t,e=>{if(!window.__freeze)f(e)},o)}return ae(t,f,o)};
  const g=Storage.prototype.getItem;
  Storage.prototype.getItem=function(k){k=String(k);if(window.__stale&&k===window.__stale.k)return window.__stale.v;return g.call(this,k)}})()"""
DISK=f"()=>JSON.parse(localStorage.getItem('{K}'))"
COPIES=f"()=>Object.keys(localStorage).filter(k=>k.startsWith('{K}:brut:')).map(k=>JSON.parse(localStorage.getItem(k)))"
ETAT="()=>({xp:S.xp,lang:S.lang,sc:Object.keys(S.sc||{}).sort(),PL:JSON.parse(JSON.stringify(S.PL||{})),theme:S.theme,streak:S.streak,ban:(document.getElementById('stb')||{dataset:{}}).dataset.k||null,ste:STE.profil})"
REVEIL="()=>{window.__freeze=0;document.dispatchEvent(new Event('visibilitychange'))}"
def langs(o):
    """mots et XP par langue d'un profil (langue active au premier niveau, autres dans PL)"""
    r={l:{"sc":set((v or {}).get("sc",{}) or {}),"xp":(v or {}).get("xp",0)} for l,v in (o.get("PL") or {}).items()}
    r[o["lang"]]={"sc":set(o.get("sc") or {}),"xp":o.get("xp",0)};return r
with sync_playwright() as p:
    b=p.chromium.launch()
    def deux(P=None):
        ctx=b.new_context(locale="fr-FR");err=[]
        ctx.add_init_script(INIT)
        a=ctx.new_page();a.on("pageerror",lambda e:err.append("A:"+str(e)[:150]))
        a.goto(BASE+"index.html");a.wait_for_timeout(700)
        a.evaluate("(P)=>{localStorage.clear();localStorage.setItem('cast_user','moi1');localStorage.setItem('acct:moi1','{\"h\":\"z\"}');localStorage.setItem('cast:moi1',P)}",P or prof())
        a.reload();a.wait_for_timeout(2200)
        bb=ctx.new_page();bb.on("pageerror",lambda e:err.append("B:"+str(e)[:150]));bb.goto(BASE+"index.html");bb.wait_for_timeout(2200)
        return ctx,a,bb,err
    pause=lambda pg,ms=400:pg.wait_for_timeout(ms)
    def fin(a,bb):
        for pg in (a,bb):pg.evaluate(REVEIL)
        pause(a,700);return a.evaluate(DISK),a.evaluate(ETAT),bb.evaluate(ETAT)
    # ======== 1. modifications alternées, B en arrière-plan (ne voit pas les écritures de A avant d'écrire)
    for leg in (False,True):
        ctx,a,bb,err=deux(prof(w=not leg))
        bb.evaluate("()=>{window.__freeze=1}")
        a.evaluate("()=>{S.sc.a1=1;S.xp+=10;save()}")
        bb.evaluate("()=>{S.sc.b1=1;S.xp+=20;save()}")
        a.evaluate("()=>{window.__freeze=1;S.sc.a2=1;S.xp+=5;save()}")
        bb.evaluate("()=>{S.sc.b2=1;S.xp+=1;save()}")
        d,ea,eb=fin(a,bb)
        tous={"hola","a1","a2","b1","b2"}
        ck(f"alternées A,B,A,B sans voir l'autre onglet{' (profil ancien sans filiation)' if leg else ''} : profil = 5 mots et 40+10+20+5+1 = 76 XP",
           tous<=set(d["sc"]) and d["xp"]==76 and not err,{"sc":sorted(d["sc"]),"xp":d["xp"],"err":err})
        ck(f"… les deux onglets affichent la même progression complète{' (profil ancien)' if leg else ''}",
           ea["xp"]==eb["xp"]==76 and tous<=set(ea["sc"]) and tous<=set(eb["sc"]),{"ea":ea,"eb":eb})
        ctx.close()
    # ======== 2. sauvegardes quasi simultanées (B lit encore l'ancienne version au moment d'écrire)
    ctx,a,bb,err=deux()
    old=bb.evaluate(f"()=>localStorage.getItem('{K}')")
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{S.xp+=110;S.sc.alfa=3;save()}")
    bb.evaluate("async(o)=>{window.__stale={k:'cast:moi1',v:o};S.streak=5;S.sc.beta=3;S.xp+=3;await save();window.__stale=null}",old)
    pause(a,700);d,ea,eb=fin(a,bb)
    ck("quasi simultanées (l'écriture de B recouvre celle de A) : profil = « alfa » + « beta », 153 XP, série 5",
       {"alfa","beta"}<=set(d["sc"]) and d["xp"]==153 and d["streak"]==5 and not err,{"sc":sorted(d["sc"]),"xp":d["xp"],"streak":d.get("streak"),"err":err})
    ck("… les deux onglets identiques au profil",ea["xp"]==eb["xp"]==153 and {"alfa","beta"}<=set(ea["sc"]) and {"alfa","beta"}<=set(eb["sc"]),{"ea":ea,"eb":eb})
    ctx.close()
    # ======== 3. changement de langue dans A pendant que B continue en castillan
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{setLang('ca');S.sc.bon_dia=1;S.xp+=10;save()}")
    bb.evaluate("()=>{S.sc.gracias=1;S.xp+=7;save()}")
    d,ea,eb=fin(a,bb);L=langs(d)
    ck("changement de langue concurrent : castillan = « hola » + « gracias » et 47 XP ; catalan = « bon_dia » et 10 XP",
       "es" in L and "ca" in L and {"hola","gracias"}<=L["es"]["sc"] and L["es"]["xp"]==47 and "bon_dia" in L["ca"]["sc"] and L["ca"]["xp"]==10 and not err,{"L":{k:{"sc":sorted(v["sc"]),"xp":v["xp"]} for k,v in L.items()},"err":err})
    ck("… aucun mot mélangé entre les langues",("es" in L and "ca" in L) and "bon_dia" not in L["es"]["sc"] and "gracias" not in L["ca"]["sc"],{k:sorted(v["sc"]) for k,v in L.items()})
    ck("… la langue choisie en dernier (catalan, dans A) est gardée, et les deux onglets sont d'accord",d["lang"]=="ca" and ea["lang"]==eb["lang"]=="ca" and ea["xp"]==eb["xp"]==10,{"d":d["lang"],"ea":ea,"eb":eb})
    ctx.close()
    # ======== 4. les deux onglets changent de langue
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{setLang('gl');S.sc.ola=1;S.xp+=4;save()}")
    bb.evaluate("()=>{setLang('eu');S.sc.kaixo=1;S.xp+=6;save()}")
    d,ea,eb=fin(a,bb);L=langs(d)
    ck("deux changements de langue concurrents : galicien (« ola », 4 XP), basque (« kaixo », 6 XP), castillan intact (« hola », 40 XP)",
       all(x in L for x in ("es","gl","eu")) and L["gl"]["sc"]=={"ola"} and L["gl"]["xp"]==4 and L["eu"]["sc"]=={"kaixo"} and L["eu"]["xp"]==6 and L["es"]["sc"]=={"hola"} and L["es"]["xp"]==40 and not err,
       {"L":{k:{"sc":sorted(v["sc"]),"xp":v["xp"]} for k,v in L.items()},"err":err})
    ctx.close()
    # ======== 5. fermeture puis rechargement
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{S.sc.cerrar=1;S.xp+=9;save()}");a.close()
    bb.evaluate("()=>{S.sc.seguir=1;S.xp+=2;save()}");bb.reload();bb.wait_for_timeout(2200)
    d=bb.evaluate(DISK);eb=bb.evaluate(ETAT)
    ck("A modifie puis se ferme, B (pas encore informé) enregistre puis se recharge : « cerrar » et « seguir », 51 XP",
       {"cerrar","seguir"}<=set(d["sc"]) and d["xp"]==51 and eb["xp"]==51 and {"cerrar","seguir"}<=set(eb["sc"]) and not err,{"d":sorted(d["sc"]),"xp":d["xp"],"eb":eb,"err":err})
    ctx.close()
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{S.sc.antes=1;S.xp+=3;save()}");a.reload();a.wait_for_timeout(2200)
    bb.evaluate("()=>{S.sc.durante=1;S.xp+=4;save()}");pause(a,700)
    a.evaluate("()=>{S.sc.despues=1;S.xp+=5;save()}");d,ea,eb=fin(a,bb)
    ck("A se recharge pendant que B enregistre sans l'avoir vu : les trois modifications restent (« antes », « durante », « despues », 52 XP)",
       {"antes","durante","despues"}<=set(d["sc"]) and d["xp"]==52 and ea["xp"]==eb["xp"]==52 and not err,{"d":sorted(d["sc"]),"xp":d["xp"],"ea":ea["xp"],"eb":eb["xp"],"err":err})
    ctx.close()
    # ======== 6. même réglage modifié différemment dans les deux onglets : le dernier enregistré l'emporte, l'autre version est gardée en copie
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{S.theme='nuit';S.sc.uno=1;save()}")
    bb.evaluate("()=>{S.theme='sol';S.sc.dos=1;save()}")
    d,ea,eb=fin(a,bb);cp=a.evaluate(COPIES)
    ck("réglage modifié des deux côtés : réglage de B (dernier enregistré), mots des deux onglets, version de A conservée en copie",
       d["theme"]=="sol" and {"uno","dos"}<=set(d["sc"]) and any(c.get("theme")=="nuit" for c in cp) and ea["theme"]==eb["theme"]=="sol" and not err,{"d":(d["theme"],sorted(d["sc"])),"copies":[c.get("theme") for c in cp],"err":err})
    ctx.close()
    # ======== 6 bis. journaux : aucune copie superflue après une fusion (contrôle des journaux par l'autre onglet, après 1,5 s)
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1}")
    a.evaluate("()=>{S.sc.j1=1;S.xp+=1;save()}");bb.evaluate("()=>{S.sc.j2=1;S.xp+=1;save()}")
    d,ea,eb=fin(a,bb);pause(a,2500);cp=a.evaluate(COPIES);d=a.evaluate(DISK)
    ck("après fusion, 2,5 s plus tard : aucune copie créée par le contrôle des journaux, aucun bandeau, profil complet (« j1 », « j2 », 42 XP)",
       cp==[] and {"j1","j2"}<=set(d["sc"]) and d["xp"]==42 and a.evaluate(ETAT)["ban"] is None and bb.evaluate(ETAT)["ban"] is None and not err,{"copies":len(cp),"d":(sorted(d["sc"]),d["xp"]),"err":err})
    ctx.close()
    # ======== 6 ter. onglet qui disparaît entre son conflit d'écriture et la fusion : sa modification reste (journal → copie ou profil)
    ctx,a,bb,err=deux()
    bb.evaluate("()=>{window.__freeze=1;window.pSyncRun=()=>new Promise(()=>{})}")
    a.evaluate("()=>{S.sc.vivo=1;save()}");bb.evaluate("()=>{S.sc.muerto=1;save()}");pause(bb,200)
    j=a.evaluate(f"()=>Object.keys(localStorage).filter(k=>k.startsWith('{K}:jrnl:')).map(k=>JSON.parse(localStorage.getItem(k))).filter(o=>o.sc&&o.sc.muerto).length")
    bb.close();pause(a,2500)
    c=ctx.new_page();c.goto(BASE+"index.html");c.wait_for_timeout(2500)
    d=c.evaluate(DISK);cp=c.evaluate(COPIES)
    ck("onglet B fermé après son conflit, avant la fusion : sa version était dans son journal, puis retrouvée (profil ou copie) ; « vivo » de A dans le profil",
       j>=1 and "vivo" in d["sc"] and ("muerto" in d["sc"] or any("muerto" in (x.get("sc") or {}) for x in cp)) and not err,{"journal":j,"d":sorted(d["sc"]),"copies":[sorted((x.get("sc") or {})) for x in cp],"err":err})
    ctx.close()
    b.close()
# ======== 7. rafales réelles : deux onglets enregistrent 50 fois chacun en même temps (deux processus), moteurs localStorage et IndexedDB
import asyncio,threading
async def rafale(moteur,n=50):
    from playwright.async_api import async_playwright
    async with async_playwright() as ap:
        b=await ap.chromium.launch();c=await b.new_context()
        if moteur=="idb":await c.add_init_script("window.SOB_MOTEUR='idb'")
        x=await c.new_page();await x.goto(BASE+"index.html");await x.wait_for_timeout(1500)
        await x.evaluate("async(P)=>{localStorage.clear();await SB.ecrireBrut('acct:moi1','{\"h\":\"z\"}');await SB.ecrireBrut('cast:moi1',P);localStorage.setItem('cast_user','moi1')}",prof())
        await x.reload();await x.wait_for_timeout(2500);y=await c.new_page();await y.goto(BASE+"index.html");await y.wait_for_timeout(2500)
        T=await x.evaluate("()=>Date.now()+700")
        JS="""async([t,n,T])=>{while(Date.now()<T){}for(let i=0;i<n;i++){S.sc[t+i]=1;S.xp+=1;save();await new Promise(r=>setTimeout(r,Math.random()*3))}await SBQ}"""
        await asyncio.gather(x.evaluate(JS,["a",n,T]),y.evaluate(JS,["b",n,T]))
        await x.wait_for_timeout(1500)
        for pg in (x,y):await pg.evaluate("()=>pSync(0)")
        await x.wait_for_timeout(800)
        st=await x.evaluate("async()=>({main:await SB.lire('cast:moi1'),cp:(await SB.cles('cast:moi1:brut:')).length,ex:S.xp,ey:0})")
        st["ey"]=await y.evaluate("()=>S.xp")
        await b.close()
    d=json.loads(st["main"]);return d,st
def fil(coro):
    r=[];t=threading.Thread(target=lambda:r.append(asyncio.run(coro)));t.start();t.join();return r[0]
for moteur in ("localStorage","idb"):
    for essai in range(3):
        d,st=fil(rafale(moteur));manq=sorted({f"{t}{i}" for t in "ab" for i in range(50)}-set(d["sc"]))
        ck(f"rafale réelle ({moteur}, essai {essai+1}) : 2 onglets × 50 enregistrements simultanés → 100 mots et 40 + 100 XP sur le profil, aucune copie, onglets à jour",
           not manq and d["xp"]==140 and st["cp"]==0 and st["ex"]==st["ey"]==140,{"manquants":manq[:10],"xp":d["xp"],"copies":st["cp"],"onglets":(st["ex"],st["ey"])})
print(f"\n{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
