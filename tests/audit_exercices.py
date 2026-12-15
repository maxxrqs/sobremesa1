# Audit exhaustif des exercices (15/12, demande de Max : « pas une seule faute d'énoncé »).
# Chaque question est réellement générée par l'appli, affichée (DOM), puis la bonne réponse est donnée (clic ou saisie) :
#  - toutes les étapes du parcours (nouveautés, révisions, rappel de mémoire, bilans, mises en situation « z », tâches finales),
#    test de passage, situations (réponse à choisir et à écrire) ; 5 langues étudiées × A1–C1 ; apprenant avancé et débutant ;
#    interfaces fr (tout) + en, de, it, pt (A1, B1, C1) ;
#  - contrôles : consigne « gras » avec un gras qui n'est pas la phrase entière, consigne « manquant / complète » avec un trou,
#    aucun jeton brut (undefined, {0}, &lt;…), options non vides et sans doublon, bonne réponse présente et acceptée (rappel compris),
#    aucun intrus synonyme ou autre sens du mot, consigne « mot » sans phrases dans les options, options de même forme
#    (ni majuscule ni point final qui désigne la réponse, pas de mot seul parmi des phrases), ¿ ¡ en castillan, espacements,
#    texte entendu jamais affiché avant la réponse, aucun texte répété, aucun texte d'interface non traduit, scènes guidées.
# Usage : python3 tests/rangesrv.py 8774 .  puis  python3 tests/audit_exercices.py [URL] [--rapide]
#   --seul=es:1:a:fr,gl:3:d:de : seulement ces lots (a = apprenant avancé, d = débutant).
#   --rapide : 3 questions par étape et interfaces étrangères en A1 seulement (≈ 10 min au lieu de ≈ 30).
import sys,json,re,collections,unicodedata
from playwright.sync_api import sync_playwright
A=[a for a in sys.argv[1:] if not a.startswith("--")]
BASE=(A[0] if A else "http://127.0.0.1:8774/").rstrip("/")+"/castellano.html"
RAP="--rapide" in sys.argv
H=r"""(()=>{
window.SEED_=s=>{let a=s>>>0;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
try{FX.play=()=>{}}catch(e){}speak=()=>{};aud=()=>{};try{axPre=()=>{}}catch(e){}
gdCard=(a,b,c,d,cb)=>{try{cb()}catch(e){window.__E.push('gdCard '+e)}};discShow=(di,cb)=>{try{cb()}catch(e){window.__E.push('disc '+e)}};
lsnGate=()=>false;xcOffer=()=>false;adCons=()=>false;
window.__E=[];const F0=fin;fin=function(g,...a){window.__good=g;return F0.apply(this,[g,...a])};
window.MISS=new Set();const G0=gl;
window.PROF_=(l,L,full)=>{SEED_(L*7+l.length);S.lang=l;S.lvl=L;S.ob=0;PLC=null;build();XDIRTY=1;xens();try{MKDC.clear()}catch(e){}S.sr={};S.sc={};S.mi={};S.ds={};S.pth={};S.cns={};S.pa={};S.rq={};
 if(full){const t=dayN(),E0={b:1,d:t+3,p:2,m:1,c:[1,1,0,0],n:3,k:0,s:t-2};
  ALL.concat(LP).filter(w=>(w[2]||1)<=L).forEach(w=>{S.sc[w[0]]=2;S.sr[w[0]]={...E0}});XP.filter(x=>x.l<=L).forEach(x=>S.sr['e:'+x.e]={...E0});
  EQ.filter(x=>x.l<L).forEach(x=>S.sr['q:'+x.k]={...E0});Object.keys(VD[l]||{}).filter(v=>vLvl(l,v)<=L).forEach(v=>{S.sc[v]=1;S.sr['v:'+v]={...E0}})}
 S.pthAll=1;PLC=null};
const txt=e=>e?e.innerText.replace(/\s+/g,' ').trim():'';
window.UNT_=qe=>{const NUM=/\d+(?:[.,]\d+)?/g,D=TR[UI]||{},V=window.__vals||(window.__vals=new Set(Object.values(D).map(x=>String(x).trim()))),o=[];
 const look=c=>{c=c.trim();if(c.length<2||!/[A-Za-zÀ-ÿ]/.test(c))return true;return D[c]!=null||D[c.replace(NUM,'#')]!=null||V.has(c)};
 const walk=n=>{if(n.nodeType===3){if(n.parentNode.closest('[translate="no"]'))return;const t=n.nodeValue.replace(/\s+/g,' ').trim();if(t&&!look(t))o.push(t);return}
  if(n.nodeType!==1||n.getAttribute('translate')==='no')return;['placeholder','aria-label','title'].forEach(a=>{if(n.hasAttribute(a)&&!look(n.getAttribute(a)))o.push('@'+n.getAttribute(a))});n.childNodes.forEach(walk)};walk(qe);return o};
window.WM_=null;window.SYN_=q=>{if(!q||!q.w||!Array.isArray(q.o))return null;if(!WM_){WM_=new Map();ALL.concat(LP).forEach(w=>{if(w&&w[0]){const a=WM_.get(w[0])||[];a.push(w);WM_.set(w[0],a)}})}
 const w=q.w,o=[],fr=["es2fr","ctxC"].includes(q.ty),es=["listen","fr2es","pic"].includes(q.ty);if(!fr&&!es)return null;
 for(const op of q.o){if(String(op)===String(q.g))continue;if(fr){if(gOv(op,w[1]))o.push('=sens '+op);if((WM_.get(w[0])||[]).some(x=>gOv(x[1],op)))o.push('autre sens '+op)}
  else if(q.ty!=="pic"){if((WM_.get(op)||[]).some(x=>gOv(x[1],w[1])))o.push('synonyme '+op);if(tC(op)===tC(w[0]))o.push('même mot '+op)}}return o.length?o:null};
window.SNAP_=(meta)=>{const qe=document.querySelector('#app .q');if(!qe)return null;const q=R.q||{};
 const h2=qe.querySelector('h2');
 return Object.assign({},meta,{ty:q.ty,rc:!!q.rc,h:h2?h2.innerHTML:'',ht:txt(h2),hc:h2?(()=>{const c=h2.cloneNode(true);c.querySelectorAll('.w,[translate="no"],.spk,.skl,.sub,.txt').forEach(e=>e.remove());return c.textContent.replace(/\s+/g,' ').trim()})():'',all:txt(qe),
  opts:[...qe.querySelectorAll('.opt')].map(txt),bold:[...qe.querySelectorAll('b,strong')].map(txt),blank:/_{2,}|…|\.\.\./.test(txt(qe))||!!qe.querySelector('.blank,.nxblank,input'),
  g:q.g==null?null:String(q.g),o:q.o||null,say:q.say||null,es:q.es||null,fr:q.fr||null,acc:q.acc||null,sol:q.sol||null,w:q.w||null,key:q.key||null,txt:typeof q.txt==='string'?q.txt:null,p:q.p||null,tn:[...qe.querySelectorAll('[translate="no"]')].map(txt).filter(Boolean),untr:UI!=='fr'?UNT_(qe):[],syn:SYN_(q),pn:Array.isArray(q.o)?q.o.filter(x=>typeof x==='string'&&/^\p{Lu}/u.test(x)&&zsCase(['',x,''])===x):[],it:q.it?JSON.stringify(q.it).slice(0,1500):null})};
/* réponse juste acceptée ? */
window.ANS_=()=>{const q=R.q;if(!q)return null;window.__good=undefined;
 try{if(Array.isArray(q.o)&&q.g!=null){const N=x=>String(x).replace(/[’‘]/g,"'").replace(/\s+/g,' ').trim(),bs=[...document.querySelectorAll('#app .q .opt')].filter(e=>!/ans\(-1\)/.test(e.getAttribute('onclick')||''));if(bs.length){const b=bs.find(e=>N(e.innerText)===N(String(q.g).replace(/<[^>]+>/g,'')))||(bs.length===q.o.length?bs[q.o.indexOf(q.g)]:null);if(!b)return 'absent';b.click();return window.__good===undefined?'nofin':window.__good}}
  if(q.ty==='build'&&q.toks){const u=new Set(),cur=[];for(const t of String(q.es).split(' ')){const i=q.toks.findIndex((x,k)=>x===t&&!u.has(k));if(i<0)return 'jeton absent';u.add(i);cur.push(i)}if(cur.length!==q.toks.length)return 'jetons en trop';q.cur=cur;chk();return window.__good===undefined?'nofin':window.__good}
  const ti=document.getElementById('ti'),ck=document.getElementById('chk');if(ti&&ck){const v=q.rc?(rcSensTy(q)?q.g:q.ty==='fr2es'?q.w[0]:String(q.g).split('|')[0]):((q.acc&&q.acc[0])||q.es||q.g||'');ti.value=String(v).split('|')[0];ck.click();return window.__good===undefined?'nofin':window.__good}}catch(e){return 'exc '+String(e).slice(0,80)}
 return 'na'};
window.RUNT_=(l,L,full,ui)=>{const out=[];PROF_(l,L,full);SEED_(L*13);try{test(L,1)}catch(e){window.__E.push(l+L+' test '+e);return out}
 const li=T.list.slice();li.forEach((q,i)=>{R={mode:'test'};T.i=i;R.q=q;R.done=false;try{draw()}catch(e){window.__E.push(l+L+' tdraw '+q.ty+' '+e);return}const s=SNAP_({l,L,ui,full,st:'test',n:i,t:'test'});if(s){out.push(s);s.ok=ANS_()}});return out};
window.RUNS_=(l,L,ui)=>{const out=[];PROF_(l,L,false);const SM=sitMode;
 for(const s of immP(l).filter(x=>x.l===L)){for(const md of ['R','W']){sitMode=()=>md;try{imStart(s.id,null)}catch(e){window.__E.push(l+s.id+' im '+e);continue}
   for(let i=0;i<s.st.length;i++){IM.i=i;IM.done=false;try{imShow()}catch(e){window.__E.push(l+s.id+i+' imShow '+e);continue}const st=IM.cur,qe=document.querySelector('#app .q');if(!qe)continue;
    const sn={l,L,ui,full:false,st:s.id,n:i,t:'sit',ty:'sit'+md,rc:false,h:'',ht:txt(qe.querySelector('.sub'))||'',all:txt(qe),opts:[...qe.querySelectorAll('.opt')].map(txt),bold:[],blank:!!qe.querySelector('input'),
     g:md==='R'?st.g:null,o:md==='R'?IM.opts:null,say:st.n,es:st.m,fr:st.i||null,acc:null,sol:null,w:null,key:null,txt:st.n,p:null,tn:[...qe.querySelectorAll('[translate="no"]')].map(txt).filter(Boolean),untr:UI!=='fr'?UNT_(qe):[],syn:null};
    try{if(md==='R'){imR(IM.opts.indexOf(st.g))}else{document.getElementById('ti').value=st.m;imW()}sn.ok=IM.g===undefined?'nofin':IM.g}catch(e){sn.ok='exc '+e}
    out.push(sn)}}}
 sitMode=SM;return out};
window.RUN_=(l,L,full,nq,ui)=>{const out=[];PROF_(l,L,full);const pl=pathPlan();
 for(const id of Object.keys(pl.map)){const st=pl.map[id];if(st.test||st.sit)continue;
  SEED_(id.length*31+L);try{pstart(id)}catch(e){window.__E.push(l+L+id+' start '+String(e).slice(0,100));continue}
  if(!R||R.pid!==id){window.__E.push(l+L+id+' non démarrée');continue}R.nq=nq;
  for(let i=0;i<nq;i++){const s=SNAP_({l,L,ui,full,st:id,n:i,t:R.t,zs:!!R.zs});if(s){out.push(s);
     /* rappel sans propositions : variante */
     let rr=null;try{if(!R.q.rc&&rcRate(R.q)>0){const q0=R.q;R.q=Object.assign({},q0,{rc:1,rcA:0});R.done=false;draw();rr=SNAP_({l,L,ui,full,st:id,n:i,t:R.t,zs:!!R.zs,rcv:1});s.rcA=ANS_();rr&&out.push(rr);R.q=q0;R.done=false;draw()}}catch(e){}
     s.ok=ANS_()}
   else{out.push({l,L,ui,full,st:id,n:i,noq:document.querySelector('#app')?document.querySelector('#app').innerText.slice(0,200):''})}
   R.n=i+1;R.done=false;if(R.n>=nq)break;try{next()}catch(e){window.__E.push(l+L+id+' next '+String(e).slice(0,120));break}}}
 return out};
})()
"""
GRAS=re.compile(r'gras|bold|fett|grassetto|negrito',re.I)
BLANC=re.compile(r'\b(manquant|manque|compl[eè]te|missing|complete|fehlt|ergänze|manca|completa|falta|Lücke)\b',re.I)
MOT=re.compile(r'le mot|the word|das Wort|la parola|a palavra|bon mot|right word|richtige Wort|parola giusta|palavra certa',re.I)
BAD=re.compile(r'undefined|NaN|\{\d\}|\[object|&lt;|&amp;|&quot;|\*\*')
SPK={'speakF','rep','speakC','speak','speakQ','pair','gen','sep','ord','err','itr','irp','p2W'}
def nz(x):return unicodedata.normalize('NFC',str(x)).replace('’',"'").replace(' ',' ').strip().lower()
def nw(x):return len(str(x).split())
def check(s,E):
    if 'noq' in s:E('pas de question affichée',s,s['noq']);return
    ht=s['ht'];a=s['all'];hc=re.sub(r'«[^»]*»|“[^”]*”|„[^“]*“','',s.get('hc',ht))
    if GRAS.search(hc):
        if not s['bold']:E('consigne « gras » sans gras',s,(ht,s['txt']))
        elif any(nz(b)==nz(t) for b in s['bold'] for t in s['tn'] if len(t.split())>3 and b!=t) :pass
    if BLANC.search(hc) and not s['blank']:E('consigne « manquant » sans trou',s,(ht,a[:150]))
    if BAD.search(a) or (s.get('ui')!='de' and re.search(r'\bnull\b',a)):E('jeton brut',s,a[:200])
    o=[x for x in s['opts'] if x and x not in ('Je ne sais pas',)]
    if s['opts'] and any(not x.strip() for x in s['opts']):E('option vide',s,s['opts'])
    if s['ty']=='pair' and s.get('it'):
        try:
            it=json.loads(s['it'])
            for k in ('es','fr'):
                v=[nz(x[k]) for x in it]
                if len(set(v))!=len(v):E('paires : doublon',s,v)
        except Exception:pass
    elif len(set(x.strip() for x in o))!=len(o):E('options en double',s,o)
    if s['o'] and s['g'] is not None and nz(s['g']) not in map(nz,s['o']) and not s['rc']:E('bonne réponse absente',s,(s['g'],s['o']))
    ok=s.get('ok');r=str(ok)
    if (GRAS.search(hc) or BLANC.search(hc)) and s.get('p') and isinstance(s['p'],list) and len(s['p'])==3 and not str(s['p'][0]).strip() and not re.sub(r'[\s¿?¡!.,]','',str(s['p'][2])):E('trou / gras = phrase entière',s,(s['ht'][:60],s['p'][1]))
    if re.search(r'(?:^|[.!?] )([^·]{12,}) · \1(?: |$)',a):E('texte répété',s,a[:200])
    if s['ty'] not in SPK and not s.get('rcv') and r not in ('True','1','na'):E('bonne réponse refusée',s,(r,s['g'],s['es'],s['acc'],ht[:80]))
    if s.get('rcA') is not None and str(s['rcA']) not in ('True','1','na'):E('rappel : bonne réponse refusée',s,(s['rcA'],s['g'],s['w']))
    if s['syn']:E('intrus synonyme / autre sens',s,(s['w'],s['syn']))
    if s['untr']:E('texte non traduit',s,s['untr'][:4])
    # homogénéité
    def cw(x):
        x=re.sub(r'\([^)]*\)','',str(x));x=re.split(r'\s*/\s*',x)[0];return len(x.split())
    if s['o'] and len(s['o'])>=3 and s['g'] is not None:
        g=s['g']
        if MOT.search(hc) and s['ty'] not in ('ctxC','zdC','es2fr','tf','exc','excV','excT') and max(cw(x) for x in s['o'])>=4:E('consigne « mot » mais options en phrases',s,s['o'])
        os_=[str(x) for x in s['o']]
        if g in os_:
            gi=os_.index(g)
            ends=[bool(re.search(r'(?<!\.)\.$',x.strip())) for x in os_]
            if sum(ends) in (1,len(ends)-1) and ends[gi]==(sum(ends)==1):E('point final qui désigne la réponse',s,os_)
            pn=set(s.get('pn') or [])
            fl=lambda x:(re.sub(r'^[¿¡«"(\s]+','',x)[:1])
            ix=[k for k,x in enumerate(os_) if fl(x).isalpha() and x not in pn]
            caps=[fl(os_[k]).isupper() for k in ix]
            if s['ty'] in ('exc','excV','excT','conj','conjT') or s.get('ui')=='de' or gi not in ix or len(ix)<3:caps=[]
            if caps and sum(caps) in (1,len(caps)-1) and caps[ix.index(gi)]==(sum(caps)==1):E('majuscule qui désigne la réponse',s,os_)
    # ponctuation espagnole
    if s['l']=='es':
        TL=[s['es'] or '',s['txt'] or '',s['say'] or '']+((s['opts'] or []) if s['ty'] in ('fr2es','listen','cloze','zt','zdP','exE','fr2P','dlg','sitR','odd') else [])
        for t in ([] if s['ty'] in ('exc','excV','excT','conj','conjT','err') else TL):
            t=re.sub(r'\([^)]*\)','',t)
            for seg in re.split(r'(?<=[.?!])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])',t):
                if seg.count('?')>seg.count('¿') or seg.count('!')>seg.count('¡'):
                    if re.search(r'[a-záéíóúñ]',seg,re.I):E('¿¡ manquant',s,seg);break
    for f in ('es','fr','g','txt','say'):
        v=s.get(f)
        if isinstance(v,str) and (re.search(r'  | [,.](?!\.)|\( | \)',v) or v!=v.strip()):E('espacement',s,(f,v))
    # écoute : texte affiché avant la réponse
    if s['ty'] in ('listen','dict','pic','listenP','tfL','listenT','exL') and s['say'] and len(s['say'])>3 and nz(s['say']) in nz(ht) :E('écoute : texte entendu déjà affiché',s,s['say'])
