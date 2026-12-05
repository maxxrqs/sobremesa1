# Lot C4 (phase 2) : accessibilité.
# 1. axe-core (WCAG 2.0/2.1/2.2 A et AA) sur l'accueil, les écrans d'outils et chaque type d'exercice, pour les 3 compagnons
#    (thèmes de couleurs) : aucune violation (avant : contraste du texte secondaire --mut sous 4,5:1 sur tous les fonds, étiquette
#    d'unité ouverte à 2,3:1, compétences non évaluées estompées, mots cibles, points du carrousel de 12 px).
#    Le score automatique ne suffit pas : les contrôles 2 à 6 vérifient le comportement réel.
# 2. Clavier : après une réponse, le focus va sur « Continuer » ; à la question suivante, sur l'énoncé (avant : sur <body>,
#    il fallait repartir du haut de la page à chaque question). Au toucher ou à la souris, aucun focus imposé (comportement inchangé).
# 3. Lecteurs d'écran : le retour de réponse (exercices, scènes) est une zone role=status aria-live=polite ; les erreurs de
#    connexion et du micro sont role=alert ; les champs de saisie ont un nom accessible (pas seulement un texte indicatif).
# 4. Animations réduites : aucune animation en cours (accueil de lancement, accueil, étape) quand le système le demande.
# 5. Zoom et petits écrans : 320 px de large sans défilement horizontal, texte à 200 % sans perte (tests/zoom_b.py complète).
# Usage : python3 tests/rangesrv.py 8772 .  puis  SOB_AXE=/chemin/axe.min.js python3 tests/c4_accessibilite.py http://127.0.0.1:8772/ [page]
#   (axe-core : npm install axe-core@4.10.2 dans un dossier hors du dépôt ; sans SOB_AXE, le contrôle 1 échoue, il n'est pas sauté)
import sys,os
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
AXEP=os.environ.get("SOB_AXE","");AXE=open(AXEP).read() if AXEP and os.path.exists(AXEP) else None
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:900],flush=True)
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"c2_exercices.py"),encoding="utf-8").read().split('H=r"""')[1].split('"""')[0]
RUN="""async()=>{/* animations d'entrée terminées (sinon contraste mesuré en plein fondu) */await Promise.race([Promise.all(document.getAnimations().filter(a=>a.effect&&a.effect.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>0))),new Promise(r=>setTimeout(r,3000))]);const r=await axe.run({exclude:[['.lmhi']]},{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},resultTypes:['violations']});
  return r.violations.map(v=>v.id+' ×'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')+' '+(n.failureSummary||'').split('\\n')[1]).join(' | '))}"""
AE="()=>{const a=document.activeElement;return a?a.tagName+'.'+a.className+(a.closest&&a.closest('.q')?' [dans la question]':''):'none'}"
STEP="""(ty)=>{home();const st=Object.values(pathPlan().map).find(s=>s.pt&&s.pt.includes(ty))||Object.values(pathPlan().map).find(s=>s.id[0]==='m');
  R={mode:"lesson",t:st.t||"Chunk",n:0,ok:0,xp:0,cat:null,pid:st.id,pt:st.pt||null,ws:st.ws||null,dp:st.dp||null,gp:st.gp||null,go:st.go||null,xs:st.xs||null,qs:st.qs||null,vs:st.vs||null,pp:st.pp||null,kn:st.kn||null,tn:st.tn||null,miss:[]};
  let q=null;for(let i=0;i<30&&!q;i++){try{q=mkQ(ty,0)}catch(e){}}if(!q)return 0;SCR="lesson";R.q=q;try{show()}catch(e){return 0}return 1}"""
def page(p,**kw):
    pg=p.new_context(service_workers="block",locale="fr-FR",viewport={"width":390,"height":844},**kw).new_page()
    err=[];pg.on("pageerror",lambda e:err.append(str(e)));pg.goto(BASE+PAGE);pg.wait_for_timeout(2000)
    pg.evaluate("()=>{try{FX.play=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{}}catch(e){}}");pg.evaluate(H)
    return pg,err
