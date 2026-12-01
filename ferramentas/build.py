#!/usr/bin/env python3
"""Converte os artboards .dc.html do canvas num site estático (Preact + htm)."""
import json, os, re, shutil, sys

SRC = os.environ.get('DC_SRC', '/home/claude/canvas/project')
OUT = os.environ.get('DC_OUT', '/home/claude/build/site')
ROOT = 'PaginaHorizontal'
VOID = ('img', 'input', 'br', 'hr', 'meta', 'link', 'source')

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_mapa = os.environ.get('DC_ASSETS', os.path.join(REPO, 'ferramentas', 'assets-map.txt'))
resolved = {b: (p if os.path.isabs(p) else os.path.join(REPO, p)) for b, p in (l.split(' ', 1) for l in open(_mapa).read().splitlines() if l.strip())}
EXT = {'.png': '.png', '.jpg': '.jpg', '.jpeg': '.jpg', '.svg': '.svg', '.webp': '.webp'}


def asset_name(bid):
    return bid + EXT[os.path.splitext(resolved[bid])[1].lower()]


def between(s, a, b, start=0):
    i = s.index(a, start) + len(a)
    return s[i:s.index(b, i)]


def to_camel(name):
    return re.sub(r'-([a-z])', lambda m: m.group(1).upper(), name)


def convert_template(t, comps):
    t = re.sub(r'\s+hint-[a-z-]+="[^"]*"', '', t)
    t = t.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    t = re.sub(r'(\s(?:disabled|autofocus|checked|readonly|required))=""', r'\1', t)
    # void elements -> self-closing
    t = re.sub(r'<(%s)\b([^>]*?)\s*/?>' % '|'.join(VOID), r'<\1\2 />', t)

    scope = []
    out = []
    pos = 0
    tag_re = re.compile(r'<(/?)(sc-for|sc-if|dc-import)\b([^>]*)>')
    stack = []

    def hole(expr):
        expr = expr.strip()
        head = expr.split('.')[0]
        return expr if head in scope else 'v.' + expr

    def attr(a, name):
        m = re.search(r'\b%s="\{\{([^}]*)\}\}"' % name, a)
        return m.group(1) if m else None

    for m in tag_re.finditer(t):
        out.append(('text', t[pos:m.start()], list(scope)))
        pos = m.end()
        closing, kind, a = m.group(1), m.group(2), m.group(3)
        if kind == 'sc-for':
            if closing:
                stack.pop(); scope.pop()
                out.append(('raw', '`)}'))
            else:
                lst = attr(a, 'list'); var = re.search(r'\bas="([^"]+)"', a).group(1)
                out.append(('raw', '${(%s || []).map((%s) => html`' % (hole(lst), var)))
                stack.append('for'); scope.append(var)
        elif kind == 'sc-if':
            if closing:
                stack.pop(); out.append(('raw', '` : null}'))
            else:
                out.append(('raw', '${(%s) ? html`' % hole(attr(a, 'value'))))
                stack.append('if')
        else:  # dc-import
            if closing:
                continue
            name = re.search(r'\bname="([^"]+)"', a).group(1)
            comps.add(name)
            props = []
            for pm in re.finditer(r'([a-zA-Z][\w-]*)="([^"]*)"', a):
                k, val = pm.group(1), pm.group(2)
                if k == 'name':
                    continue
                props.append('%s="%s"' % (to_camel(k), val))
            out.append(('text', '<${C.%s} %s />' % (name, ' '.join(props)), list(scope)))
    out.append(('text', t[pos:], list(scope)))

    res = []
    for item in out:
        if item[0] == 'raw':
            res.append(item[1]); continue
        txt, sc = item[1], item[2]

        def hole_sc(expr):
            expr = expr.strip(); head = expr.split('.')[0]
            return expr if head in sc else 'v.' + expr
        # attribute that is exactly one hole -> unquoted expression
        txt = re.sub(r'="\{\{([^}]*)\}\}"', lambda mm: '=${%s}' % hole_sc(mm.group(1)), txt)
        txt = re.sub(r'\{\{([^}]*)\}\}', lambda mm: '${%s}' % hole_sc(mm.group(1)), txt)
        res.append(txt)
    return ''.join(res)


def blobs(s):
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: '/assets/' + asset_name(m.group(1)), s)
    # prototipos montam o caminho a partir do id (todas as telas sao jpg)
    s = s.replace("(id) => '/_blob/' + id", "(id) => '/assets/' + id + '.jpg'")
    assert '/_blob/' not in s, 'blob sem tradução'
    return s


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT + '/assets')
    heads, styles, js_parts = [], [], []
    done, todo = set(), [ROOT]
    while todo:
        name = todo.pop()
        if name in done:
            continue
        done.add(name)
        src = blobs(open('%s/%s.dc.html' % (SRC, name), encoding='utf-8').read())
        helmet = between(src, '<helmet>', '</helmet>')
        for link in re.findall(r'<link[^>]*>', helmet):
            if link not in heads:
                heads.append(link)
        for css in re.findall(r'<style>(.*?)</style>', helmet, re.S):
            css = re.sub(r'body\{[^}]*\}', '', css).strip()
            if css and css not in styles:
                styles.append(css)
        body = src[src.index('</helmet>') + len('</helmet>'):src.index('</x-dc>')]
        comps = set()
        tpl = convert_template(body, comps)
        todo.extend(comps - done)
        script = between(src, 'data-dc-script', '</script>')
        props_json = re.search(r"data-props='([^']*)'", script)
        defaults = {}
        if props_json:
            for k, v in json.loads(props_json.group(1)).items():
                if not k.startswith('$') and isinstance(v, dict) and 'default' in v:
                    defaults[k] = v['default']
        code = script[script.index('>') + 1:]
        code = code.replace('class Component extends DCLogic', 'class %s extends DCLogic' % name, 1)
        js_parts.append('%s\n%s.defaultProps = %s;\n%s.prototype.tpl = function (v) { return html`%s`; };\nC.%s = %s;\n' % (
            code.strip(), name, json.dumps(defaults, ensure_ascii=False), name, tpl, name, name))

    app = '''import { html, render, Component } from 'https://unpkg.com/htm@3.1.1/preact/standalone.module.js';
const C = {};
class DCLogic extends Component {
  constructor(props) { super(props); if (!this.state) this.state = {}; }
  render() { return this.tpl(this.renderVals() || {}); }
}
%s
render(html`<${C.%s} />`, document.getElementById('app'));
''' % ('\n'.join(reversed(js_parts)), ROOT)
    open(OUT + '/app.js', 'w', encoding='utf-8').write(app)

    links = '\n'.join(l.replace('crossorigin=""', 'crossorigin') for l in heads)
    index = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Case Caju · Melhorias nos fluxos de gestão de cartões · Arthur Magalhães</title>
%s
<style>
html,body{margin:0;background:#F7F7F7}
%s
</style>
</head>
<body>
<div id="app"></div>
<noscript>Esta apresentação precisa de JavaScript para funcionar.</noscript>
<script type="module" src="/app.js"></script>
</body>
</html>
''' % (links, '\n'.join(styles))
    open(OUT + '/index.html', 'w', encoding='utf-8').write(index)

    for bid, path in resolved.items():
        shutil.copy(path, OUT + '/assets/' + asset_name(bid))
    print('componentes:', sorted(done))
    print('assets:', len(os.listdir(OUT + '/assets')))


if __name__ == '__main__':
    main()
