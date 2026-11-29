# Rangs précalculés par build_pwa.py (bloc PQPRE de index.html) : preuve d'identité avec le calcul dans l'appli.
# La même page index.html est ouverte deux fois : A avec ses rangs précalculés, B avec le bloc remis à null (calcul dans l'appli).
# Pour chaque langue (5), chaque niveau (5) et chaque langue d'interface, caches vidés :
#   - le parcours complet (pathPlanMain, situations placées comprises), l'index pqKn, la mise en place des situations et leurs rangs
#     sont sérialisés à l'identique (ordre des clés, des tableaux et des ensembles, Infinity, références partagées) puis comparés octet par octet ;
#   - A doit avoir réellement utilisé le précalcul, B jamais.
# Vérifie aussi que build_pwa.py --check refuse un précalcul obsolète (castellano.html ou tr/*.json modifié).
# Usage : python3 tests/pq_pre.py [url_base]   (serveur : python3 tests/rangesrv.py 8772 .)
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8772/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []
def ck(n, c, info=""):
    R.append(bool(c)); print(("OK  " if c else "FAIL"), n, ("" if c else str(info)[:500]), flush=True)

SER = r"""async(a)=>{
  /* sérialisation stricte : ordre conservé, Set/Map distingués, Infinity/NaN/undefined explicites, références partagées numérotées */
  const ser=root=>{const seen=new Map();let n=0;const f=v=>{
    if(v===undefined)return"u";if(v===null)return"n";const t=typeof v;
    if(t==="number")return Number.isNaN(v)?"NaN":v===Infinity?"+I":v===-Infinity?"-I":Object.is(v,-0)?"-0":"#"+v;
    if(t==="string")return JSON.stringify(v);if(t==="boolean")return v?"T":"F";if(t==="function")return"fn:"+v.name;
    if(t!=="object")return t;if(seen.has(v))return"@"+seen.get(v);seen.set(v,n++);
    if(Array.isArray(v))return"["+v.map(f).join(",")+"]";
    if(v instanceof Set)return"Set{"+[...v].map(f).join(",")+"}";
    if(v instanceof Map)return"Map{"+[...v].map(([k,x])=>f(k)+"=>"+f(x)).join(",")+"}";
    if(v instanceof RegExp)return"re:"+v;
    return"{"+Object.keys(v).map(k=>JSON.stringify(k)+":"+f(v[k])).join(",")+"}"};return f(root)};
  const cold=()=>{for(const k in PQ)delete PQ[k];for(const k in PQSRC)delete PQSRC[k];PLC=null;for(const k in SITLAY)delete SITLAY[k];
    for(const l of Object.keys(LANGS))immP(l).forEach(s=>{delete s.rk})};
  let pre=0,sit=0;const P0=pqPreR,S0=sitPreR;
  window.pqPreR=pd=>{const r=P0(pd);if(r)pre++;return r};window.sitPreR=s=>{const r=S0(s);if(r!=null)sit++;return r};
  const out={};
  for(const u of a.uis){await trLoad(u);UI=u;
    for(const l of a.langs)for(let L=1;L<=5;L++){
      S.lang=l;S.lvl=L;S.pth={};S.pmv={};S.rat={};S.rq={};S.md={};build();cold();pre=0;sit=0;
      const pl=pathPlanMain(),pd=pqData(),lay=sitLayout(l),rks=immP(l).map(s=>[s.id,sitRk(s)]),kn=pqKn(pd,L,pqEnd(L));
      const txt=ser({pl,ix:pd.ix,lay,rks,kn});
      out[u+"|"+l+"|"+L]={n:txt.length,pre,sit,steps:pl.flat.length}
      const h=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(txt));
      out[u+"|"+l+"|"+L].h=[...new Uint8Array(h)].map(b=>b.toString(16).padStart(2,"0")).join("")}}
  return out}"""

def run(pg, url, uis):
    pg.goto(url); pg.wait_for_function("typeof pqIxR==='function'&&typeof LANGS==='object'", timeout=30000); pg.wait_for_timeout(800)
    return pg.evaluate(SER, {"uis": uis, "langs": ["es", "va", "ca", "gl", "eu"]})

idx = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
m = re.search(r'<script id="pq-pre">var PQPRE=(.*?)</script>', idx, re.S)
ck("index.html contient les rangs précalculés", m and m.group(1) != "null")
UIS = ["fr", "en", "de", "it", "pt"]
with sync_playwright() as p:
    b = p.chromium.launch()
    res = {}
    for tag, strip in (("A", False), ("B", True)):
        c = b.new_context(locale="fr-FR", service_workers="block"); pg = c.new_page()
        if strip:
            def hb(route):
                r = route.fetch(); body = r.text()
                body2 = re.sub(r'<script id="pq-pre">var PQPRE=.*?</script>', '<script id="pq-pre">var PQPRE=null</script>', body, count=1, flags=re.S)
                route.fulfill(response=r, body=body2)
            pg.route(BASE + "index.html", hb)
        res[tag] = run(pg, BASE + "index.html", UIS); c.close()
    b.close()
