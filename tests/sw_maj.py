# Service worker : mise à jour de la PWA et reprise sur réseau lent (plan des réserves externes, A étape 5 ; volet D).
# Rejoue, sur une copie du site servie localement (Chromium), ce qu'une publication fait subir à une PWA déjà installée :
#  1. version 1 installée, progression enregistrée ;
#  2. nouvelle version publiée : au retour sur l'onglet (visibilitychange → update()), le nouveau service worker s'installe,
#     supprime l'ancien cache « sobremesa-… », et la page rechargée est la nouvelle ; progression intacte ; hors ligne OK ;
#  3. réseau lent (> 8 s) : la copie enregistrée s'affiche, puis la page se recharge seule sur la nouvelle version
#     (message « sob-new ») dès qu'elle passe en arrière-plan ;
#  4. publication incomplète (un fichier du noyau introuvable) : l'installation échoue, l'ancienne version reste en service,
#     hors ligne compris.
# Aucun fichier du dépôt n'est modifié : tout se passe dans un dossier temporaire.
# Usage : python3 tests/sw_maj.py [port]   (port par défaut 8790)
import os, re, sys, time, shutil, tempfile, threading, http.server
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(__file__))
from rangesrv import H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
SITE = tempfile.mkdtemp(prefix="sob_swmaj_")
BASE = f"http://127.0.0.1:{PORT}/"
R = []
def ck(n, c, i=""):
    R.append(bool(c)); print("OK  " if c else "FAIL", n, "" if c else str(i)[:500], flush=True)

for f in os.listdir(ROOT):
    p = os.path.join(ROOT, f)
    if os.path.isdir(p):
        if f in ("a", "v", "tr", "fonts", "audio"): os.symlink(p, os.path.join(SITE, f))
    elif not f.startswith("."):
        shutil.copy(p, SITE)
SW0 = open(os.path.join(SITE, "sw.js"), encoding="utf-8").read()
IX0 = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
def publie(tag):
    """Publie la version `tag` : nouveau V dans sw.js et marqueur dans index.html (comme build_pwa.py)."""
    open(os.path.join(SITE, "sw.js"), "w", encoding="utf-8").write(re.sub(r'const V="[^"]+"', f'const V="sobremesa-{tag}"', SW0, count=1))
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(IX0.replace("<head>", f'<head><meta name="sob-test" content="{tag}">', 1))

LENT = {"s": 0}
class Lent(H):
    def send_head(self):
        if LENT["s"] and self.path.split("?")[0] in ("/", "/index.html"): time.sleep(LENT["s"])
        return super().send_head()
os.chdir(SITE)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Lent)
threading.Thread(target=srv.serve_forever, daemon=True).start()

ETAT = """async()=>{const r=await navigator.serviceWorker.getRegistration();const m=document.querySelector('meta[name=sob-test]');
  return {tag:m&&m.content,ctl:!!navigator.serviceWorker.controller,act:!!(r&&r.active),wait:!!(r&&r.waiting),inst:!!(r&&r.installing),
  caches:(await caches.keys()).filter(k=>k.startsWith('sobremesa-')),xp:typeof S==='object'?S.xp:null,app:!!document.getElementById('app')&&document.getElementById('app').children.length>0}}"""
