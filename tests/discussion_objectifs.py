# Discussion libre reliée aux points faibles (13/12).
# Vérifie, dans les 5 langues : choix de 3-4 notions fragiles du carnet adaptées à la scène et au niveau ; ligne d'objectifs
# dans l'invite (seulement les objectifs restants) ; repérage local prudent (écrit seul = preuve cvG, idée cliquée / corrigé /
# repris de la mascotte = aucune preuve, jamais de transfert) ; bilan réel (plus de « 4/4 ») ; repli si le relais refuse
# la ligne d'objectifs (400) ; carnet vide = discussion inchangée. L'IA est simulée (aucun appel réel).
# Usage : python3 tests/rangesrv.py 8772 .  puis  python3 tests/discussion_objectifs.py http://127.0.0.1:8772/ [page]
import sys,os
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/"
PAGE=sys.argv[2] if len(sys.argv)>2 else "index.html"
src=open(os.path.join(os.path.dirname(__file__),"integration_parcours.py")).read();i=src.index('H=r"""')+6;H=src[i:src.index('"""',i)]
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:700],flush=True)
# IA simulée : rejoue les réponses de window.AI_ (r, fix), note les invites ; refuse la ligne d'objectifs si window.NOG_
FAKE=r"""()=>{window.PR_=[];window.AI_=[];window.NOG_=0;
 TSAMP=async(p,o)=>{PR_.push(p);if(NOG_&&p.includes("Learning goals:"))throw{code:"http400"};const a=AI_.shift()||{r:"¿Y qué más?",fix:""};
  return{text:JSON.stringify({r:a.r,tr:"(trad)",fix:a.fix||"",why:a.fix?"raison":"",hints:a.hints||["Sí","No","Vale"]})}};
 CVGOFF=0;CVLEG=0}"""
