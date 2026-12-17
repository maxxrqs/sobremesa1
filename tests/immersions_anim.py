"""Animations des immersions : situations, scènes guidées et conversation libre.
L'IA est simulée ; aucune demande au relais réel. Appelé par le banc des navigateurs."""
def run_immersions(b, base, ck):
    ctx=b.new_context(locale="fr-FR",viewport={"width":360,"height":640},service_workers="block")
    pg=ctx.new_page();err=[]
    pg.on("pageerror",lambda e:err.append(str(e)))
    pg.on("console",lambda e:err.append(e.text) if e.type=="error" and "Sobremesa · immersion" in e.text else None)
    pg.goto(base+"index.html")
    pg.wait_for_function("typeof smTalkUpdate==='function' && typeof cvStart==='function'")
    pg.evaluate("""()=>{S.ob=0;S.lang='es';S.cvAuto=0;build();S.sr={};FX.play=()=>{};FX.confetti=()=>{};aud=()=>{};cvPlay=()=>{};axPre=()=>{};axUnlock=()=>{};}""")
    def shot():
        pg.wait_for_function("""()=>{const c=document.getElementById('smTalkCanvas');return c&&c.width>0&&c.getContext('2d').getImageData(5,5,1,1).data[3]>0}""")
        return pg.evaluate("""()=>{const c=document.getElementById('smTalkCanvas');return {...c.dataset,hash:c.toDataURL(),w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight}}""")
    for hero in ("gecko","toro","lora"):
        pg.evaluate("m=>{S.mas=m;scnStart(0)}",hero)
        a=shot()
        pg.evaluate("()=>scnAns(SC.o.indexOf(SC.g))");z=shot()
        pg.evaluate("()=>{SC.n=1;scnShow()}")
        bb=shot();pg.wait_for_timeout(250);bc=shot()
        ck("Immersion : "+hero+" — café, réaction et progression animées",a["hero"]==hero and a["place"]=="cafe" and z["phase"]=="react" and bb["step"]=="1" and a["prop"]!=bb["prop"] and bb["hash"]!=bc["hash"] and bb["w"]<=360)
    pg.evaluate("()=>{imStart('a1mercado')}")
    a=shot();pg.evaluate("()=>{if(IM.cur.k==='R')imR(IM.opts.indexOf(IM.cur.g));else {IM.typed=true;imDraw();document.getElementById('ti').value=IM.cur.m;imW()}}");z=shot()
    ck("Immersion : scène adaptative, correction et écran mobile",a["place"]=="market" and z["phase"]=="react" and z["w"]<=360 and z["h"]<=640)
    pg.evaluate("()=>imQuit()")
    pg.evaluate("""()=>{window.TA_={r:"¡Hola!",tr:"Salut !"};TSAMP=async()=>({text:JSON.stringify({...TA_,fix:"",why:"",hints:["Sí","No","Vale"]})});CVGOFF=0;CVLEG=0;cvStart('libre')}""")
    pg.wait_for_function("CV&&!CV.busy");a=shot()
    for lang,phrase,answer,translation,place in [
      ("es","Me gusta ir a la playa","¿Te gusta la playa?","Tu aimes la plage ?","beach"),
      ("es","Me gusta leer libros","¿Qué libros lees?","Quels livres lis-tu ?","library"),
      ("ca","M'agrada la platja","T'agrada la platja?","Tu aimes la plage ?","beach"),
      ("va","M'agrada llegir llibres","Quins llibres lliges?","Quels livres lis-tu ?","library"),
      ("gl","Gústame ir á praia","Gústache a praia?","Tu aimes la plage ?","beach"),
      ("eu","Liburuak irakurtzea gustatzen zait","Zein liburu irakurtzen duzu?","Quels livres lis-tu ?","library"),
    ]:
        pg.evaluate("""([l,t,r,tr])=>{if(S.lang!==l){S.lang=l;build()}TA_={r,tr};document.getElementById('cvin').value=t;cvSend()}""",[lang,phrase,answer,translation])
        pg.wait_for_function("CV&&!CV.busy");z=shot()
        ck("Immersion libre : "+lang+" suit "+place,z["place"]==place and z["w"]<=360 and pg.locator("#cvin").is_visible())
    pg.evaluate("()=>cvQuit()")
    ck("Immersion : toile retirée en quittant",pg.locator("#smTalkCanvas").count()==0)
    pg.emulate_media(reduced_motion="reduce");pg.evaluate("()=>scnStart(0)");a=shot();pg.wait_for_timeout(250);z=shot()
    ck("Immersion : préférence mouvement réduit respectée",a["hash"]==z["hash"])
    ck("Immersion : aucune erreur JS ou de rendu",not err,err[:4])
    ctx.close()

if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    import sys
    results=[]
    def ck(name,ok,details=""):
        results.append(bool(ok));print("OK" if ok else "FAIL",name,details if not ok else "",flush=True)
    with sync_playwright() as p:
        b=p.chromium.launch();run_immersions(b,sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8772/",ck);b.close()
    sys.exit(0 if all(results) else 1)
