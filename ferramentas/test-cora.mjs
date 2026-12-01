import fs from 'fs';
let src = fs.readFileSync('site-cora/app.js','utf8');
src = src.replace(/^import .*$/m, `
const problems = [];
const VOID = new Set(['img','input','br','hr','meta','link','source','path','rect','circle','line','polyline','polygon','ellipse']);
function check(strings){
  const s = strings.join('\\u0001');
  const stack = [];
  const re = /<(\\/?)([a-zA-Z][\\w-]*|\\u0001)([^>]*?)(\\/?)>/g; let m;
  while ((m = re.exec(s))) {
    const [ , close, tag, , self] = m;
    if (tag === '\\u0001') { if (!self) stack.push('COMP'); continue; }
    if (self) continue;
    if (close) { const t = stack.pop(); if (t !== tag && !(tag==='\\u0001')) problems.push('mismatch '+t+' vs '+tag+' near '+s.slice(Math.max(0,m.index-80), m.index+20)); }
    else stack.push(tag);
  }
  if (stack.length) problems.push('unclosed '+stack.join(','));
}
const html = (strings, ...vals) => { check(strings); return {strings, vals}; };
class Component { constructor(p){ this.props = p||{}; } setState(o){ Object.assign(this.state,o); } }
const render = () => {};
globalThis.sessionStorage = { getItem(){return null}, setItem(){} };
globalThis.document = { getElementById(){return null}, querySelector(){return null} };
`);
src += `
function walk(node, depth=0){
  if (!node || typeof node !== 'object') return;
  if (Array.isArray(node)) return node.forEach(n=>walk(n,depth));
  if (node.strings) node.vals.forEach(v => {
    if (typeof v === 'function' && v.prototype && v.prototype.tpl) {} // component type
    walk(v, depth);
  });
}
for (const [name, K] of Object.entries(C)) {
  try { const inst = new K(Object.assign({}, K.defaultProps)); const out = inst.render(); walk(out); }
  catch (e) { problems.push(name + ': ' + e.message); }
}
// exercise some states
const I = new C.Ideacao(C.Ideacao.defaultProps); for (const p of ['ativacao','bloqueio','senha','virtual']) { I.state.proto = p; I.render(); }
const P = new C.PaginaHorizontal({}); P.state.liberado = true; P.render(); P.state.liberado=false; P.state.erro=true; P.state.valor='x'; P.render();
console.log(problems.length ? problems.join('\\n') : 'OK');
`;
fs.writeFileSync('/tmp/t.mjs', src);
