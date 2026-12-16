# Fluidité des animations, mesurée image par image dans Chromium avec le processeur ralenti (×4 par défaut, comme un téléphone moyen).
# Pour chaque scénario : délai entre l'action et la première image affichée, images perdues à l'écran pendant une animation (compositeur),
# images du fil principal (requestAnimationFrame), images en retard (> 25 ms, soit au moins une image sautée à 60 Hz), pire image,
# tâches longues, animations non composées (qui repeignent ou recalculent la page à chaque image, relevées dans la trace Chromium)
# et inventaire des animations réellement jouées (durée, courbe, propriétés).
# Usage : python3 tests/fluidite.py URL [--cpu 4] [--json fichier] [--page index.html] [--seuil]   (--seuil : code 1 si un scénario dépasse les seuils)
import sys, json, re, tempfile, os
from playwright.sync_api import sync_playwright
A = sys.argv[1:]
BASE = A[0] if A and not A[0].startswith("--") else "http://127.0.0.1:8774/"
CPU = float(A[A.index("--cpu")+1]) if "--cpu" in A else 4
OUT = A[A.index("--json")+1] if "--json" in A else None
SEUIL = "--seuil" in A
PAGE = A[A.index("--page")+1] if "--page" in A else "index.html"
H = r"""
window.LES_=(lang)=>{S.lang=lang||'es';S.lvl=1;S.ob=0;PLC=null;build();XDIRTY=1;xens();S.sr={};S.sc={};S.cns={};S.pthAll=1;home();
  const id=pathItems().find(x=>!x.test&&pathPlan().map[x.id].nw&&pathPlan().map[x.id].ws).id;pstart(id);if(DISC)discGo();return id};
window.W_=ms=>new Promise(r=>setTimeout(r,ms||30));
window.END_=(ok,first,dx)=>{const id=LES_();R.ok=ok;R.xp=ok*3;R.n=10;R.rec=[];R.miss=[];S.pth={};S.pa={};
  const y=new Date(Date.now()-864e5).toDateString();S.last=first?y:new Date().toDateString();S.streak=4;S.gv=3;S.goal=100;S.dx={d:dayK(),x:dx};end();return id};
/* enregistreur : intervalles entre images, tâches longues, animations vues */
window.REC_={start(){const r=this;r.d=[];r.lt=[];r.an=new Map();r.on=1;let t0=performance.now();
  const f=t=>{if(!r.on)return;r.d.push(t-t0);t0=t;r.snap();requestAnimationFrame(f)};requestAnimationFrame(f);
  try{r.po=new PerformanceObserver(l=>l.getEntries().forEach(e=>r.lt.push(e.duration)));r.po.observe({type:'longtask'})}catch(e){}},
 snap(){for(const a of document.getAnimations()){if(this.an.has(a))continue;const e=a.effect;if(!e)continue;const t=e.getTiming(),k=e.getKeyframes?e.getKeyframes():[];
  const pr=new Set();k.forEach(x=>Object.keys(x).forEach(p=>{if(!['offset','easing','composite','computedOffset'].includes(p))pr.add(p)}));
  const el=e.target;const nm=el?(el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(typeof el.className==='string'&&el.className.trim()?'.'+el.className.trim().split(/\s+/).slice(0,3).join('.'):'')):'';
  this.an.set(a,{n:a.animationName||a.transitionProperty||'js',t:nm,dur:t.duration,ease:t.easing,it:t.iterations,dl:t.delay,p:[...pr].join(',')})}},
 stop(){this.on=0;try{this.po.disconnect()}catch(e){}const d=this.d.slice(1);
  return {n:d.length,late:d.filter(x=>x>25).length,max:Math.round(Math.max(0,...d)),lt:Math.round(this.lt.reduce((a,b)=>a+b,0)),ltmax:Math.round(Math.max(0,...this.lt)),an:[...this.an.values()]}}};
0;
"""
# chaque scénario : (nom, préparation hors mesure, action mesurée, durée de mesure en ms)
SC = [
 ("Onglet Apprendre → Profil", "setMode('cl')", "document.querySelector('.bnav button:nth-child(4)').click()", 900),
 ("Onglet Profil → Apprendre", "", "document.querySelector('.bnav button:nth-child(1)').click()", 900),
 ("Ouverture d'une leçon", "S.lang='es';S.lvl=1;S.ob=0;PLC=null;build();XDIRTY=1;xens();S.sr={};S.sc={};S.cns={};S.pthAll=1;home();(document.querySelector('.pn.cur')||document.querySelector('.pn.open')).scrollIntoView({block:'center'})",
   "(document.querySelector('.pn.cur')||document.querySelector('.pn.open')).click();if(DISC)discGo()", 1400),
 ("« C'est parti ! » → 1er exercice", "", "(document.querySelector('.smEn button')||{click(){}}).click()", 1400),
 ("Bonne réponse", "FXS=5", "(()=>{const q=R.q;fin(true,q.es||q.sol||'',q.key)})()", 1400),
 ("Continuer → exercice suivant", "", "adv()", 1200),
 ("Erreur", "FXS=0", "(()=>{const q=R.q;fin(false,'xxx',q.key)})()", 1400),
 ("Fin de leçon (ticket)", "", "END_(8,true,40)", 3000),
 ("Nouveau niveau", "", "SMAO.lvUp(2)", 2500),
 ("Notification", "document.querySelectorAll('.smLv,.unl').forEach(e=>e.remove());home()", "toasts(['Quête accomplie · +5'])", 1500),
 ("Accueil (retour)", "", "home()", 1200),
]
def run(rm=False):
  res = []
  with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(service_workers="block", locale="fr-FR", viewport={"width":375,"height":667}, is_mobile=True, has_touch=True,
                      device_scale_factor=2, reduced_motion="reduce" if rm else "no-preference")
    pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.goto(BASE+PAGE); pg.wait_for_function("()=>typeof S==='object'&&typeof prog==='function'", timeout=60000)
    pg.wait_for_timeout(1500); pg.evaluate(H)
    cdp = c.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU})
    for nom, prep, act, ms in SC:
      if prep: pg.evaluate(prep); pg.wait_for_timeout(500)
      tf = tempfile.mktemp(suffix=".json")
      b.start_tracing(page=pg, path=tf, categories=["blink.animations","devtools.timeline","disabled-by-default-devtools.timeline","benchmark","cc","disabled-by-default-devtools.timeline.frame"])
      pg.evaluate("REC_.start()"); pg.wait_for_timeout(60)
      try: pg.evaluate("console.timeStamp('ACT_');"+act)
      except Exception as e: errs.append(nom+": "+str(e)[:150])
      pg.wait_for_timeout(ms)
      r = pg.evaluate("REC_.stop()"); b.stop_tracing()
      nc = set()
      try:
        ev = json.load(open(tf)); ev = ev.get("traceEvents", ev)
        key = lambda e: json.dumps(e.get("id2") or e.get("id"))
        nm = {key(e): (lambda d: (d.get("displayName") or d.get("name") or "") + "@" + (d.get("nodeName") or "")[:40])((e.get("args") or {}).get("data") or {}) for e in ev if e.get("name") == "Animation" and e.get("ph") == "b"}
        for e in ev:
          d = (e.get("args") or {}).get("data") or {}
          cf = d.get("compositeFailed")
          if e.get("name") == "Animation" and cf: nc.add((nm.get(key(e)) or "?", cf, tuple(d.get("unsupportedProperties") or [])))
        # images réellement affichées (compositeur) : perdues pendant une animation, délai entre le toucher et le premier changement visible
        t0 = min([e["ts"] for e in ev if e.get("name") == "TimeStamp" and ((e.get("args") or {}).get("data") or {}).get("message") == "ACT_"] or [0])
        pr = sorted([e for e in ev if e.get("name") == "PipelineReporter" and e.get("ph") == "b" and e["ts"] >= t0], key=lambda e: e["ts"])
        fr = [(e["ts"], (e.get("args") or {}).get("frame_reporter") or {}) for e in pr]
        an = [(t, f) for t, f in fr if f.get("has_compositor_animation") or f.get("has_main_animation")]
        r["ecr"] = len([1 for t, f in an if f.get("state") == "STATE_PRESENTED_ALL" or f.get("state") == "STATE_PRESENTED_PARTIAL"])
        r["perd"] = len([1 for t, f in an if f.get("state") == "STATE_DROPPED"])
        p1 = [t for t, f in an if f.get("state", "").startswith("STATE_PRESENTED")]
        r["rep"] = round((p1[0] - t0) / 1000) if p1 and t0 else -1
      except Exception as x: errs.append(nom+" trace: "+str(x)[:120])
      os.remove(tf)
      r["nc"] = sorted({f"{n}:{','.join(u) or cf}" for n, cf, u in nc}); r["nom"] = nom; res.append(r)
    b.close()
  return res, errs