NQ=3 if RAP else 6
J=[]
for l in ["es","ca","va","gl","eu"]:
    for L in [1,2,3,4,5]:J+=[[l,L,True,NQ,"fr"],[l,L,False,NQ,"fr"]]
for ui in ["en","de","it","pt"]:
    for l in ["es","ca","va","gl","eu"]:
        for L in ([1] if RAP else [1,3,5]):J.append([l,L,True,3,ui])
# --seul=es:1:a:fr,gl:3:d:de  (a = apprenant avancé, d = débutant) : ne rejoue que ces lots
for a in sys.argv[1:]:
    if a.startswith("--seul="):J=[[x.split(":")[0],int(x.split(":")[1]),x.split(":")[2]=="a",NQ if x.split(":")[3]=="fr" else 3,x.split(":")[3]] for x in a[7:].split(",")]
iss=collections.defaultdict(list);NB=collections.Counter();ERR=[]
def E(c,s,m):iss[c].append((s.get('l'),s.get('L'),s.get('ui'),s.get('st'),s.get('ty'),m))
with sync_playwright() as p:
    b=None
    for (l,L,full,nq,ui) in J:
        for essai in (1,2):
            try:
                if b is None:b=p.chromium.launch()
                ctx=b.new_context(service_workers="block",locale="fr-FR",viewport={"width":400,"height":800});pg=ctx.new_page()
                pg.on("pageerror",lambda e:ERR.append(str(e)[:200]))
                pg.goto(BASE);pg.wait_for_timeout(2000);pg.evaluate(H)
                if ui!="fr":pg.evaluate("async u=>{await trLoad(u);setUI2(u)}",ui)
                r=pg.evaluate("a=>RUN_(...a)",[l,L,full,nq,ui])
                r+=pg.evaluate("a=>RUNT_(...a)",[l,L,full,ui]) if full else pg.evaluate("a=>RUNS_(...a)",[l,L,ui])
                ERR.extend(pg.evaluate("window.__E"));ctx.close()
                for s in r:NB[s.get("ty")]+=1;check(s,E)
                print(f"   {l} {['A1','A2','B1','B2','C1'][L-1]} {'avancé ' if full else 'débutant'} {ui} : {len(r)} questions",flush=True);break
            except Exception as e:
                print("   relance après plantage du navigateur :",l,L,full,ui,str(e)[:80],flush=True)
                try:b.close()
                except Exception:pass
                b=None
                if essai==2:ERR.append(f"plantage {l}{L}{full}{ui}")
    # scènes guidées (données) : 3 réponses distinctes, ¿¡ en castillan, une seule bonne
    pg=b.new_page();pg.goto(BASE);pg.wait_for_timeout(2000)
    sc=pg.evaluate("""()=>{const o=[];for(const l of ['es','ca','va','gl','eu']){const a=SCN[l]||[];a.forEach((r,k)=>{const f=r.split('|');if(f.length<4||new Set(f.slice(1,4).map(x=>x.trim().toLowerCase())).size!==3||f.slice(0,4).some(x=>!x.trim()))o.push([l,k,r]);if(l==='es')f.slice(0,4).forEach(x=>{if((x.split('?').length-1)>(x.split('¿').length-1)||(x.split('!').length-1)>(x.split('¡').length-1))o.push([l,k,'¿¡ '+x])})})}return o}""")
    b.close()