A, B = res["A"], res["B"]
ck("mêmes combinaisons calculées (5 interfaces × 5 langues × 5 niveaux)", sorted(A) == sorted(B) and len(A) == 125, (len(A), len(B)))
diff = [k for k in A if A[k]["h"] != B[k]["h"] or A[k]["n"] != B[k]["n"]]
ck("parcours, index, situations : sérialisations identiques octet par octet (sha256)", not diff, diff[:10])
ck("A a utilisé le précalcul partout (index et situations)", all(A[k]["pre"] >= 1 and A[k]["sit"] >= 1 for k in A),
   [(k, A[k]["pre"], A[k]["sit"]) for k in A if not (A[k]["pre"] >= 1 and A[k]["sit"] >= 1)][:10])
ck("B n'a jamais utilisé le précalcul", all(B[k]["pre"] == 0 and B[k]["sit"] == 0 for k in B))
print("exemple :", "fr|es|1", A["fr|es|1"], flush=True)

# --check : un précalcul obsolète est refusé ; la reconstruction le régénère
SCRIPT = os.path.join(ROOT, "build_pwa.py")
def chk(d, *args):
    r = subprocess.run([sys.executable, "-B", SCRIPT, "--root", d, *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()
t = tempfile.mkdtemp()
try:
    for f in ("castellano.html", "index.html", "sw.js", "config.js", "shim.js"):
        shutil.copy(os.path.join(ROOT, f), t)
    shutil.copytree(os.path.join(ROOT, "tr"), os.path.join(t, "tr"))
    rc, o = chk(t, "--check"); ck("--check : copie à jour acceptée", rc == 0, o)
    src = open(os.path.join(t, "castellano.html"), encoding="utf-8").read()
    # première phrase du castillan (« Me llamo Max », rang connu) : un mot jamais enseigné la rend inaccessible (rang Infinity, codé -1)
    src2 = src.replace("\n1|Je m'appelle Max|Me llamo Max|", "\n1|Je m'appelle Max|Me llamo Max xyzzy|", 1)
    ck("modification de contenu préparée (une phrase changée)", src2 != src and src.count("\n1|Je m'appelle Max|Me llamo Max|") == 1)
    open(os.path.join(t, "castellano.html"), "w", encoding="utf-8", newline="").write(src2)
    rc, o = chk(t, "--check"); ck("--check : contenu modifié → précalcul obsolète refusé (code 1)", rc == 1 and "obsol" in o, o)
    rc, o = chk(t, "--index-only"); ck("reconstruction après modification", rc == 0, o)
    rc, o = chk(t, "--check"); ck("--check : précalcul régénéré accepté", rc == 0, o)
    new = open(os.path.join(t, "index.html"), encoding="utf-8").read()
    hn = json.loads(re.search(r'var PQPRE=(.*?)</script>', new, re.S).group(1))["h"]
    ho = json.loads(m.group(1))["h"]
    ck("empreinte du précalcul changée après modification du contenu", hn != ho)
    PO, PN = json.loads(m.group(1)), json.loads(re.search(r'var PQPRE=(.*?)</script>', new, re.S).group(1))
    kes = [k for k in PO["r"] if k.startswith("es|") and k.endswith("|fr")]
    ck("rangs régénérés : la phrase modifiée passe d'un rang connu à « jamais enseignée »",
       len(kes) == 1 and PO["r"][kes[0]]["ph"][0] >= 0 and PN["r"][kes[0]]["ph"][0] == -1,
       (kes, kes and PO["r"][kes[0]]["ph"][0], kes and PN["r"].get(kes[0], {}).get("ph", [None])[0]))
    trf = os.path.join(t, "tr", "en.json"); j = open(trf, encoding="utf-8").read()
    open(trf, "w", encoding="utf-8").write(j + "\n")
    rc, o = chk(t, "--check"); ck("--check : traduction d'interface modifiée → précalcul obsolète refusé", rc == 1 and "obsol" in o, o)
    idx2 = re.sub(r'var PQPRE=.*?</script>', 'var PQPRE=null</script>', new, count=1, flags=re.S)
    open(os.path.join(t, "index.html"), "w", encoding="utf-8", newline="").write(idx2)
    rc, o = chk(t, "--check"); ck("--check : précalcul absent refusé", rc == 1 and "absent" in o, o)
finally:
    shutil.rmtree(t, ignore_errors=True)
print(f"{sum(R)} / {len(R)} OK")
sys.exit(0 if all(R) else 1)