# carnet : n notions fragiles (ratées, palier 1) du thème « nourriture » et autant hors thème, au niveau actuel
SEEDC=r"""([lang,lvl])=>{SEED_(5);CLR_(lang,lvl);const t=dayN(),FM=p2Fld(lang),ix=mkIdx(),food=[],other=[];
 for(const w of ALL){const k=w[0];if(!k||S.sr[k]||(w[2]||1)>lvl)continue;const f=cvGForm(k);if(!cvGOk(f)||!sitNo(lang,f).includes(k))continue;const fs=FM.get(k);
  if(fs&&fs.has("food")){if(food.length<4)food.push(k)}else if(!fs&&other.length<4)other.push(k);if(food.length>=4&&other.length>=4)break}
 other.concat(food).forEach(k=>S.sr[k]={b:0,d:t,p:1,m:1,c:[1,0,0,0],n:3,k:2,s:t-1});
 return{food,other}}"""
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(service_workers="block",locale="fr-FR");pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)))
  pg.goto(BASE+PAGE);pg.wait_for_timeout(2500)
  pg.evaluate("()=>{try{FX.play=()=>{};FX.confetti=()=>{};speak=()=>{};aud=()=>{};axPre=()=>{};cvPlay=()=>{};S.ob=0;S.cvAuto=0}catch(e){}}");pg.evaluate(H)
  wait=lambda:pg.wait_for_function("()=>CV&&!CV.busy",timeout=8000)
  for l in ["es","ca","va","gl","eu"]:
    for lv in [2,4]:
      pg.evaluate(FAKE);sd=pg.evaluate(SEEDC,[l,lv])
      pg.evaluate("()=>cvStart('cafe')");wait()
      g=pg.evaluate("()=>({G:CV.goals.map(g=>({k:g.k,f:g.f,g:g.g})),p:PR_[0]||'',ui:(document.getElementById('cvgo')||{}).textContent||''})")
      ks=[x["k"] for x in g["G"]];n=3 if lv<=2 else 4
      ck(f"{l} niv {lv} : {len(ks)} objectifs ({', '.join(x['f'] for x in g['G'])}), tous fragiles",len(ks)==min(n,len(sd["food"])+len(sd["other"])) and all(k in sd["food"]+sd["other"] for k in ks),[g,sd])
      if not ks:continue
      ck(f"{l} niv {lv} : la scène « café » privilégie le thème nourriture",sum(k in sd["food"] for k in ks)>=min(len(sd["food"]),len(ks)),[ks,sd])
      ck(f"{l} niv {lv} : invite avec les objectifs, panneau affiché",all("«"+x["f"]+"»" in g["p"] for x in g["G"]) and "Learning goals:" in g["p"] and all(x["f"] in g["ui"] for x in g["G"]),g)
      k0,k1,k2=ks[0],ks[1],ks[2] if len(ks)>2 else None;f0,f1=g["G"][0]["f"],g["G"][1]["f"]
      # 1) dit seul au micro, sans correction → preuve (palier « produit avec appui ») ; jamais de transfert
      r=pg.evaluate("""([k,f])=>{const e0=JSON.parse(JSON.stringify(S.sr[k]));AI_.push({r:"Perfecto."});cvSend(f,1);return e0}""",[k0,f0]);wait()
      a=pg.evaluate("([k])=>({e:S.sr[k],st:CV.goals.find(g=>g.k===k).st,p:cvPrompt(0)})",[k0])
      ck(f"{l} niv {lv} : « {f0} » dit seul au micro → employé, preuve au carnet",a["st"]=="ok" and a["e"]["n"]==r["n"]+1 and (a["e"]["c"][1]>r["c"][1] or a["e"]["p"]>r["p"]),[r,a["e"],a["st"]])
      ck(f"{l} niv {lv} : aucun transfert pour un objectif montré",not a["e"].get("tq") and not a["e"].get("t"),a["e"])
      ck(f"{l} niv {lv} : l'objectif employé sort de l'invite suivante","«"+f0+"»" not in a["p"] and "«"+f1+"»" in a["p"],a["p"][-900:])
      # 2) corrigé par l'IA → aucune preuve
      r=pg.evaluate("""([k,f])=>{const n=S.sr[k].n;AI_.push({r:"Vale.",fix:f+" bien"});document.getElementById('cvin').value=f;cvSend();return n}""",[k1,f1]);wait()
      a=pg.evaluate("([k])=>({n:S.sr[k].n,st:CV.goals.find(g=>g.k===k).st})",[k1])
      ck(f"{l} niv {lv} : « {f1} » corrigé par l'IA → aucune preuve",a["st"]=="fix" and a["n"]==r,a)
      if k2:
        f2=g["G"][2]["f"]
        # 3) idée cliquée → rien ; 4) repris d'une réplique de la mascotte → « repris », aucune preuve
        r=pg.evaluate("""([k,f])=>{const n=S.sr[k].n;CV.hints=[f];AI_.push({r:"Muy bien: "+f+"."});cvSend(f);return n}""",[k2,f2]);wait()
        a=pg.evaluate("([k])=>({n:S.sr[k].n,st:CV.goals.find(g=>g.k===k).st})",[k2])
        ck(f"{l} niv {lv} : idée cliquée → aucune preuve",a["st"]=="" and a["n"]==r,a)
        pg.evaluate("""([f])=>{AI_.push({r:"Vale."})}""",[f2])
        pg.evaluate("""([f])=>{const i=document.getElementById('cvin');i.value=f;cvSend()}""",[f2]);wait()
        a=pg.evaluate("([k])=>({n:S.sr[k].n,st:CV.goals.find(g=>g.k===k).st})",[k2])
        ck(f"{l} niv {lv} : repris de la réplique de la mascotte → « repris », aucune preuve",a["st"]=="rep" and a["n"]==r,a)
      # bilan
      e=pg.evaluate("()=>{cvEnd();return{b:document.querySelector('.end .big').textContent,t:document.querySelector('.end').textContent}}")
      ck(f"{l} niv {lv} : bilan réel « {e['b']} » (plus de 4/4)",e["b"]==f"1/{len(ks)}" and f0 in e["t"],e)
  # repli : le relais en ligne refuse la ligne d'objectifs (400) → même conversation sans objectifs envoyés, bilan local conservé
  pg.evaluate(FAKE);pg.evaluate(SEEDC,["es",2]);pg.evaluate("()=>{NOG_=1;cvStart('cafe')}");wait()
  a=pg.evaluate("()=>({n:PR_.length,last:PR_[PR_.length-1],g:CV.goals.length,leg:CVLEG,off:CVGOFF,err:CV.err,m:CV.msgs.length})")
  ck("relais pas encore redéployé (400) : conversation sans ligne d'objectifs, invite actuelle (pas l'ancienne), objectifs gardés",a["n"]==2 and "Learning goals:" not in a["last"] and '"why"' in a["last"] and a["g"]>=3 and a["leg"]==0 and a["off"]==1 and not a["err"],a)
  pg.evaluate("()=>cvQuit()")
  # carnet vide : discussion inchangée
  pg.evaluate(FAKE);pg.evaluate("()=>{CLR_('es',2);cvStart('cafe')}");wait()
  a=pg.evaluate("()=>({g:CV.goals.length,p:PR_[0],ui:document.getElementById('cvgo').innerHTML})")
  ck("carnet vide : aucun objectif, invite et écran inchangés",a["g"]==0 and "Learning goals" not in a["p"] and a["ui"]=="",a)
  pg.evaluate("()=>cvQuit()")
  # mode guidé : jamais d'objectifs ; bilan = nombre d'échanges
  pg.evaluate(FAKE);pg.evaluate(SEEDC,["es",2]);pg.evaluate("()=>{cvStart('libre',1)}");wait()
  for _ in range(4):
    pg.evaluate("()=>cvSend(CV.hints[0])");wait()
  e=pg.evaluate("()=>{const g=CV.goals.length,p=PR_.some(x=>x.includes('Learning goals'));cvEnd();return{g,p,b:document.querySelector('.end .big').textContent}}")
  ck("mode guidé : aucun objectif, bilan = 4 échanges",e["g"]==0 and not e["p"] and e["b"]=="4",e)
  # interface traduite (en)
  pg.evaluate("async()=>{UI='en';await trLoad('en')}");pg.evaluate(FAKE);pg.evaluate(SEEDC,["es",2]);pg.evaluate("()=>cvStart('cafe')");wait()
  pg.evaluate("()=>{AI_.push({r:'Ok'});cvSend('hola')}");wait()
  t=pg.evaluate("()=>document.getElementById('cvgo').textContent")
  ck("interface anglaise : panneau d'objectifs traduit",("Goals: work them into the conversation" in t and "Finish and see the summary" in t),t)
  ck("aucune erreur de page",not er,er[:3])
  b.close()
print(f"{sum(R)}/{len(R)}");sys.exit(0 if all(R) else 1)
