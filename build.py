"""Monta o Gerador (editor) e o Portal dos setores com as artes, elementos e fontes do Drive embutidos.
Uso: python build.py   ->  gerador.html (editor)  e  index.html (portal dos setores)
"""
import base64, json, re, html, pathlib

ROOT = pathlib.Path(__file__).parent
WEB = ROOT / 'drive' / 'web'
SRC = ROOT / 'fonte-gerador.html'

MIME = {'.woff2': 'font/woff2', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.otf': 'font/otf', '.ttf': 'font/ttf'}
def data_url(name):
    p = WEB / name
    return f"data:{MIME[p.suffix]};base64," + base64.b64encode(p.read_bytes()).decode()

ASSETS = {
    'fundo': data_url('fundo.webp'), 'pedras': data_url('pedras.webp'), 'tema': data_url('tema.webp'), 'ouro': data_url('ouro.webp'),
    'gilroyXB': data_url('Gilroy-ExtraBold.otf'), 'gilroyL': data_url('Gilroy-Light.otf'),
    'garaI': data_url('EBGaramond-Italic.woff2'),  # EB Garamond (licença livre OFL) nos títulos do portal
}
ARTS = {'telao': 'telao-1920x1080.jpg', 'feed': 'feed-1080x1440.jpg', 'stories': 'stories-1080x1920.jpg',
        'youtube': 'youtube-2560x1440.jpg', 'facebook': 'facebook-1640x856.jpg', 'perfil': 'perfil-1080x1080.jpg'}

# Padrão: texto "AD CAMPINAS - Setor" em Gilroy ExtraBold nas áreas livres de cada arte;
# logo da AD Campinas (quando enviada) no lugar onde ficava a logo antiga, já removida das artes.
POS = {
    'telao':   {'x': .5, 'y': .062, 'size': .044, 'maxW': .62, 'align': 'center', 'logo': {'on': True, 'x': .5, 'y': .8926, 'size': .09}},
    'feed':    {'x': .5, 'y': .835, 'size': .036, 'maxW': .84, 'align': 'center', 'logo': {'on': True, 'x': .5, 'y': .717, 'size': .058}},
    'stories': {'x': .5, 'y': .735, 'size': .027, 'maxW': .84, 'align': 'center', 'logo': {'on': True, 'x': .5, 'y': .6297, 'size': .042}},
    # Capas: bloco central da arte reduzido para abrir espaço ao nome dentro da área visível (YouTube 2560×423, Facebook 1640×624)
    'youtube':  {'x': .4986, 'y': .384, 'size': .022, 'maxW': .30, 'align': 'center', 'logo': {'on': True, 'x': .4986, 'y': .6222, 'size': .046}},
    'facebook': {'x': .529, 'y': .196, 'size': .035, 'maxW': .50, 'align': 'center', 'logo': {'on': True, 'x': .5291, 'y': .8385, 'size': .075}},
    'perfil':   {'x': .5046, 'y': .715, 'size': .045, 'maxW': .44, 'align': 'center', 'logo': {'on': True, 'x': .5046, 'y': .43, 'size': .36}},
}
DEFAULTS = {
    'logo': data_url('logo-adcampinas.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — AD Campinas', 'incluirSede': True, 'estrito': True,
    'setores': ['Vila Rosa', 'Jardim Aurélia', 'Vila Industrial'],
    'typo': {'prefixo': 'AD CAMPINAS', 'fontSrc': 'upload', 'family': 'Gilroy', 'uploadName': 'Gilroy', 'fontData': ASSETS['gilroyXB'],
             'weight': '800', 'layout': 'inline', 'color': '#401902', 'colorSetor': '#8C3604', 'spacing': .02, 'ratio': .8, 'gap': .25,
             'upper': True, 'italic': False, 'shadow': False, 'box': False, 'boxColor': '#000000', 'boxPad': .35},
    'formats': {k: {'img': data_url(v), 'cfg': {**POS[k], 'cov': {'on': False, 'x': .5, 'y': POS[k]['logo']['y'], 'w': .09, 'h': .1}}}
                for k, v in ARTS.items()},
}

src = SRC.read_text(encoding='utf-8')
def block(id_):
    return re.search(rf'<script[^>]*id="{id_}">(.*?)</script>', src, re.S).group(1)
def fill(x):
    return re.sub(r'\{\{(\w+)\}\}', lambda m: ASSETS.get(m.group(1), ''), x)
def js(obj):
    return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c')

# 1) Editor com tudo pré-carregado
inject = f'<script>window.__ASSETS={js(ASSETS)};window.__DEFAULTS={js(DEFAULTS)};</script>\n'
editor = src.replace('<script id="core">', inject + '<script id="core">', 1)
(ROOT / 'gerador.html').write_text(editor, encoding='utf-8')

# 2) Portal dos setores (mesma montagem que o botão "Gerar portal" faz no editor)
state = DEFAULTS
portal = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
          f'<title>{html.escape(state["titulo"])}</title><style>{fill(block("portal-css"))}</style></head><body>\n'
          f'{fill(block("portal-body"))}\n<script>{block("core")}</script><script>const STATE={js(state)};{block("portal-js")}</script></body></html>')
(ROOT / 'index.html').write_text(portal, encoding='utf-8')
for n in ('gerador.html', 'index.html'):
    print(n, round((ROOT / n).stat().st_size / 1e6, 2), 'MB')
