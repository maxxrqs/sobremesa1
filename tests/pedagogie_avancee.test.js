const fs=require('fs'),vm=require('vm'),assert=require('assert');
const s=fs.readFileSync(process.argv[2]||'castellano.html','utf8');
const read=(a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
const ctx={SRI:[0,1,3,7,16,35],MKDF:[0,1,1,1],mkCl:(x,a,b)=>Math.max(a,Math.min(b,x)),nzI:x=>String(x).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^\p{L}\p{N}\s]/gu," ").replace(/\s+/g," ").trim()};
vm.createContext(ctx);
vm.runInContext(read('function mkInterval','function mkRec')+read('const BRANCH=','function brStart')+'\nthis.BRANCH=BRANCH;',ctx);
const opt={ok:true,half:false,due:true,nw:false,a:4,el:35,oldI:35};
for(const [kind,o,check] of [['strong',opt,z=>z.ri>35],['weak',{...opt,a:1},z=>z.ri<=44],['half',{...opt,ok:false,half:true},z=>z.ri===1&&z.d===101],['wrong',{...opt,ok:false},z=>z.ri===1&&z.d===100],['same-day',{...opt,due:false},z=>z.ri===35]]){const z={p:5,b:5,m:1.3,ri:35,d:100};ctx.mkSchedule(z,1,100,o);assert(check(z),kind)}
let n=0;
for(const [l,sc] of Object.entries(ctx.BRANCH)) for(const [id,d] of Object.entries(sc)){
 assert.equal(ctx.brIntent(d[1],[d[12]]),0,l+id+' first');
 for(let i=0;i<3;i++) { assert.equal(ctx.brIntent(d[3+i],d.slice(9,12)),i,l+id+' '+i);n++ }
 assert.equal(ctx.brIntent('???',d.slice(9,12)),-1,l+id+' irrelevant');
}
console.log('5 contrôles de mémoire + '+n+' choix de dialogues, OK.');