with sync_playwright() as p:
    b=p.chromium.launch();perr=[]
    # ---------- 1. axe ----------
    if not AXE:ck("axe-core disponible (SOB_AXE)",False,"SOB_AXE absent : npm install axe-core@4.10.2 hors du dépôt, puis SOB_AXE=…/node_modules/axe-core/axe.min.js")
    else:
        for mas in ["gecko","toro","lora"]:
            pg,err=page(b);perr+=err;pg.add_script_tag(content=AXE);bad={}
            bad["lancement"]=pg.evaluate(RUN)
            pg.evaluate("(m)=>{AUD_('es',2,1,3);S.ob=1;S.name='T';S.mas=m;home()}",mas);pg.wait_for_timeout(400)
            for f in ["home()","prog()","lists()","conj()","expr()","exc()","verb()","trad()","weak()","menu()","langInfo()"]:
                pg.evaluate("()=>{home();"+f+"}");pg.wait_for_timeout(250);bad[f]=pg.evaluate(RUN)
            n=0
            for ty in pg.evaluate("()=>Object.keys(MKA)"):
                if pg.evaluate(STEP,ty):n+=1;pg.wait_for_timeout(150);bad["exercice "+ty]=pg.evaluate(RUN)
            bad={k:v for k,v in bad.items() if v}
            ck(f"axe, compagnon {mas} : aucune violation WCAG A/AA (lancement, 11 écrans, {n} types d'exercice)",not bad,bad)
            pg.context.close()
    # ---------- 2. clavier ----------
    pg,err=page(b);perr+=err
    pg.evaluate("()=>{AUD_('es',2,1,3);S.ob=1;S.name='T';home()}")
    def kb_round(correct):
        pg.evaluate(STEP,"es2fr");pg.wait_for_timeout(300);pg.evaluate("()=>{document.activeElement&&document.activeElement.blur()}")
        for i in range(30):
            pg.keyboard.press("Tab")
            if pg.evaluate("(c)=>{const a=document.activeElement;return a&&a.classList.contains('opt')&&((a.textContent.trim()===String(R.q.g).trim())===c)}",correct):break
        pg.keyboard.press("Enter");pg.wait_for_timeout(300);a1=pg.evaluate(AE)
        if "btn" in a1:pg.keyboard.press("Enter")
        pg.wait_for_timeout(1200 if "btn" in a1 else 11000);return a1,pg.evaluate(AE),pg.evaluate("()=>R.n")
    a1,a2,n=kb_round(False)
    ck("clavier, mauvaise réponse : focus sur « Continuer », puis dans la question suivante (énoncé, ou champ de réponse que l'appli active elle-même)",a1.startswith("BUTTON.btn") and a2.endswith("[dans la question]") and n==1,(a1,a2,n))
    a1,a2,n=kb_round(True)
    ck("clavier, bonne réponse : à la question suivante, focus dans la question (pas sur <body>)",a2.endswith("[dans la question]") and n==1,(a1,a2,n))
    # souris : rien d'imposé
    pg.evaluate(STEP,"es2fr");pg.wait_for_timeout(300)
    pg.evaluate("()=>{const o=[...document.querySelectorAll('.opt')].find(o=>o.textContent.trim()===String(R.q.g).trim());o.scrollIntoView()}")
    box=pg.evaluate("()=>{const o=[...document.querySelectorAll('.opt')].find(o=>o.textContent.trim()===String(R.q.g).trim()).getBoundingClientRect();return [o.x+o.width/2,o.y+o.height/2]}")
    pg.mouse.click(box[0],box[1]);pg.wait_for_timeout(600)
    # 05/12 (Max) : plus d'avance automatique, on passe à la suite avec « Continuer », cliqué à la souris lui aussi
    bb=pg.evaluate("()=>{const b=document.querySelector('#fb .btn');if(!b)return null;b.scrollIntoView();const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    if bb:pg.mouse.click(bb[0],bb[1])
    pg.wait_for_timeout(1200)
    ck("souris : aucun focus imposé sur l'énoncé à la question suivante (comportement inchangé)",pg.evaluate("()=>R.n")==1 and not pg.evaluate(AE).startswith("H2"),pg.evaluate(AE))
    # ---------- 3. lecteurs d'écran ----------
    r=pg.evaluate("""()=>{const o={};const f=document.getElementById('fb');o.ex=f&&f.getAttribute('role')+'/'+f.getAttribute('aria-live');
      const html=document.documentElement.outerHTML;return o}""")
    import urllib.request
    src=urllib.request.urlopen(BASE+PAGE).read().decode("utf-8")  # la page testée, pas le fichier du dépôt
    ck("retour de réponse annoncé : #fb role=status aria-live=polite (exercices et scènes, 3 gabarits)",r["ex"]=="status/polite" and src.count('<div id="fb" role="status" aria-live="polite"></div>')==3 and '<div id="fb"></div>' not in src,r)
    ck("erreurs annoncées : connexion (#m) et micro de la discussion (#cverr) en role=alert",'id="m" class="fb ko" role="alert"' in src and 'id="cverr" role="alert"' in src)
    import re
    nolab=[m.group(0)[:80] for m in re.finditer(r'<(input|textarea)\b[^>]*placeholder=[^>]*>',src) if 'aria-label' not in m.group(0)]
    ck("champs à texte indicatif : tous ont aussi un nom accessible (aria-label)",not nolab,nolab)
    pg.context.close()
    # ---------- 4. animations réduites ----------
    A="()=>document.getAnimations().filter(a=>a.playState==='running').length"
    pg,err=page(b,reduced_motion="reduce");perr+=err;x=[pg.evaluate(A)]
    pg.evaluate("()=>{AUD_('es',2,1,3);S.ob=1;S.name='T';home()}");pg.wait_for_timeout(300);x.append(pg.evaluate(A))
    pg.evaluate("()=>pathCont()");pg.wait_for_timeout(300);x.append(pg.evaluate(A))
    for ty in ["es2fr","tf","exc","listen"]:pg.evaluate(STEP,ty);pg.wait_for_timeout(100);x.append(pg.evaluate(A))
    ck("animations réduites : aucune animation en cours (lancement, accueil, étape, 4 exercices à options — avant : entrée des options animée)",x==[0]*len(x),x);pg.context.close()
    # ---------- 5. 320 px et texte à 200 % ----------
    pg=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":320,"height":640}).new_page();pg.on("pageerror",lambda e:perr.append(str(e)))
    pg.goto(BASE+PAGE);pg.wait_for_timeout(1500);pg.evaluate("()=>{try{FX.play=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{}}catch(e){}}");pg.evaluate(H)
    pg.evaluate("()=>{AUD_('es',2,1,3);S.ob=1;S.name='T';home()}");pg.wait_for_timeout(300)
    ov=[];
    for ty in ["es2fr","build","cloze","conj","dlg","read"]:
        if pg.evaluate(STEP,ty):pg.wait_for_timeout(200);w=pg.evaluate("()=>document.documentElement.scrollWidth");ov.append((ty,w))
    pg.evaluate("()=>{document.documentElement.style.fontSize='200%';home()}");pg.wait_for_timeout(300);ov.append(("accueil texte 200 %",pg.evaluate("()=>document.documentElement.scrollWidth")))
    ck("320 px de large : aucun défilement horizontal (accueil à 200 % de texte, 6 types d'exercice)",all(w<=320 for _,w in ov),ov)
    ck("aucune erreur JavaScript",not perr,perr[:3])
    b.close()
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