R=[]
def ck(n,c,i=""):R.append(bool(c));print("OK  " if c else "FAIL",n,"" if c else str(i)[:1500],flush=True)
tot=sum(NB.values())
print(f"{tot} questions contrôlées, {len(NB)} formats : "+", ".join(f"{k} {v}" for k,v in NB.most_common()))
CATS=["pas de question affichée","consigne « gras » sans gras","consigne « manquant » sans trou","trou / gras = phrase entière","jeton brut","option vide","options en double","paires : doublon",
      "bonne réponse absente","bonne réponse refusée","rappel : bonne réponse refusée","intrus synonyme / autre sens","consigne « mot » mais options en phrases",
      "point final qui désigne la réponse","majuscule qui désigne la réponse","¿¡ manquant","espacement","écoute : texte entendu déjà affiché","texte répété","texte non traduit"]
for c in CATS:ck(f"aucune question avec : {c} ({len(iss[c])})",not iss[c],iss[c][:6])
for c in iss:
    if c not in CATS:ck(f"aucune question avec : {c}",False,iss[c][:6])
ck(f"scènes guidées : 3 réponses distinctes et ponctuation ({len(sc)} écarts)",not sc,sc[:6])
ck("aucune erreur JavaScript ni étape impossible à ouvrir",not ERR,ERR[:6])
print(f"{sum(R)}/{len(R)} contrôles OK");sys.exit(0 if all(R) else 1)
