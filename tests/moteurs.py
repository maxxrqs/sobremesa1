# Parcours essentiels sur les trois moteurs de Playwright : Chromium, Firefox (Gecko) et WebKit.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/moteurs.py [--moteur chromium|firefox|webkit] [URL]
#   (URL par défaut http://127.0.0.1:8772/ ; sans --moteur : chromium). Lancé pour les trois moteurs par .github/workflows/navigateurs.yml.
# Le parcours passe par l'interface réelle (clics, saisie) : création de compte, test de départ, barre de navigation, leçon de 10 questions
# (saisie et choix multiple, bonnes et mauvaises réponses, bouton « Continuer »), étape validée, XP, rechargement, déconnexion et reconnexion,
# audio (clip enregistré décodé par Web Audio, après un vrai clic), tailles d'écran, service worker, hors ligne, manifeste.
# Trois issues par contrôle : OK, FAIL, et « NON TESTÉ » quand le moteur ou l'environnement ne permet pas le contrôle (motif affiché).
# Limites : WebKit de Playwright (Linux) n'est PAS Safari (pas d'iOS, pas de WebKit d'Apple, pas d'installation sur l'écran d'accueil) ;
# Gecko de Playwright est un Firefox modifié ; aucun vrai micro ni haut-parleur ; aucun vrai téléphone.
import sys,os,json,socket,subprocess,time
from playwright.sync_api import sync_playwright
args=[a for a in sys.argv[1:]]
MOT="chromium"
if "--moteur" in args:i=args.index("--moteur");MOT=args[i+1];del args[i:i+2]
BASE=args[0] if args else "http://127.0.0.1:8772/"
GH=os.environ.get("GITHUB_ACTIONS")=="true"
gx=lambda t:str(t).replace("%","%25").replace("\r","").replace("\n","%0A")   # annotations GitHub : une ligne
R=[]
def ck(n,c,i=""):
    R.append(("OK" if c else "FAIL",n));print(f"{'OK  ' if c else 'FAIL'} [{MOT}] {n}"+("" if c else "  "+str(i)[:500]),flush=True)
    if GH and not c:print(f"::error title=moteurs {MOT}::{gx(n)} — {gx(str(i)[:300])}",flush=True)
def nt(n,why):
    R.append(("NT",n));print(f"NON TESTÉ [{MOT}] {n} — {why}",flush=True)
