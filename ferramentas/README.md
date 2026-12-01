# Ferramentas de build da apresentação

Scripts usados para transformar os artboards do canvas (Claude Design, arquivos `.dc.html`) neste site estático (Preact + htm), publicado na Vercel.

## Fluxo

1. **Baixar os artboards do canvas** para uma pasta local (ex.: `canvas/project/`).
2. **Gerar a versão de outra empresa** (opcional): `tema_cora.py` aplica cores, logo, senha e textos da versão Cora sobre os originais.
   ```
   DC_SRC=canvas/project CORA_SITE=build/cora_src CORA_CANVAS=build/cora_canvas python3 ferramentas/tema_cora.py
   ```
3. **Converter em site**: `build.py` lê os `.dc.html`, gera `index.html`, `app.js` e copia as imagens.
   ```
   DC_SRC=canvas/project DC_OUT=build/site python3 ferramentas/build.py
   ```
   O componente raiz é `PaginaHorizontal`. As imagens do canvas (`/_blob/<id>`) são mapeadas para arquivos locais por `assets-map.txt`.
4. **Testar**: `node ferramentas/test.mjs` (ou `test-cora.mjs`) gera `/tmp/t.mjs`; depois `node /tmp/t.mjs` deve imprimir `OK`.
5. **Publicar**: copiar `app.js` para `<rota>/app.js` e o `index.html` para `<rota>/index.html`, trocando `src="/app.js"` por `src="/<rota>/app.js"`. Commit e push: a Vercel publica sozinha.

## Outros

- `ssr.mjs`: renderiza o `app.js` em HTML estático para inspeção.
- `screenshot.py` / `measure2.py`: capturas e medições com Playwright + Chrome headless.
- Senha: verificação apenas no cliente (em `PaginaHorizontal`), não é proteção real.
- Para um novo case: duplicar a estrutura de seções no canvas, adicionar as novas imagens ao `assets/` e ao `assets-map.txt`, e publicar numa nova rota ou num novo repositório.
