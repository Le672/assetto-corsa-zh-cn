const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const p=process.argv[2], source=fs.readFileSync(p,'utf8');
let q=[], handlers=[], observers=[];
function el(text,id) {
  const attrs={}, node={nodeType:3,nodeValue:text};
  return {childNodes:[node],getAttribute:k=>attrs[k]??null,setAttribute:(k,v)=>attrs[k]=v,
    removeAttribute:k=>delete attrs[k], id, text:()=>node.nodeValue};
}
const rooms=Object.entries({beach:'Beach',hangar:'Hangar',industrial:'Industrial',showroom:'Showroom',studio_white:'Showroom White'}).map(([id,s])=>el(s,id));
const mod=el('Showroom','custom_room'); rooms.push(mod);
const doc={readyState:'complete',documentElement:{className:'language_en'},
querySelectorAll:(s)=>s==='.showrooms .showroomlist .item'?rooms:[]};
const win={document:doc,setTimeout:f=>(q.push(f),q.length),jQuery:(e)=>e===doc?{on:(_,f)=>handlers.push(f)}:{data:k=>k==='id'?e.id:undefined},
MutationObserver:function(f){observers.push(f);this.observe=()=>{};}};
const c={window:win}; vm.runInNewContext(source,c);
function flush(){while(q.length)q.shift()();}
function change(lang){handlers.forEach(f=>f(null,lang));flush();}
flush();assert.equal(rooms[0].text(),'Beach');
change('chs');
assert.deepEqual(rooms.map(x=>x.text()),['海滩','机库','工业区','展厅','纯白摄影棚','Showroom']);
assert.equal(c.chs['Heavy Fog'],'浓雾');assert.equal(c.chs['Heavy Clouds'],'阴天');
assert.equal(c.chs['Practice 0 mins'],'练习：0 分钟');assert.equal(c.chs['None Points'],'不计积分');
const added=el('Hangar','hangar');rooms.push(added);
observers.forEach(f=>f([{type:'childList'}]));flush();assert.equal(added.text(),'机库');
change('en');assert.equal(rooms[0].text(),'Beach'); assert.equal(added.text(),'Hangar');
assert.deepEqual(rooms.slice(0,5).map(x=>x.id),['beach','hangar','industrial','showroom','studio_white']);
console.log('Stock showroom labels, content-driven weather, and language switching verified.');