if __name__ == "__main__":
  out = {}
  ok = True
  for rm in (False, True):
    res, errs = run(rm); out["reduit" if rm else "normal"] = res
    print(("=== Réduire les animations" if rm else f"=== Normal, processeur ×{CPU:g}"))
    for r in res:
      # hors écran ou caché (131072, 32) : sans effet visible ; petits anneaux SVG (stroke-dashoffset, < 50 px) : repeinture négligeable, admise
      nc = [x for x in r["nc"] if not x.endswith(":131072") and not x.endswith(":32") and not x.endswith(":stroke-dashoffset")]
      tot = r.get("ecr", 0) + r.get("perd", 0)
      bad = (tot >= 10 and r.get("perd", 0) > 0.15 * tot) or bool(nc)
      if not rm and SEUIL and bad: ok = False
      print(f"{'!!' if bad else 'ok'} {r['nom']:<34} écran : 1re image {r.get('rep',-1):>4} ms, perdues {r.get('perd',-1):>2}/{r.get('ecr',0)+r.get('perd',0):<3} | script : images {r['n']:>3}  en retard {r['late']:>2}  pire {r['max']:>4} ms  tâches longues {r['lt']:>5} ms (max {r['ltmax']})  anims {len(r['an'])}  non composées {len(nc)} {' '.join(nc)[:140]}")
    if errs: print("Erreurs :", errs[:5])
  if OUT: json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
  sys.exit(0 if ok else 1)
