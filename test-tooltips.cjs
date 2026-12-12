const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const queue=[], els=[], text=fs.readFileSync('launcher-tooltips.js','utf8');
let onLanguage, observed;
function el(obj){els.push({getAttribute:k=>obj[k]??null,setAttribute:(k,v)=>obj[k]=v,removeAttribute:k=>delete obj[k]});return obj}
function flush(){while(queue.length)queue.shift()()}
const a=el({title:'Select a livery'}), b=el({placeholder:'Enter server password ...'}), c=el({title:'$AAWarning'});
const document={readyState:'complete',documentElement:{className:'language_en'},querySelectorAll:()=>els};
const window={document,setTimeout:f=>queue.push(f),jQuery:()=>({on:(_,f)=>onLanguage=f}),MutationObserver:function(f){observed=f;this.observe=()=>{}}};
const chs={};
vm.runInNewContext(text,{window,chs});
flush();
assert.equal(a.title,'Select a livery');
onLanguage(null,'chs');flush();
assert.equal(a.title,'选择涂装');
assert.equal(b.placeholder,'输入服务器密码…');
assert.equal(c.title,'$AAWarning');
const later=el({title:'View car in showroom'});
observed([{type:'childList'}]);flush();
assert.equal(later.title,'在展厅查看车辆');
onLanguage(null,'en');flush();
assert.equal(a.title,'Select a livery');
assert.equal(b.placeholder,'Enter server password ...');
assert.equal(later.title,'View car in showroom');
assert.equal(chs.No,undefined);
assert.equal(chs.NE,'东北');
console.log('English remains intact; zh-CN literals and dynamic UI labels passed.');
