# Premier lancement (05/12) : après la création du compte, 3 écrans — langue, niveau, objectif du jour — puis conseils ;
# rien n'avance seul (Continuer désactivé tant qu'aucune carte n'est choisie) ; objectif réglable ensuite dans le Profil.
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/premier_lancement.py [URL]
import sys
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8772/"
R=[]
def ck(n,c,i=""):
    R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:400],flush=True)
def nouveau(b,u,ui="fr"):
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":375,"height":667});pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)[:200]))
    if ui!="fr":pg.add_init_script(f"try{{localStorage.setItem('cast_ui','{ui}')}}catch(e){{}}")
    pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof save==='function'&&document.querySelector('.lmcta')",timeout=60000)
    pg.click(".lmcta");pg.wait_for_selector("#u");pg.fill("#u",u);pg.fill("#p","motdepasse1");pg.click("#go");pg.wait_for_selector(".obc",timeout=30000);pg.wait_for_timeout(300)
    return c,pg,er
st=lambda pg:pg.evaluate("()=>({lang:S.lang,lvl:S.lvl,goal:S.goal,ob:S.ob,steps:(document.querySelector('.obs')||{}).getAttribute?document.querySelector('.obs').getAttribute('aria-label'):'',h2:(document.querySelector('.obq h2')||{}).textContent,dis:(document.querySelector('.obq .btn')||{}).disabled,test:!!(R&&R.mode==='test')})")
with sync_playwright() as p:
    b=p.chromium.launch()
    c,pg,er=nouveau(b,"pl1")
    s=st(pg);ck("après l'inscription : écran langue (étape 2 sur 5), castillan présélectionné, Continuer actif",s["steps"]=="Étape 2 sur 5" and "langue" in s["h2"] and pg.locator(".obc button.on").count()==1 and not s["dis"],s)
    pg.locator(".obc button").nth(3).click();pg.get_by_role("button",name="Continuer",exact=True).click();pg.wait_for_timeout(400)
    s=st(pg);ck("Galego choisi : langue d'étude gl, écran niveau (étape 3), Continuer désactivé tant que rien n'est choisi",s["lang"]=="gl" and s["steps"]=="Étape 3 sur 5" and "Galego" in s["h2"] and s["dis"],s)
    pg.locator(".obc button").nth(0).click();ck("carte choisie : Continuer actif, rien n'avance seul",not st(pg)["dis"] and pg.locator(".obc button.on").count()==1)
    pg.get_by_role("button",name="Continuer",exact=True).click();pg.wait_for_timeout(400)
    s=st(pg);ck("« Je débute » : niveau 1, écran objectif (étape 4), bouton désactivé",s["lvl"]==1 and s["steps"]=="Étape 4 sur 5" and s["dis"],s)
    pg.locator(".obc button").nth(3).click();pg.get_by_role("button",name="C'est parti !",exact=True).click();pg.wait_for_timeout(400)
    s=st(pg);ck("objectif « Intensif » : 800 XP par jour (13/12 : ≈ 10 étapes), conseils (étape 5 sur 5)",s["goal"]==800 and s["steps"]=="Étape 5 sur 5",s)
    ck("objectif utilisé par l'appli (goal())",pg.evaluate("goal()")==800)
    pg.evaluate("()=>{tourEnd&&tourEnd(1);delete S.ob;save();setg('obj')}");pg.wait_for_timeout(500)
    ck("Paramètres › Objectif et rappel : réglage de l'objectif du jour, « Intensif » sélectionné",pg.locator(".obgs .chip.on").count()==1 and "Intensif" in pg.locator(".obgs .chip.on").inner_text())
    pg.locator(".obgs .chip").nth(0).click();pg.wait_for_timeout(200)
    ck("Paramètres : « Tranquille » → 150 XP, enregistré",pg.evaluate("S.goal")==150 and pg.locator(".obgs .chip.on").count()==1)
    ck("aucune erreur JS",not er,er);c.close()
    c,pg,er=nouveau(b,"pl2")
    pg.get_by_role("button",name="Continuer",exact=True).click();pg.wait_for_timeout(300);pg.locator(".obc button").nth(1).click()
    ck("« J'ai déjà des bases » : le bouton devient « Passer le test »",pg.locator(".obq .btn").inner_text().strip()=="Passer le test")
    pg.get_by_role("button",name="Passer le test",exact=True).click();pg.wait_for_timeout(500)
    ck("test de niveau lancé",st(pg)["test"])
    pg.evaluate("()=>{S.lvl=2;obNext()}");pg.wait_for_timeout(300)
    ck("après le test (« Commencer ») : écran objectif",st(pg)["steps"]=="Étape 4 sur 5" and not er,[st(pg),er]);c.close()
    c,pg,er=nouveau(b,"pl3","en")
    ck("interface en anglais : écran traduit",pg.locator(".obq h2").inner_text().strip()=="Which language do you want to learn?",pg.locator(".obq h2").inner_text());c.close()
    # profil existant : objectif par défaut inchangé (100 XP), « Sérieux » coché
    c=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":375,"height":667});pg=c.new_page();pg.goto(BASE+"index.html");pg.wait_for_function("()=>typeof save==='function'",timeout=60000)
    pg.evaluate("""async()=>{auth('reg');await new Promise(r=>setTimeout(r,200));document.getElementById('u').value='pl4';document.getElementById('p').value='motdepasse1';await sub('reg');await new Promise(r=>setTimeout(r,800));S.lvl=1;delete S.ob;delete S.goal;save();setg("obj")}""");pg.wait_for_timeout(500)
    ck("profil existant sans objectif : 500 XP, « Sérieux » coché",pg.evaluate("goal()")==500 and "Sérieux" in pg.locator(".obgs .chip.on").inner_text());c.close()
    b.close()
print(sum(R),"/",len(R),"OK");sys.exit(0 if all(R) else 1)
