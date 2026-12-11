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
    'gilroyXB': data_url('Gilroy-ExtraBold.otf'), 'popB': data_url('Poppins-Bold.ttf'), 'popSB': data_url('Poppins-SemiBold.ttf'), 'gilroyL': data_url('Gilroy-Light.otf'),
    'garaI': data_url('EBGaramond-Italic.woff2'),  # EB Garamond (licença livre OFL) nos títulos do portal
}
ARTS = {'telao': 'telao-1920x1080.jpg', 'feed': 'feed-1080x1440.jpg', 'stories': 'stories-1080x1920.jpg',
        'youtube': 'youtube-2560x1440.jpg', 'facebook': 'facebook-1640x856.jpg', 'perfil': 'perfil-1080x1080.jpg'}

# Padrão dos modelos oficiais (Drive, 10/12): cabeçalho "AD CAMPINAS GOIÂNIA - SETOR" em Poppins acima das pedras,
# no lugar exato do "- SEDE" do designer (apagado das artes). A logo da AD Campinas já vem na arte oficial.
# size = corpo da fonte em fração da altura; y = centro da altura das maiúsculas.
OFF = {'on': False, 'x': .5, 'y': .9, 'size': .05}
POS = {
    'telao':    {'x': .4995, 'y': .0384, 'size': .02188, 'maxW': .62, 'align': 'center', 'logo': OFF},
    'feed':     {'x': .499,  'y': .2108, 'size': .01638, 'maxW': .84, 'align': 'center', 'logo': OFF},
    'stories':  {'x': .499,  'y': .2622, 'size': .0123, 'maxW': .84, 'align': 'center', 'logo': OFF},
    'youtube':  {'x': .5,    'y': .3715, 'size': .01412, 'maxW': .30, 'align': 'center', 'logo': OFF},
    'facebook': {'x': .4994, 'y': .1583, 'size': .02752, 'maxW': .50, 'align': 'center', 'logo': OFF},
    # Foto de perfil: o modelo oficial traz a logo CONEMAD, então segue a versão própria (logo AD Campinas no centro)
    'perfil':   {'x': .5046, 'y': .715, 'size': .045, 'maxW': .44, 'align': 'center', 'logo': {'on': True, 'x': .5046, 'y': .43, 'size': .36}},
}
DEFAULTS = {
    'logo': data_url('logo-adcampinas.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — AD Campinas', 'incluirSede': True, 'estrito': True,
    # Base de nomes: bairros de Goiânia (Wikipédia) e Aparecida (OpenStreetMap) + 246 municípios de Goiás (IBGE).
    # Só nomes desta base são aceitos (com numeração I, II, III). Nomes que faltarem: drive/web/setores-extra.txt.
    'setores': sorted({n.strip() for f in ('setores-go.txt', 'setores-extra.txt') for n in (WEB / f).read_text(encoding='utf-8').splitlines() if n.strip() and not n.startswith('#')}),
    'typo': {'prefixo': 'AD CAMPINAS GOIÂNIA', 'fontSrc': 'upload', 'family': 'Poppins', 'uploadName': 'Poppins', 'fontData': ASSETS['popB'],
             'fontData2': ASSETS['popSB'], 'weight': '700', 'weightSetor': '600', 'sep': True, 'vazio': 'SEDE', 'cap': .708,
             'layout': 'inline', 'color': '#703D0F', 'colorSetor': '#924C0C', 'spacing': .04, 'ratio': 1, 'gap': .45,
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

# 2) Portais: AD Campinas (index.html) e CONEMAD-GO (conemad.html), com abas entre eles e o link do Drive
DRIVE = 'https://drive.google.com/drive/folders/1gxvuN3mobyHK-Ow01GV7lzmCzjIXinJT'
def abas(ativa):
    a = lambda href, nome, k: f'<a href="{href}"{" class=\"on\"" if k == ativa else ""}>{nome}</a>'
    return (a('index.html', 'AD Campinas', 'ad') + a('conemad.html', 'CONEMAD-GO', 'conemad')
            + f'<a class="drive" href="{DRIVE}" target="_blank" rel="noopener">Artes prontas no Drive</a>')

# CONEMAD-GO: mesmas artes oficiais com logo e presidente da CONEMAD-GO (conemad_artes.py); no cabeçalho só o nome da cidade
CON = WEB / 'conemad'
POS_C = {**POS, 'perfil': {'x': .5, 'y': .785, 'size': .03, 'maxW': .44, 'align': 'center', 'logo': OFF}}
CONEMAD = {**DEFAULTS, 'logo': data_url('logo-conemad.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — CONEMAD-GO',
    'marca': 'CONEMAD-GO', 'msgFora': 'Não encontramos esta cidade de Goiás. Confira a grafia (use só o nome da cidade).', 'zipNome': 'Banners-CONEMAD-GO-2027.zip', 'incluirSede': False, 'estrito': True,
    'setores': [n.strip() for n in (WEB / 'cidades-go.txt').read_text(encoding='utf-8').splitlines() if n.strip()],
    'typo': {**DEFAULTS['typo'], 'prefixo': '', 'vazio': ''},
    'formats': {k: {'img': 'data:image/jpeg;base64,' + base64.b64encode((CON / v).read_bytes()).decode(),
                    'cfg': {**POS_C[k], 'cov': {'on': False, 'x': .5, 'y': .9, 'w': .09, 'h': .1}}} for k, v in ARTS.items()}}
TEXTOS_C = [('<span class="oline"></span>AD Campinas<span class="oline"></span>', '<span class="oline"></span>CONEMAD-GO<span class="oline"></span>'),
    ('<h2>Seus setores</h2>', '<h2>Sua cidade</h2>'),
    ('O <b>AD CAMPINAS GOIÂNIA -</b> entra automaticamente, na fonte e na posição oficiais da arte.',
     'Só o nome da cidade de Goiás, na fonte e na posição oficiais da arte. Para várias igrejas na mesma cidade, use I, II, III.'),
    ('placeholder="Vila Rosa&#10;Jardim Aurélia"', 'placeholder="Caldas Novas&#10;Itaberaí"'),
    ('<footer><div class="oline"></div>AD Campinas ·', '<footer><div class="oline"></div>CONEMAD-GO ·')]

def portal(state, ativa, textos=()):
    body = fill(block('portal-body').replace('{{abas}}', abas(ativa)))
    for a, b in textos:
        assert a in body, a
        body = body.replace(a, b)
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(state["titulo"])}</title><style>{fill(block("portal-css"))}</style></head><body>\n'
            f'{body}\n<script>{block("core")}</script><script>const STATE={js(state)};{block("portal-js")}</script></body></html>')

(ROOT / 'index.html').write_text(portal(DEFAULTS, 'ad'), encoding='utf-8')
(ROOT / 'conemad.html').write_text(portal(CONEMAD, 'conemad', TEXTOS_C), encoding='utf-8')
for n in ('gerador.html', 'index.html', 'conemad.html'):
    print(n, round((ROOT / n).stat().st_size / 1e6, 2), 'MB')
