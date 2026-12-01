# « Construis » (build) au C1 sur petit écran (360 × 640) : avant réponse, la consigne, les tuiles et « Vérifier » tiennent à l'écran.
# Défaut du 30/11/2026 : avec une phrase de 12 mots ou plus (5 rangées de tuiles) et une consigne de 4 lignes, « Vérifier » dépassait
# de 4 px (7 cas sur 1 670 phrases C1 × 5 langues × 2 interfaces, davantage selon l'ordre tiré) ; tests/mobile_n8.py ne le voyait qu'au hasard du tirage.
# Ici : toutes les phrases C1 de 12 mots ou plus, dans les 5 langues, interfaces fr et en, tuiles dans l'ordre inverse et dans
# 8 ordres pseudo-aléatoires fixes (le nombre de rangées dépend de l'ordre : un tirage pouvait en donner 6 et dépasser de 38 px).
# Usage : python3 tests/construis_c1.py [URL]   (index.html est ajouté à l'URL)
import sys
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8772/"
R = []
def ck(n, c, i=""):
    R.append(bool(c)); print("OK  " if c else "FAIL", n, "" if c else str(i)[:600], flush=True)
SRC = open(__file__.replace("construis_c1.py", "mobile_n8.py"), encoding="utf-8").read()
ME = SRC.split('ME="""')[1].split('"""')[0]  # même mesure que tests/mobile_n8.py
LIST = """([L,nv,U])=>{UI=U;S.lang=L;S.lvl=nv;S.mute=true;build();xens();R={mode:'lesson',t:'Mélange',n:3,ok:2,xp:20,hist:[],tot:10};
 const cap=CAPW.c[lvC()];return PH.map((x,i)=>[i,x]).filter(([i,x])=>(x[2]||1)<=lv()&&nwd(x)<=cap&&x[0].split(' ').length>=12).map(([i])=>i)}"""
SHOW = """([i,g])=>{const x=PH[i];let q=null;for(let k=0;k<40&&(!q||q.ty!=='build');k++){try{q=mkQ0('build',0)}catch(e){}}
 const t=x[0].split(' ').reverse();let s=g*7919+i;for(let k=t.length-1;g&&k>0;k--){s=(s*1103515245+12345)%2147483648;const j=s%(k+1);[t[k],t[j]]=[t[j],t[k]]}
 R.q={...q,es:x[0],fr:x[1],say:x[0],sol:x[0]+' = '+x[1],toks:t,cur:[]};show();scrollTo(0,0);return x[0]}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": 360, "height": 640}, is_mobile=True, has_touch=True); pg = c.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL + "index.html"); pg.wait_for_timeout(2500)
    n = 0; bad = []; mx = 0
    for U in ["fr", "en"]:
        for L in ["es", "ca", "va", "gl", "eu"]:
            for i in pg.evaluate(LIST, [L, 5, U]):
                for g in range(9):  # 0 : ordre inverse ; 1–8 : ordres mélangés fixes
                    es = pg.evaluate(SHOW, [i, g]); m = pg.evaluate(ME); n += 1; mx = max(mx, m["lowest"])
                    if m["lowest"] > m["ih"] or m["hs"] > 0: bad.append((U, L, g, m["lowest"], es[:50]))
    ck(f"{n // 9} phrases C1 de 12 mots ou plus × 9 ordres des tuiles = {n} cas (5 langues, interfaces fr et en)", n >= 450, n)
    ck(f"avant réponse, « Vérifier » et les tuiles tiennent dans 640 px (point le plus bas : {mx} px), sans débordement horizontal", not bad, bad[:6])
    ck("aucune erreur JavaScript", not errs, errs[:3])
    b.close()
print(sum(R), "/", len(R), "OK"); sys.exit(0 if all(R) else 1)
