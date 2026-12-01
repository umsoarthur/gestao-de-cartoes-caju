#!/usr/bin/env python3
"""Gera a versão Cora dos artboards a partir dos originais (versão iFood).

Saídas:
  /home/claude/build/cora_src/<Nome>.dc.html      -> mesmos nomes, para o build do site
  /home/claude/build/cora_canvas/Cora<Nome>.dc.html -> nomes prefixados, para o canvas
"""
import os, re

SRC = os.environ.get('DC_SRC', '/home/claude/canvas/project')
OUT_SITE = os.environ.get('CORA_SITE', '/home/claude/build/cora_src')
OUT_CANVAS = os.environ.get('CORA_CANVAS', '/home/claude/build/cora_canvas')
COMPONENTES = ['PaginaHorizontal', 'Main', 'Sobre', 'Contexto', 'Desafio', 'InvestigacaoHorizontal',
               'Definicao', 'Ideacao', 'Testes', 'Resultados', 'Aprendizados', 'Agradecimento',
               'TituloSecao', 'PrototipoAtivacao', 'PrototipoBloqueio', 'PrototipoSenha', 'PrototipoVirtual']

LOGO_IFOOD = '/_blob/b94476d7f8d993ee49857d3b0edd2cd1'
LOGO_CORA = '/_blob/9eecb366644753baa9315618cb2706c6'

CORES = [
    ('#EA1D2C', '#FE3E6D'), ('#CC1825', '#E5285A'), ('#C8101E', '#E5285A'), ('#D0112B', '#D81E4C'),
    ('#FDECEE', '#FFE8EE'), ('#FDE8EA', '#FFE6EC'), ('#F8C9CE', '#FFC9D6'), ('#F4A3AA', '#FFA3BA'),
    ('#F4D6D9', '#FFD9E3'), ('#FFF5F6', '#FFF4F7'), ('#FF6B76', '#FF7A9A'),
    ('#F7F7F7', '#EEF2F7'), ('#7A0F18', '#82203B'), ('#A8101C', '#C21F4F'),
    ('rgba(234, 29, 44,', 'rgba(254, 62, 109,'), ('rgba(234,29,44,', 'rgba(254,62,109,'),
    ('rgba(247, 247, 247,', 'rgba(238, 242, 247,'),
]

TEXTOS = {
    'Main': [('>Análise de dados e do comportamento dos usuários para evoluir as jornadas do cartão Caju.<',
              '>Pesquisa qualitativa e quantitativa para reduzir o atrito na ativação e no uso dos cartões Caju.<')],
    'Sobre': [('com foco em <strong style="color: #1A1A1A">produtos digitais centrados na pessoa usuária</strong> e forte atuação em <strong style="color: #1A1A1A">mercados regulados</strong>, sempre atuando com <strong style="color: #1A1A1A">times multidisciplinares</strong>.',
               'com forte atuação em <strong style="color: #1A1A1A">produtos financeiros e mercados regulados</strong>. Conduzo o design <strong style="color: #1A1A1A">de ponta a ponta</strong>, da descoberta à entrega, lado a lado com <strong style="color: #1A1A1A">Produto e Engenharia</strong> e guiado por <strong style="color: #1A1A1A">hipóteses e métricas</strong>.')],
    'InvestigacaoHorizontal': [('subtitulo="Cada etapa da investigação dependeu da anterior. Este é o caminho que percorri, parada por parada."',
                                'subtitulo="Combinei evidências qualitativas e quantitativas: cada etapa respondeu uma pergunta e abriu a próxima, até chegar à causa de cada fricção."')],
    'Definicao': [('subtitulo="Com as causas mapeadas, construí uma matriz MoSCoW junto com Produto e Engenharia."',
                   'subtitulo="Com as causas mapeadas, transformei cada uma em uma frente de solução e priorizei junto com Produto e Engenharia numa matriz MoSCoW."')],
    'Resultados': [('subtitulo="Três meses após o lançamento."',
                    'subtitulo="Três meses após o lançamento, medidos com os mesmos indicadores que apontaram o problema."')],
}

