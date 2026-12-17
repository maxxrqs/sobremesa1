/* Régression du redesign : exécute le vrai moteur vectoriel, sans DOM ni navigateur. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const source=fs.readFileSync(path.join(__dirname,'..','castellano.html'),'utf8');
const start=source.indexOf('const FX=(function(){'),end=source.indexOf('const mas=',start);
const fx=new Function('S',source.slice(start,end)+'\nreturn FX;')({acc:''});
const states=['content','bravo','rire','triste','dodo','vivo'];
const accessories=['','gafas','auric','chef','paja','corbata','monoculo','estrella','medalla','laurel','corona','barret','txap','flor','pajarita','chistera','bigote','lazo','aureola','bufanda','cinta','concha'];
assert.deepEqual(Object.keys(fx.A),['gecko','toro','lora']);
assert.deepEqual(Object.values(fx.A).map(x=>x.n),['Geco','Torito','Lora']);
const hashes={
  "content": "c8aeee636251b8c42d5fa07500c3207951f98e69785cef5d9feada588f9ac18e",
  "bravo": "6288317396da2a9644c3dc016ca6e544a6ed8fe8adfc005abdacb86e4b2d99aa",
  "rire": "c86f8dfb7b535d9628a581d2afd3b6de3a1a3a79d46b1fb50a1c42113ac15b99",
  "triste": "1b72aa62aec305b4019122ca9a3e00f122399dbd695efb66991b4258139cd2c1",
  "dodo": "b9c2cf6deadcbfc03a98eaddf345ea4cc10c59860c6723c1cadd6b678ca8a902",
  "vivo": "0dd1652798c80636c700402c92814519967c23c258bf304b10368bb7e42c0193"
};
for(const state of states)assert.equal(crypto.createHash('sha256').update(fx.svg('gecko',state,'')).digest('hex'),hashes[state],`Geco ${state} doit rester identique`);
for(const k of ['toro','lora']){
  const bodies=states.slice(0,3).map(s=>fx.rParts(k,s).map(([type,fn,c,w,role])=>[type,fn(''),c,w,role]));
  assert.equal(new Set(bodies.map(x=>JSON.stringify(x))).size,3,`${k}: les trois dessins sont distincts`);
  for(const s of [...states,'blink','portrait']){
    const parts=fx.rParts(k,s);
    assert(parts.length>15);
    assert(parts.every(([type,fn,c,w,role])=>typeof fn==='function'&&['s','t','f','a'].includes(type)&&['body','head','armL','armR','tail'].includes(role)&&((type==='a')||c==='ink'||c==='tear'||fx.RPAL[k][c])&&(type!=='t'||Number.isFinite(w))));
    for(const a of accessories){
      const svg=fx.svg(k,s,a);
      assert(svg.includes('viewBox="-8 -8 216 216"'),`${k} ${s} : marge pour les cornes/huppe`);
      assert(!/undefined|NaN|gradient|<image\b/.test(svg),`${k} ${s} ${a} : SVG autonome en aplats`);
      assert(svg.includes('#1B2A4A'));
      if(a)assert(fx.accSvg(k,a,s),`${k} ${s} ${a} : accessoire conservé`);
    }
  }
  assert.notEqual(fx.svg(k,'content','gafas'),fx.svg(k,'bravo','gafas'));
  assert.notEqual(fx.svg(k,'content',''),fx.svg(k,'blink',''));
  const portrait=fx.rParts(k,'portrait');
  const dots=portrait.filter(([type,fn,c,_,role])=>type==='f'&&c==='ink'&&role==='head'&&fn('').includes('r="6.4"')).map(([,fn])=>fn(''));
  assert.equal(dots.length,2,'Deux yeux ouverts dans le portrait');
  const y=k==='toro'?62:89;
  assert(dots.every(d=>d.includes(`cy="${y}"`)),`${k} : regard de face, yeux à la même hauteur`);
  assert.notEqual(fx.svg(k,'content',''),fx.svg(k,'portrait',''));
}
assert(source.includes("(k==='gecko'?rParts(k,pose):FX.rParts(k,pose))"),'canvas : dessin canonique des deux mascottes');
assert(source.includes("type==='s'||type==='f'"),'canvas : aplats internes');
assert(source.includes("shut?(k==='gecko'?'dodo':'blink'):pose"),'canvas : clignement sans changer de posture');
assert(source.includes('mas(S.mas&&S.mas!=="gecko"?"rire":"content",120)'),'présentation : pose de salut');
assert(source.includes('mas(masChoiceState(k),64,k)'),'sélecteur accueil : portraits de face');
assert(source.includes('mas(masChoiceState(k,i===sel),56,k)'),'premier lancement : portraits de face');
assert(source.includes('m.dataset.st=masChoiceState(OBM[j],j===i)'),'changement de sélection : toujours de face');
let scripts=0;
for(const m of source.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)){
  if(/\btype=["'](?:application\/json|text\/template)/i.test(m[0].slice(0,m[0].indexOf('>'))))continue;
  if(m[1].trim()){new vm.Script(m[1],{filename:`script ${++scripts}`})}
}
console.log(`OK : 3 mascottes, 6 dessins validés, Geco identique (6 états), 2×8×${accessories.length} variantes vectorielles/accessoires, ${scripts} scripts valides.`);
