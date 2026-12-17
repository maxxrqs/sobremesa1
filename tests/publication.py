# Contrôles de publication : lance la suite de non-régression complète avant un push sur main, puis résume.
# Démarre son propre serveur (tests/rangesrv.py) sur un port libre et passe son adresse à chaque test navigateur.
# Usage : python3 tests/publication.py [--rapide] [--seul nom1,nom2] [--sauf nom1,nom2]
#   --rapide : ne lance pas les tests les plus longs (mobile_n8 ≈ 35 min, path, c1_adaptatif, integres, e2e_correction, compat_profils, audio_cover_full)
#   Les journaux vont dans $TMPDIR/sobremesa-publication/<test>.log ; code de sortie 1 si un test échoue.
#   SOB_AXE=…/axe.min.js est transmis à c4_accessibilite et a11y_b (sans lui, c4_accessibilite échoue : il ne saute pas le contrôle axe).
# l3 et l4 arrêtent de force le processus d'un onglet : avec le Chromium complet, les onglets de même origine partagent ce processus
# et le test plante (« Target crashed », hors de toute régression) ; ils passent avec chrome-headless-shell (navigateur Playwright par défaut).
# Ce script ne modifie rien dans le dépôt (build_pwa.py --check vérifie sans écrire).
import sys,os,socket,subprocess,time,tempfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (nom, commande, URL ? « base » = adresse du serveur, « index » = adresse de index.html, None = sans URL, durée max en s)
SUITE=[
 ("reserves",["python3","tests/reserves.py"],None,120),
 ("build_check",["python3","build_pwa.py","--check"],None,300),
 ("build_pwa_test",["python3","tests/build_pwa_test.py"],None,600),
 ("eval.test",["node","tests/eval.test.js"],None,300),
 ("mascottes.test",["node","tests/mascottes.test.js"],None,60),
 ("adaptatif.test",["node","tests/adaptatif.test.js"],None,300),
 ("audio_cover",["python3","tests/audio_cover.py"],None,600),
 ("audio_cover_full",["python3","tests/audio_cover_full.py"],"base",1800),
 ("i18n_keys",["python3","tests/i18n_keys.py"],"base",900),
 ("listes",["python3","tests/listes.py"],"base",900),
 ("cecr_audit",["python3","tests/cecr_audit.py"],"index",900),
 ("path",["python3","tests/path.py"],"base",2400),
 ("prerequis",["python3","tests/prerequis.py"],"base",1200),
 ("pq_pre",["python3","tests/pq_pre.py"],"base",900),
 ("explications",["python3","tests/explications.py"],"base",900),
 ("exercices",["python3","tests/exercices.py"],"base",900),
 ("adaptation",["python3","tests/adaptation.py"],"base",900),
 ("carnet",["python3","tests/carnet.py"],"base",900),
 ("integres",["python3","tests/integres.py"],"base",2400),
 ("c1_adaptatif",["python3","tests/c1_adaptatif.py"],"base",2400),
 ("c2_exercices",["python3","tests/c2_exercices.py"],"base",1800),
 ("c3_parcours",["python3","tests/c3_parcours.py"],"base",900),
 ("c4_accessibilite",["python3","tests/c4_accessibilite.py"],"base",1800),
 ("a11y_b",["python3","tests/a11y_b.py"],"base",900),
 ("zoom_b",["python3","tests/zoom_b.py"],"base",600),
 ("mobile",["python3","tests/mobile.py"],"base",900),
 ("mobile_n8",["python3","tests/mobile_n8.py"],"base",3000),
 ("construis_c1",["python3","tests/construis_c1.py"],"base",900),
 ("ios",["python3","tests/ios.py"],"base",900),
 ("mic",["python3","tests/mic.py"],"base",900),
 ("pwa_carnet",["python3","tests/pwa_carnet.py"],"base",900),
 ("sw_maj",["python3","tests/sw_maj.py"],None,600),
 ("splash",["python3","tests/splash.py"],"base",600),
 ("l3",["python3","tests/l3.py"],"base",900),
 ("l4",["python3","tests/l4.py"],"base",900),
 ("idb",["python3","tests/idb.py"],"base",900),
 ("stockage",["python3","tests/stockage.py"],"base",900),
 ("sauvegarde",["python3","tests/sauvegarde.py"],"base",900),
 ("sauvegarde_auto",["python3","tests/sauvegarde_auto.py"],"base",900),
 ("onglets_fusion",["python3","tests/onglets_fusion.py"],"base",1200),
 ("compat_profils",["python3","tests/compat_profils.py"],None,2400),
 ("moteurs",["python3","tests/moteurs.py","--moteur","chromium"],"base",900),
 ("e2e_correction",["python3","tests/e2e_correction.py"],None,2400),
]
LONGS={"mobile_n8","path","c1_adaptatif","integres","e2e_correction","compat_profils","audio_cover_full"}
def arg(n):
    if n in sys.argv:i=sys.argv.index(n);return set(sys.argv[i+1].split(",")) if i+1<len(sys.argv) else set()
    return None
def libre():
    s=socket.socket();s.bind(("127.0.0.1",0));p=s.getsockname()[1];s.close();return p
def main():
    seul,sauf=arg("--seul"),arg("--sauf") or set()
    suite=[t for t in SUITE if (not seul or t[0] in seul) and t[0] not in sauf and not ("--rapide" in sys.argv and t[0] in LONGS)]
    out=os.path.join(tempfile.gettempdir(),"sobremesa-publication");os.makedirs(out,exist_ok=True)
    port=libre();srv=subprocess.Popen(["python3","tests/rangesrv.py",str(port),"."],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=f"http://127.0.0.1:{port}/";srv2=None
    # e2e_correction lit http://localhost:8772/ en dur : serveur de plus sur 8772 s'il est libre
    t=socket.socket()
    if t.connect_ex(("127.0.0.1",8772))!=0:srv2=subprocess.Popen(["python3","tests/rangesrv.py","8772","."],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    t.close();time.sleep(1.5)
    res=[]
    try:
        for nom,cmd,u,tmax in suite:
            c=cmd+([base] if u=="base" else [base+"index.html"] if u=="index" else [])
            t0=time.time();log=os.path.join(out,nom+".log")
            with open(log,"w") as f:
                try:rc=subprocess.run(c,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=tmax).returncode
                except subprocess.TimeoutExpired:rc="délai dépassé"
            last=""
            try:last=[l for l in open(log,encoding="utf-8",errors="replace").read().splitlines() if l.strip()][-1][:100]
            except Exception:pass
            ok=rc==0;res.append((nom,ok));print(f"{'OK  ' if ok else 'FAIL'} {nom:18s} {int(time.time()-t0):5d} s  {last}",flush=True)
    finally:
        srv.terminate()
        if srv2:srv2.terminate()
    ko=[n for n,ok in res if not ok]
    print(f"\n{len(res)-len(ko)}/{len(res)} tests réussis"+(f" — échecs : {', '.join(ko)} (journaux : {out})" if ko else ""))
    sys.exit(1 if ko else 0)
if __name__=="__main__":main()
