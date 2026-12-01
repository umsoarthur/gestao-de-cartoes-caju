// Renderiza o app.js (htm + preact) em HTML estático, sem dependências, para medir no Chrome headless.
import fs from 'fs';
const [, , appPath, indexPath, outPath, liberado] = process.argv;
let src = fs.readFileSync(appPath, 'utf8');
const esc = (v) => String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const RAW = Symbol('raw');
const raw = (s) => ({ [RAW]: s });
function out(v) {
  if (v == null || v === false || v === true) return '';
  if (Array.isArray(v)) return v.map(out).join('');
  if (typeof v === 'object' && v[RAW] !== undefined) return v[RAW];
  if (typeof v === 'function') return '';
  return esc(v);
}
function html(strings, ...vals) {
  let s = '';
  for (let i = 0; i < strings.length; i++) {
    let part = strings[i];
    if (i > 0 && vals[i - 1] && vals[i - 1].__comp) {
      // atributos estáticos do componente até "/>"
      const end = part.indexOf('/>');
      const attrs = part.slice(0, end);
      const props = {};
      attrs.replace(/([\w]+)="([^"]*)"/g, (m, k, v) => { props[k] = v; });
      const K = vals[i - 1].__comp;
      const inst = new K(Object.assign({}, K.defaultProps, props));
      s += out(inst.render());
      part = part.slice(end + 2);
    }
    s += part;
    if (i < vals.length) {
      const v = vals[i];
      const before = s;
      if (/<$/.test(before)) { s = before.slice(0, -1); vals[i] = { __comp: v }; continue; }
      const m = before.match(/\s([\w-]+)=$/);
      if (m) {
        if (v == null || v === false || typeof v === 'function') s = before.slice(0, -m[0].length);
        else if (v === true) s = before.slice(0, -1);
        else s += '"' + esc(v) + '"';
      } else s += out(v);
    }
  }
  return raw(s);
}
src = src.replace(/^import .*$/m, `
class Component { constructor(p){ this.props = p || {}; } setState(o){ Object.assign(this.state, o); } }
const render = () => {};
globalThis.sessionStorage = { getItem(){ return ${liberado === '1' ? "'1'" : 'null'}; }, setItem(){} };
`);
src = src.replace(/render\(html`<\$\{C\.(\w+)\} \/>`, document\.getElementById\('app'\)\);/, (m, root) => `globalThis.__root = C.${root};`);
const mod = 'data:text/javascript;base64,' + Buffer.from(src + '\nexport const html_ = 1;').toString('base64');
globalThis.html = html;
src = src.replace('const C = {};', 'const C = {}; const html = globalThis.__html;');
globalThis.__html = html;
await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));
const R = globalThis.__root;
const body = out(new R(R.defaultProps || {}).render());
let index = fs.readFileSync(indexPath, 'utf8');
index = index.replace('<div id="app"></div>', '<div id="app">' + body + '</div>').replace(/<script type="module"[^>]*><\/script>/, '');
fs.writeFileSync(outPath, index);
console.log('ok', body.length);