T=30000
with sync_playwright() as p:
    bt=getattr(p,MOT)
    b=bt.launch(**({"args":["--autoplay-policy=no-user-gesture-required"]} if MOT=="chromium" else {}))
    MOB=MOT!="firefox"   # is_mobile / has_touch : non pris en charge par Firefox dans Playwright
    ck("version du moteur",True);print("    ",MOT,b.version,flush=True)
    # ---------- 1. chargement de la version publiée (index.html) et de la page source (castellano.html, artefact)
    for f in ("index.html","castellano.html"):
        c=b.new_context(locale="fr-FR",service_workers="block");pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]))
        pg.goto(BASE+f)
        try:pg.wait_for_function("()=>typeof S==='object'&&typeof SCR!=='undefined'&&document.getElementById('app').innerText.includes('Commencer')",timeout=T);okc=True
        except Exception as e:okc=False
        ck(f"chargement de {f} : accueil affiché, aucune erreur JavaScript",okc and not er,er[:3]);c.close()
    # ---------- 2. parcours d'un nouvel utilisateur
    c=b.new_context(locale="fr-FR",viewport={"width":390,"height":844},**({"is_mobile":True,"has_touch":True} if MOB else {}))
    pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]));ev=pg.evaluate
    pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof S==='object'&&document.getElementById('app').innerText.includes('Commencer')",timeout=T)
    pg.get_by_text("Commencer",exact=True).click();pg.wait_for_selector("#u");pg.fill("#u","moteur1");pg.fill("#p","motdepasse1");pg.click("#go")
    try:pg.wait_for_function("()=>U==='moteur1'",timeout=T);ok=True
    except Exception:ok=False
    st=ev("()=>({U,acct:JSON.parse(localStorage.getItem('acct:moteur1')||'null'),prof:!!localStorage.getItem('cast:moteur1')})")
    ck("création de compte (formulaire, mot de passe haché par crypto.subtle) : connecté, compte et profil enregistrés",ok and st["acct"] and st["acct"].get("h") and st["prof"],st)
    # premier lancement : compagnon (Geco déjà choisi) → langue (castillan déjà choisi) → niveau « Je débute » → objectif → conseils
    for sel in ("btn:Continuer","btn:Continuer","card:0","btn:Continuer","card:1","btn:C'est parti !","btn:Continuer"):
        k,v=sel.split(":",1)
        if k=="card":pg.locator(".obc button").nth(int(v)).click()
        else:pg.get_by_role("button",name=v,exact=True).first.click()
        pg.wait_for_timeout(400)
    try:pg.wait_for_selector(".bnav button",timeout=T);ok=True
    except Exception:ok=False
    ck("premier lancement (compagnon, langue, « Je débute », objectif, conseils) : accueil avec barre de navigation, niveau 1, objectif 400 XP",ok and ev("S.lvl")==1 and ev("S.goal")==400,ev("document.body.innerText.slice(0,200)"))
    try:pg.wait_for_selector("#tour .tsk",timeout=5000);tour=True
    except Exception:tour=False
    if tour:pg.click("#tour .tsk");pg.wait_for_selector("#tour",state="detached",timeout=T)
    ck("petit tour de l'appli proposé au premier départ, fermé par « Passer le tour »",tour and not ev("!!document.getElementById('tour')"))
    # navigation : chaque bouton de la barre du bas, puis retour à « Apprendre »
    nav=ev("[...document.querySelectorAll('.bnav button')].map(b=>b.innerText.trim())");vu={}
    for i,lab in enumerate(nav+[nav[0]] if nav else []):
        before=ev("document.getElementById('app').innerHTML.length+'|'+SCR")
        pg.locator(".bnav button").nth(i%len(nav)).click();pg.wait_for_timeout(500)
        vu[lab+("" if i<len(nav) else " (retour)")]=ev("()=>({on:(document.querySelector('.bnav button.on')||{}).innerText.trim(),n:document.getElementById('app').innerText.length,t:document.getElementById('app').innerText.split('Profil').slice(1).join('Profil').trim().slice(0,80)})")
    ck(f"navigation : les {len(nav)} boutons de la barre du bas ouvrent leur écran (bouton actif, contenu affiché), sans erreur",
       len(nav)==4 and all(v["n"]>40 and k.startswith(v["on"]) for k,v in vu.items()) and len({v["t"] for v in vu.values()})==4 and not er,{"vu":vu,"err":er[:3]})
    # ---------- 3. exercice, correction, progression (leçon v0.0 lancée par « C'est parti ! »)
    pg.get_by_role("button",name="C'est parti !",exact=True).first.click()
    # écran de présentation de l'étape : il reste affiché jusqu'au geste de l'apprenant (bouton « C'est parti ! » du dialogue)
    ov=pg.locator(".smEn .smGo");pg.wait_for_timeout(3000);n_ov=ov.count()
    if n_ov:ov.click();pg.wait_for_selector(".smEn",state="detached",timeout=T)
    ck("présentation de l'étape : toujours affichée après 3 s, fermée par son bouton « C'est parti ! »",n_ov==1 and pg.locator(".smEn").count()==0,n_ov)
    # étape de découverte (4 éléments à écouter) puis « C'est parti » pour l'entraînement
    pg.get_by_role("button",name="C'est parti",exact=True).first.click()
    pg.wait_for_function("()=>R&&R.q&&!ADVB",timeout=T)
    pid=ev("R.pid")
    # 3a. première question telle que l'appli la pose : on y répond par l'interface (choix multiple ou saisie) si c'est possible
    q0=ev("()=>({ty:R.q.ty,o:!!R.q.o,ti:!!document.getElementById('ti')})")
    # questions du test : mots neufs, pour un XP prévisible (10 par bonne réponse) ; choix multiple réel via mkQ
    QN="""(kind)=>{const used=window.__used||(window.__used=new Set()),neuf=w=>/^[a-zñ]{4,}$/.test(w)&&!(S.sc||{})[w]&&!(S.sr||{})[w]&&!used.has(w);
      if(kind==='Q'){let q=null;for(let i=0;i<20&&!(q&&q.o&&q.g);i++)q=mkQ('es2fr',0);R.q=q;R.done=false;draw();return {o:q.o.indexOf(q.g)}}
      const es=ALL.map(w=>w[0]).find(neuf);used.add(es);R.q={ty:'type',fr:'x',es,say:es,key:es,sol:es,acc:[es]};R.done=false;draw();return {es}}"""
    pat="TQTTQTTWTT"   # T saisie juste, Q choix multiple juste, W saisie fausse : 9/10 → étape validée (seuil 7)
    rep=[];bad=[]
    for n,k in enumerate(pat):
        pg.wait_for_function("()=>!ADVB&&R.n==="+str(n)+"&&!R.done",timeout=T)
        q=ev("("+QN+")("+json.dumps("Q" if k=="Q" else "T")+")")
        if k=="Q":
            pg.locator(".opt").nth(q["o"]).click()
        else:
            pg.fill("#ti",q["es"] if k=="T" else "zzzz");pg.click("#chk")
        pg.wait_for_function("()=>R.done&&!!document.querySelector('#fb .fb')",timeout=T)
        cls=ev("document.querySelector('#fb .fb').className");rep.append((k,cls))
        if (k=="W")!=("ko" in cls.split()):bad.append((n,k,cls))
        cont=pg.locator("#fb .btn")
        if cont.count() and cont.first.is_visible():cont.first.click()   # Continuer (mauvaise réponse, ou bonne si pas d'avance automatique)
    ck("Séries et transitions : pas de célébration bloquante ni de carte clonée résiduelle",ev("()=>!document.querySelector('#smParty:not([hidden]),.smCl')&&!document.querySelector('#app').inert"))
    ck("exercice : saisie et choix multiple par l'interface, correction juste/fausse affichée (boîte ok / ko)",not bad,{"bad":bad,"rep":rep})
    try:pg.wait_for_selector(".end",timeout=T);fin=True
    except Exception:fin=False
    pg.wait_for_function("()=>{const e=document.querySelector('.end');return !e||[...e.querySelectorAll('.cu')].every(c=>c.textContent===sf(Math.round((+c.dataset.to||0)*10)/10))}",timeout=T)
    r=ev("(pid)=>({ok:R.ok,xp:S.xp,pth:(S.pth||{})[pthK(pid)]||0,txt:(document.querySelector('.end')||{}).innerText||''})",pid)
    ck("progression : écran de fin 9/10, étape validée, XP du profil augmenté",fin and r["ok"]==9 and r["pth"]>=7 and r["xp"]>0 and "validée" in r["txt"],r)
    xp0,pth0=r["xp"],r["pth"]
    # ---------- 4. sauvegarde : rechargement, puis déconnexion et reconnexion par le formulaire
    pg.wait_for_timeout(800);pg.reload();pg.wait_for_function("()=>typeof S==='object'&&typeof U!=='undefined'",timeout=T);pg.wait_for_timeout(1000)
    s=ev("(pid)=>({U,xp:S.xp,pth:(S.pth||{})[pthK(pid)]||0,lvl:S.lvl})",pid)
    ck("sauvegarde : après rechargement, toujours connecté, XP et étape validée retrouvés",s["U"]=="moteur1" and s["xp"]==xp0 and s["pth"]==pth0 and s["lvl"]==1,[s,xp0,pth0])
    ev("()=>logout()");pg.wait_for_timeout(600)
    lg=pg.get_by_text("Se connecter",exact=True)
    if lg.count()==0:
        pg.get_by_text("J'ai déjà un compte",exact=False).first.click();pg.wait_for_timeout(400)
    else:lg.first.click();pg.wait_for_timeout(400)
    pg.fill("#u","moteur1");pg.fill("#p","motdepasse1");pg.click("#go")
    try:pg.wait_for_function("()=>U==='moteur1'",timeout=T);ok=True
    except Exception:ok=False
    s=ev("(pid)=>({U,xp:S.xp,pth:(S.pth||{})[pthK(pid)]||0})",pid)
    ck("sauvegarde : déconnexion puis reconnexion par le formulaire, progression retrouvée",ok and s["xp"]==xp0 and s["pth"]==pth0,s)
    ck("parcours complet sans erreur JavaScript",not er,er[:3])
    # ---------- 5. audio
    # 5a. décodage d'un vrai clip mp3 (paquet a/, requête Range comme l'appli) par Web Audio hors ligne : ne dépend d'aucune sortie son
    d=ev("""async()=>{try{const ix=await fetch('a/es.json').then(r=>r.json());const k=Object.keys(ix.k).find(x=>x.toLowerCase().replace(/[.!¡]/g,'').trim()==='hola')||Object.keys(ix.k)[0];
      const [p,o,l]=ix.k[k];const buf=await fetch('a/'+ix.p[p],{headers:{Range:'bytes='+o+'-'+(o+l-1)}}).then(r=>r.arrayBuffer());
      const C=window.OfflineAudioContext||window.webkitOfflineAudioContext;const c=new C(1,44100,44100);const b=await new Promise((res,rej)=>{const q=c.decodeAudioData(buf,res,rej);if(q&&q.catch)q.catch(rej)});
      return {k,dur:b.duration}}catch(e){return {e:String(e)}}}""")
    ck("audio : clip enregistré (mp3, requête Range) décodé par Web Audio",d.get("dur",0)>0.2,d)
    # 5b. sortie son de l'environnement : un contexte audio neuf, repris dans un vrai clic, démarre-t-il ?
    ev("""()=>{const b=document.createElement('button');b.id='__ref';b.textContent='ref';b.style.cssText='position:fixed;top:0;left:0;z-index:99999';
      b.onclick=()=>{const C=window.AudioContext||window.webkitAudioContext;const c=new C();window.__ref=c;c.resume().catch(()=>{})};document.body.appendChild(b)}""")
    pg.click("#__ref");pg.wait_for_timeout(2500);ref=ev("()=>{const s=window.__ref&&window.__ref.state;try{window.__ref.close()}catch(e){}document.getElementById('__ref').remove();return s}")
    # 5c. lecture par l'appli après un vrai clic
    ev("""()=>{window.__st=[];window.__tts=0;const P=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(){if(this.buffer&&this.buffer.length>1)window.__st.push(this.buffer.duration);return P.apply(this,arguments)};
      if(window.speechSynthesis){const sp=speechSynthesis.speak.bind(speechSynthesis);speechSynthesis.speak=u=>{window.__tts++;try{sp(u)}catch(e){}}}
      S.lang='es';S.mute=false;const b=document.createElement('button');b.id='__aud';b.textContent='audio';b.style.cssText='position:fixed;top:0;left:0;z-index:99999';b.onclick=()=>aud('t'+Math.random(),['hola']);document.body.appendChild(b)}""")
    pg.click("#__aud")
    try:pg.wait_for_function("()=>window.__st.length>0||window.__tts>0",timeout=15000)
    except Exception:pass
    a=ev("()=>({clips:window.__st,tts:window.__tts,ctx:typeof AX!=='undefined'&&AX.ctx?AX.ctx.state:null,ref:%s})"%json.dumps(ref))
    if ref!="running":nt("audio : lecture du clip par l'appli",f"aucune sortie son dans l'environnement (contexte audio de référence « {ref} » après un clic) ; observé : {a}")
    elif a["clips"]:ck("audio : clip enregistré « hola » lancé par l'appli après un clic",a["clips"][0]>0.2,a)
    elif a["tts"]:ck("audio : clip enregistré non lancé, voix de secours utilisée à la place",False,a)
    else:ck("audio : aucun son lancé par l'appli après le clic (sortie son disponible)",False,a)
    nt("audio : son réellement entendu","pas d'écoute possible dans un navigateur sans écran")
    srn=ev("()=>({app:!!SR,nav:!!(window.SpeechRecognition||window.webkitSpeechRecognition)})")
    ck(f"micro : exercices oraux proposés seulement si la reconnaissance vocale existe (présente : {srn['nav']})",srn["app"]==srn["nav"],srn)
    # réplique orale d'une mise en situation : sans reconnaissance vocale (Firefox), message de repli et saisie écrite
    # (la réplique devient orale quand ses notions sont au palier 3 : sitMode est forcé à « O » pour ce contrôle seulement)
    o=ev("""()=>{try{S.lang='es';const s=immP(lg())[0];window.__sm=sitMode;sitMode=()=>'O';imStart(s.id);IM.i=0;imShow();const st=IM.cur;sitMode=window.__sm;
      return {id:s.id,k:st.k,m:st.m,msg:document.body.innerText.includes('Reconnaissance vocale indisponible sur ce navigateur'),ti:!!document.getElementById('ti'),sr:!!SR}}catch(e){return {e:String(e)}}}""")
    if o.get("e"):ck("mise en situation, réplique orale : écran affiché",False,o)
    elif not o["sr"]:
        ck("réplique orale sans reconnaissance vocale : message « indisponible sur ce navigateur » et saisie écrite proposée",o["msg"] and o["ti"],o)
        if o["ti"] and o["m"]:
            pg.fill("#ti",o["m"]);pg.get_by_role("button",name="Vérifier",exact=True).first.click()
            try:pg.wait_for_function("()=>IM.done",timeout=T);g=ev("()=>IM.g")
            except Exception:g=None
            ck("réplique orale saisie par écrit (réponse modèle) : acceptée",g is True,{"g":g,"m":o["m"]})
    else:ck("réplique orale avec reconnaissance vocale : pas de message de repli",not o["msg"],o)
    ev("()=>{try{home()}catch(e){}}")
    nt("micro : enregistrement et reconnaissance réels","pas de micro ni de service de reconnaissance vocale dans l'environnement de test")
    c.close()
    # ---------- 6. tailles d'écran : pas de défilement horizontal, barre du bas visible
    for w,h in [(320,568),(375,667),(768,1024),(1280,800)]:
        c=b.new_context(locale="fr-FR",viewport={"width":w,"height":h},**({"is_mobile":w<1000,"has_touch":w<1000} if MOB else {}));pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]))
        pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof S==='object'&&typeof home==='function'",timeout=T)
        pg.evaluate("()=>{localStorage.setItem('cast_user','x');localStorage.setItem('acct:x','{}');localStorage.setItem('cast:x',JSON.stringify({v:2,xp:0,streak:0,last:'',sc:{},lvl:1,lang:'es',PL:{},bd:{},nt:[],t:Date.now(),ob:0,mute:true}))}")
        pg.reload();pg.wait_for_function("()=>typeof S==='object'&&S.lvl===1",timeout=T);pg.wait_for_timeout(800)
        o={}
        for sc in ["home()","lists()","conj()","tools()","prog()","menu()","start('Mélange')"]:
            try:pg.evaluate(sc);pg.wait_for_timeout(250);o[sc]=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            except Exception as e:o[sc]="ERR "+str(e)[:60]
        pg.evaluate("home()");pg.wait_for_timeout(250)
        nb=pg.evaluate("()=>{const n=document.querySelector('.bnav');if(!n)return null;const r=n.getBoundingClientRect();return {t:Math.round(r.top),b:Math.round(r.bottom),h:innerHeight,vis:r.height>30}}")
        wide={k:v for k,v in o.items() if not isinstance(v,(int,float)) or v>1}
        ck(f"{w}×{h} : 7 écrans sans défilement horizontal, barre du bas entièrement visible en bas de l'écran, aucune erreur",not wide and nb and nb["vis"] and nb["b"]<=nb["h"]+1 and nb["t"]>=nb["h"]-160 and not er,{"large":wide,"barre":nb,"err":er[:3]})
        c.close()
    if not MOB:nt("émulation mobile (is_mobile, écran tactile)","non prise en charge par Firefox dans Playwright : tailles d'écran seulement")
    # ---------- 6b. Régression 17/12 : présentation, révision, audio et palette choisie ----------
    for mas,accent,w,h,rm in [
        ("gecko","rgb(37, 116, 68)",320,568,False),
        ("toro","rgb(178, 61, 50)",390,844,False),
        ("lora","rgb(36, 87, 165)",375,667,True),
    ]:
        c=b.new_context(locale="fr-FR",viewport={"width":w,"height":h},service_workers="block",
                        reduced_motion="reduce" if rm else "no-preference",
                        **({"is_mobile":True,"has_touch":True} if MOB else {}))
        pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]));ev=pg.evaluate
        pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof FRESH==='function'",timeout=T)
        ev("""m=>{localStorage.setItem('cast_user','module');localStorage.setItem('acct:module','{}');
          localStorage.setItem('cast:module',JSON.stringify({...FRESH(),lvl:1,lang:'es',mas:m,masSeen:1,t:Date.now(),co:42,
           qd:{t0:Date.now(),les:2,cl:{les:1}},nt:['Quête accomplie : Terminer 2 séries · +5 🪙']}))}""",mas)
        pg.reload();pg.wait_for_selector(".sthero .stgo",timeout=T);pg.wait_for_timeout(650)
        ck(f"{mas} : aucune ancienne notification à l'ouverture, récompense conservée",
           ev("()=>!document.querySelector('#toasts .toast')&&S.nt.length===0&&S.co===42&&S.qd.cl.les===1"))
        if mas=="gecko":
            portraits=ev("""()=>{mpick();const cards=[...document.querySelectorAll('#mp .mpo .mas')].map(e=>({state:e.dataset.st,svg:!!e.querySelector('svg')}));document.getElementById('mp')?.remove();return cards}""")
            ck("choix du compagnon : Geco inchangé, Torito et Lora de face",
               [x["state"] for x in portraits]==["content","portrait","portrait"] and all(x["svg"] for x in portraits),portraits)
        # A forced review is due even though R is undefined; the intro must appear first.
        ev("""()=>{S.lsn={l:'es',d:'hier',t:Date.now()-864e5,k:['hola','adiós','por favor'],p:[]};R=undefined;home()}""")
        pg.wait_for_timeout(150)
        target=pg.locator(".sthero .stgo")
        if rm:
            target.focus();target.press("Enter")
        else:target.click()
        pg.wait_for_selector(".smModule .smGo",timeout=T);pg.wait_for_timeout(750)
        pre=ev("""()=>({intro:!!document.querySelector('.smModule'),app:document.querySelector('#app').inert,
           noQ:!document.querySelector('#fb')&&!document.querySelector('#smTrip'),noR:!R,
           accent:getComputedStyle(document.querySelector('.smModule .smGo')).color,
           fit:document.querySelector('.smModule').scrollWidth<=innerWidth+1})""")
        ck(f"{mas} : présentation avant toute révision (clavier/mouvement réduit inclus), palette et largeur",
          pre["intro"] and pre["app"] and pre["noQ"] and pre["noR"] and pre["accent"]==accent and pre["fit"],pre)
        if mas!="gecko":
            v=ev("""()=>{const e=document.querySelector('.smModule .smEm .mas'),s=e?.querySelector('svg');
              return {st:e?.dataset.st,box:s?.getAttribute('viewBox'),label:s?.getAttribute('aria-label')}}""")
            ck(f"{mas} : nouvelle pose de salut dans la présentation",v["st"]=="rire" and v["box"]=="-8 -8 216 216" and "rire" in v["label"],v)
            ev("""()=>{window.__poseParts=[];const old=FX.rParts;FX.rParts=function(k,s){__poseParts.push([k,s]);return old.apply(this,arguments)}}""")
        pg.evaluate("""()=>{window.__reveal=[];let o=document.querySelector('.smModule');new MutationObserver(()=>{if(o.dataset.motion==='revealing')__reveal.push(document.getElementById('smTrip')?.dataset.ready==='1')}).observe(o,{attributes:true,attributeFilter:['data-motion']})}""")
        pg.locator(".smModule .smGo").click()
        pg.wait_for_selector(".smModule",state="detached",timeout=T);pg.wait_for_selector(".gdc .dgo",timeout=T)
        ck(f"{mas} : aucune révélation avant la première image du décor",ev("()=>__reveal.length>0&&__reveal.every(Boolean)&&document.getElementById('smTrip')?.dataset.ready==='1'"))
        ev("()=>window.__lessonCanvas=document.getElementById('smTrip')")
        ck(f"{mas} : carte de révision animée après la présentation",ev("()=>!!document.querySelector('#smTrip')&&!document.querySelector('#app').inert"))
        pg.locator(".gdc .dgo").click();pg.wait_for_selector("#app>.q #fb",state="attached",timeout=T)
        rev=ev("()=>({back:R.back,lr:!!R.lr,mode:R.t,stage:!!document.querySelector('#smTrip')})")
        ck(f"{mas} : révision animée, module mémorisé",rev["back"] and rev["lr"] and rev["mode"]=="Révision" and rev["stage"] and ev("()=>window.__lessonCanvas===document.getElementById('smTrip')"),rev)
        if mas!="gecko":
            pg.wait_for_function("m=>window.__poseParts.some(([k,s])=>k===m&&['rire','vivo','content','blink'].includes(s))",arg=mas,timeout=T)
            ck(f"{mas} : le canvas anime les nouvelles pièces vectorielles",ev("m=>__poseParts.some(([k,s])=>k===m)",mas))
        # Controlled listening question in the same real revision, actual audio dispatch.
        ev("""()=>{stopSp();R.q={ty:'listen',say:'hola',o:['bonjour','merci','salut','au revoir'],g:'salut',sol:'hola = salut',rvw:1};R.done=false;
          draw();window.__reviewAudio=[];const a0=axPlay;axPlay=function(txt,tok,fin){__reviewAudio.push(txt);return a0.apply(this,arguments)}}""")
        pg.locator("#app .q [data-a=q]").click()
        au=ev("""()=>({played:__reviewAudio.some(a=>a[0]==='hola'),color:getComputedStyle(document.querySelector('#app .q [data-a=q]')).backgroundColor,
            state:AU.id})""")
        ck(f"{mas} : bouton audio de révision transmet le vrai clip au lecteur",au["played"],au)
        ev("()=>{stopSp();home()}")
        pg.wait_for_timeout(250)
        # Genuine quest earned in the active session is still announced.
        ev("()=>{S.qd={t0:Date.now(),les:0,cl:{}};qAdd('les',2);home()}")
        pg.wait_for_selector("#toasts .toast",timeout=T)
        ck(f"{mas} : les nouvelles quêtes restent annoncées",ev("()=>document.querySelector('#toasts .toast').textContent.includes('Quête accomplie')"),er)
        ck(f"{mas} : parcours module/révision sans erreur JS",not er,er)
        # Teste les deux issues réelles du module, avec le bilan unique et les gains exacts.
        for points in (9,5):
            out=ev("""points=>{home();S.pth={};S.pa={};S.lsn=null;const id=pathItems().find(x=>!x.test&&!x.lock).id;
              pstart(id);if(DISC)discGo();if(!R||R.pid!==id)start('Mélange',null,id);
              R.ok=points;R.xp=points*10;R.n=10;R.rec=[];R.miss=[];R.bs=points===9?6:3;
              const co=S.co||0,xp=S.xp||0;end();return {id,co,xp,dco:(S.co||0)-co,dxp:(S.xp||0)-xp};}""",points)
            pg.wait_for_selector(".q.end.smUnified",timeout=T)
            pg.wait_for_function("""()=>[...document.querySelectorAll('.q.end .cu')].every(e=>e.textContent===sf(Math.round((+e.dataset.to||0)*10)/10))&&[...document.querySelectorAll('.q.end [data-smto]')].every(e=>e.textContent===e.dataset.smto)""",timeout=T)
            z=ev("""o=>{const q=document.querySelector('.q.end.smUnified'),m=q.querySelector('.wm .mas'),b=q.querySelector('.smEndAction'),head=document.querySelector('#app>header');
              return {passed:q.classList.contains('smPassed'),hero:m?.dataset.k||m?.dataset.mas||'',masCount:q.querySelectorAll('.mas').length,
               stage:!!document.querySelector('#smTrip'),inert:document.querySelector('#app').inert,header:head?getComputedStyle(head).display:'none',
               score:q.querySelector('.big .cu').textContent,xp:+q.querySelector('.smEndXp .cu').dataset.to,
               coins:+q.querySelector('.smEndCoins [data-smto]').textContent,record:q.querySelector('.smEndBest').textContent,
               action:b?.getAttribute('onclick'),actionVisible:!!b&&b.getBoundingClientRect().width>0,
               locked:!!q.querySelector('.btn.dis:not([hidden])'),stars:q.querySelectorAll('.stars .on').length,
               overflow:q.scrollWidth>q.clientWidth+1,valid:(S.pth||{})[pthK(o.id)]||0,
               dco:(S.co||0)-o.co,dxp:(S.xp||0)-o.xp};}""",out)
            ck(f"{mas} : bilan unique {'réussi' if points==9 else 'non réussi'}, une mascotte, gains exacts, séries, action et seuil",
               z["passed"]==(points==9) and z["masCount"]==1 and not z["stage"] and not z["inert"] and z["header"]=="none"
               and z["score"]==str(points) and z["xp"]==points*10 and z["coins"]==out["dco"]==z["dco"]
               and z["dxp"]>=points*10 and z["actionVisible"] and not z["locked"] and not z["overflow"]
               and z["stars"]==(3 if points==9 else 1) and z["valid"]==(9 if points==9 else 0)
               and ("×6" if points==9 else "×3") in z["record"] and ("pathCont" if points==9 else "pstart") in (z["action"] or ""),z)
            if points==5:
                pg.locator(".smEndAction").click()
                pg.wait_for_function("()=>!!document.querySelector('.smModule .smGo')||!document.querySelector('.q.end.smUnified')",timeout=T)
                if pg.locator(".smModule .smGo").count():pg.locator(".smModule .smGo").click()
                pg.wait_for_function("()=>!document.querySelector('.q.end.smUnified')",timeout=T)
                ck(f"{mas} : relance de l'étape après échec",ev("()=>!document.querySelector('.q.end.smUnified')"))
            else:
                pg.locator(".smEndAction").click()
                pg.wait_for_function("()=>!!document.querySelector('.smModule .smGo')||!document.querySelector('.q.end.smUnified')",timeout=T)
                if pg.locator(".smModule .smGo").count():pg.locator(".smModule .smGo").click()
                pg.wait_for_function("()=>!document.querySelector('.q.end.smUnified')",timeout=T)
                ck(f"{mas} : poursuite directe après réussite (pas de deuxième écran de bilan)",ev("()=>!document.querySelector('.q.end.smUnified')"))
        ck(f"{mas} : bilans sans erreur JS",not er,er)
        c.close()
    # ---------- Immersions animées (situations et discussion, IA simulée)
    from immersions_anim import run_immersions
    run_immersions(b, BASE, ck)
    from pedagogie_avancee import run_avancee
    run_avancee(b, BASE, ck)
    from pedagogie_situation import run_situation
    run_situation(b, BASE, ck)
    # ---------- 7. PWA : manifeste, service worker, rechargement hors ligne
    # Hors ligne = serveur dédié arrêté (comme un site injoignable) : l'émulation réseau de Playwright (set_offline) n'est pas fiable
    # avec un service worker sous WebKit (« internal error » au rechargement), ce qui n'en dit rien sur l'appli.
    so=socket.socket();so.bind(("127.0.0.1",0));pp=so.getsockname()[1];so.close()
    srv=subprocess.Popen([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),"rangesrv.py"),str(pp),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    B2=f"http://127.0.0.1:{pp}/"
    for _ in range(50):
        t=socket.socket()
        if t.connect_ex(("127.0.0.1",pp))==0:t.close();break
        t.close();time.sleep(.1)
    c=b.new_context(locale="fr-FR",service_workers="allow");pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]));ev=pg.evaluate
    pg.goto(B2+"index.html");pg.wait_for_function("()=>typeof S==='object'",timeout=T)
    m=ev("async()=>{const l=document.querySelector('link[rel=manifest]');if(!l)return null;const j=await fetch(l.href).then(r=>r.json());const ic=await Promise.all((j.icons||[]).map(i=>fetch(new URL(i.src,l.href)).then(r=>r.ok)));return {n:j.name,d:j.display,s:j.start_url,ic}}")
    ck("manifeste : lisible, nom, affichage autonome, icônes accessibles",m and m["n"] and m["d"] in ("standalone","fullscreen","minimal-ui") and m["ic"] and all(m["ic"]),m)
    if not ev("'serviceWorker' in navigator"):
        nt("service worker et hors ligne","navigator.serviceWorker absent dans ce moteur sous Playwright")
    else:
        try:
            ev("async()=>{await navigator.serviceWorker.ready}");pg.reload();pg.wait_for_function("()=>!!navigator.serviceWorker.controller",timeout=T);ok=True
        except Exception as e:ok=False
        sw=ev("async()=>{const r=await navigator.serviceWorker.getRegistration();const k=await caches.keys();return {ctl:!!navigator.serviceWorker.controller,act:!!(r&&r.active),caches:k}}")
        ck("service worker : installé, actif et contrôlant la page après rechargement, cache créé",ok and sw["ctl"] and sw["act"] and sw["caches"],sw)
        if ok:
            srv.terminate();srv.wait()
            try:
                pg.reload();pg.wait_for_function("()=>typeof S==='object'&&document.getElementById('app').innerText.length>40",timeout=T);off=True
            except Exception as e:off=str(e)[:200]
            ck("hors ligne (serveur arrêté) : la page se recharge depuis le cache et l'accueil s'affiche",off is True,off)
            if off is True:
                r=ev("()=>{try{S.lang='es';S.lvl=1;home();start('Mélange');return {q:!!R.q,ty:R.q&&R.q.ty}}catch(e){return {e:String(e)}}}")
                ck("hors ligne : une leçon démarre",r.get("q"),r)
        ck("PWA sans erreur JavaScript",not er,er[:3])
    if srv.poll() is None:srv.terminate()
    nt("installation sur l'écran d'accueil","demande une action de l'utilisateur dans un vrai navigateur (Chrome Android, Safari iOS « Sur l'écran d'accueil »)")
    c.close();b.close()
ok=sum(1 for s,_ in R if s=="OK");ko=[n for s,n in R if s=="FAIL"];na=sum(1 for s,_ in R if s=="NT")
print(f"\n[{MOT}] {ok}/{ok+len(ko)} contrôles réussis, {na} non testés"+(f" — échecs : {'; '.join(ko)}" if ko else ""))
if GH:print(f"::notice title=moteurs {MOT}::{ok}/{ok+len(ko)} réussis, {na} non testés"+gx(f" — échecs : {'; '.join(ko)[:500]}" if ko else ""))
sys.exit(1 if ko else 0)