# cards da aba Pessoal: (cor iFood, cor Cora, texto claro?)
CARDS_PESSOAL = [('#F9879C', '#FE3E6D', True), ('#B6D048', '#FFD9E3', False),
                 ('#F6D553', '#82203B', True), ('#8C60C5', '#4A1F2C', True)]


def cards_pessoal(s):
    for de, para, claro in CARDS_PESSOAL:
        i = s.index('background: %s; border-radius: 16px">' % de)
        fim = s.index('</p>', i)
        bloco = s[i:fim].replace('background: %s' % de, 'background: %s' % para)
        if claro:
            bloco = bloco.replace('stroke="#1A1A1A"', 'stroke="#FFFFFF"').replace('color: #1A1A1A', 'color: #FFFFFF')
            bloco = bloco.replace('background: rgba(255, 255, 255, 0.45)', 'background: rgba(255, 255, 255, 0.2)')
        s = s[:i] + bloco + s[fim:]
    return s


def troca(s, a, b, obrigatorio=True):
    if obrigatorio and a not in s:
        raise SystemExit('não encontrado: ' + a[:80])
    return s.replace(a, b)


def tema(nome, s):
    for a, b in CORES:
        s = re.sub(re.escape(a), b, s, flags=re.I)
    if nome == 'Main':
        s = troca(s, 'Preparado para o processo seletivo do <img src="%s" alt="iFood" style="display: block; height: 18px;' % LOGO_IFOOD,
                  'Preparado para o processo seletivo da <img src="%s" alt="Cora" style="display: block; height: 18px;' % LOGO_CORA)
    if nome == 'Sobre':
        s = troca(s, "{ name: 'iFood', period: 'Desbloqueando', logo: '%s'" % LOGO_IFOOD,
                  "{ name: 'Cora', period: 'Desbloqueando', logo: '%s'" % LOGO_CORA)
        s = troca(s, 'height: 26px; opacity: 0.3', 'height: 22px; opacity: 0.3')
        s = cards_pessoal(s)
    if nome == 'PaginaHorizontal':
        s = troca(s, "const SENHA = 'foodlover';", "const SENHA = 'taptopay';")
        s = s.replace('case-caju-liberado', 'case-caju-cora-liberado')
    if nome == 'Agradecimento':
        s = troca(s, 'body{margin:0;background:#1A1A1A}', 'body{margin:0;background:#4A1F2C}')
        s = troca(s, 'background: #1A1A1A; color: #FFFFFF; font-family', 'background: #4A1F2C; color: #FFFFFF; font-family')
        s = troca(s, 'color:#1A1A1A !important', 'color:#4A1F2C !important')
    if nome == 'Aprendizados':
        s = troca(s, "(r ? 'background: #1A1A1A;'", "(r ? 'background: #4A1F2C;'")
    for a, b in TEXTOS.get(nome, []):
        s = troca(s, a, b)
    assert LOGO_IFOOD not in s, nome
    return s


def main():
    os.makedirs(OUT_SITE, exist_ok=True)
    os.makedirs(OUT_CANVAS, exist_ok=True)
    for nome in COMPONENTES:
        s = tema(nome, open('%s/%s.dc.html' % (SRC, nome), encoding='utf-8').read())
        open('%s/%s.dc.html' % (OUT_SITE, nome), 'w', encoding='utf-8').write(s)
        c = re.sub(r'<dc-import name="([A-Za-z]+)"', lambda m: '<dc-import name="Cora%s"' % m.group(1), s)
        c = re.sub(r'<title>(.*?)</title>', r'<title>[Cora] \1</title>', c, count=1)
        open('%s/Cora%s.dc.html' % (OUT_CANVAS, nome), 'w', encoding='utf-8').write(c)
    print('ok', len(COMPONENTES))


if __name__ == '__main__':
    main()