def attend(pg, cond, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        st = pg.evaluate(ETAT)
        if cond(st): return st
        pg.wait_for_timeout(300)
    return pg.evaluate(ETAT)
VIS = "v=>{Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>v});document.dispatchEvent(new Event('visibilitychange'))}"

try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        c = b.new_context(service_workers="allow", viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        # 1. version 1 installée
        publie("t1")
        pg.goto(BASE + "index.html"); pg.wait_for_timeout(2000)
        pg.evaluate("async()=>{await navigator.serviceWorker.ready}"); pg.reload(); pg.wait_for_timeout(2000)
        st = attend(pg, lambda s: s["ctl"] and s["caches"] == ["sobremesa-t1"])
        ck("v1 : service worker actif, page contrôlée, un seul cache sobremesa-t1", st["ctl"] and st["caches"] == ["sobremesa-t1"] and st["tag"] == "t1", st)
        # profil enregistré (comme tests/sauvegarde.py), puis progression modifiée par l'appli
        pg.evaluate("()=>{localStorage.setItem('cast_user','x1');localStorage.setItem('acct:x1','{}');localStorage.setItem('cast:x1',JSON.stringify({v:2,xp:40,streak:0,last:'',sc:{hola:2},lvl:1,lang:'es',PL:{},bd:{},nt:[],t:Date.now()}))}")
        pg.reload(); pg.wait_for_timeout(2500)
        xp0 = pg.evaluate("async()=>{const a=S.xp;S.xp=4321;await save();return a}"); pg.wait_for_timeout(500)
        ck("v1 : profil chargé (xp 40) puis progression enregistrée", xp0 == 40, xp0)
        # 2. publication de la version 2, onglet resté ouvert : retour sur l'onglet → update()
        publie("t2")
        pg.evaluate(VIS, "hidden"); pg.evaluate(VIS, "visible")
        st = attend(pg, lambda s: s["caches"] == ["sobremesa-t2"] and not s["inst"] and not s["wait"])
        ck("v2 : au retour sur l'onglet, nouveau service worker activé sans attendre, ancien cache supprimé", st["caches"] == ["sobremesa-t2"] and st["act"] and not st["wait"], st)
        pg.reload(); pg.wait_for_timeout(2000); st = pg.evaluate(ETAT)
        ck("v2 : la page rechargée est la nouvelle version, toujours contrôlée", st["tag"] == "t2" and st["ctl"] and st["app"], st)
        ck("v2 : progression conservée après la mise à jour", st["xp"] == 4321, st)
        c.set_offline(True); pg.reload(); pg.wait_for_timeout(2500); st = pg.evaluate(ETAT); c.set_offline(False)
        ck("v2 : hors ligne, l'appli se recharge depuis le cache de la nouvelle version", st["tag"] == "t2" and st["app"] and st["xp"] == 4321, st)
        # 3. réseau lent : copie enregistrée au bout de 8 s, puis rechargement automatique sur la nouvelle version
        publie("t3"); LENT["s"] = 11
        t0 = time.time(); pg.reload(timeout=30000); dt = time.time() - t0; pg.wait_for_timeout(500); st = pg.evaluate(ETAT)
        ck("réseau lent : la version enregistrée s'affiche avant la réponse du serveur (≈ 8 s)", st["tag"] == "t2" and st["app"] and dt < 10.5, {"s": round(dt, 1), **st})
        LENT["s"] = 0
        pg.wait_for_timeout(4000)  # la réponse lente arrive (11 s), le service worker envoie « sob-new »
        tag_vis = pg.evaluate(ETAT)["tag"]
        ck("réseau lent : pas de rechargement intempestif tant que l'onglet est au premier plan", tag_vis == "t2", tag_vis)
        try:
            with pg.expect_navigation(timeout=10000): pg.evaluate(VIS, "hidden")
        except Exception as e: print("  (aucun rechargement :", str(e).splitlines()[0][:80], ")")
        pg.wait_for_timeout(1500); st = pg.evaluate(ETAT)
        ck("réseau lent : passé en arrière-plan, l'onglet se recharge seul sur la nouvelle version, progression intacte", st["tag"] == "t3" and st["xp"] == 4321 and st["app"], st)
        st = attend(pg, lambda s: s["caches"] == ["sobremesa-t3"])
        ck("réseau lent : un seul cache, celui de la nouvelle version", st["caches"] == ["sobremesa-t3"], st)
        # 4. publication incomplète : l'ancienne version reste en service
        publie("t4"); ico = os.path.join(SITE, "icon-512.png"); os.rename(ico, ico + ".x")
        pg.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();try{await r.update()}catch(e){}}"); pg.wait_for_timeout(4000)
        st = pg.evaluate(ETAT)
        n = pg.evaluate("async()=>{const o={};for(const k of await caches.keys())if(k.startsWith('sobremesa-'))o[k]=(await (await caches.open(k)).keys()).length;return o}")
        # un cache vide « sobremesa-t4 » peut subsister (caches.open précède addAll, qui échoue sans rien écrire) : il est supprimé à la publication suivante
        ck("publication incomplète : l'installation échoue, le cache en service reste complet, rien n'est écrit dans le nouveau", st["act"] and not st["wait"] and not st["inst"] and n.get("sobremesa-t3", 0) >= 7 and n.get("sobremesa-t4", 0) == 0, {"n": n, **st})
        c.set_offline(True); pg.reload(); pg.wait_for_timeout(2500); st = pg.evaluate(ETAT); c.set_offline(False)
        ck("publication incomplète : hors ligne, l'appli en service (t3) se recharge, progression intacte", st["tag"] == "t3" and st["app"] and st["xp"] == 4321, st)
        os.rename(ico + ".x", ico)
        # 5. publication corrigée : tout rentre dans l'ordre, un seul cache
        publie("t5"); pg.evaluate(VIS, "visible")
        st = attend(pg, lambda s: s["caches"] == ["sobremesa-t5"] and not s["inst"] and not s["wait"])
        ck("publication corrigée : nouvelle version installée, caches précédents (dont le vide) supprimés", st["caches"] == ["sobremesa-t5"], st)
        pg.reload(); pg.wait_for_timeout(2000); st = pg.evaluate(ETAT)
        ck("publication corrigée : page à jour, progression intacte", st["tag"] == "t5" and st["xp"] == 4321 and st["app"], st)
        ck("aucune erreur JavaScript", not errs, errs[:3])
        c.close(); b.close()
finally:
    srv.shutdown(); shutil.rmtree(SITE, ignore_errors=True)
print(sum(R), "/", len(R), "OK"); sys.exit(0 if all(R) else 1)
