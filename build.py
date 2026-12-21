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

# Padrão dos modelos oficiais (Drive, 10/12): cabeçalho "AD CAMPINAS - SETOR" (todas as abas da AD) em Poppins acima das pedras,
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
    'logo': data_url('logo-adcampinas.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — AD Campinas', 'incluirSede': False, 'estrito': True,
    # Base de nomes: bairros de Goiânia (Wikipédia) e Aparecida (OpenStreetMap) + 246 municípios de Goiás (IBGE).
    # Só nomes desta base são aceitos (com numeração I, II, III). Nomes que faltarem: drive/web/setores-extra.txt.
    'setores': sorted({n.strip() for f in ('setores-go.txt', 'setores-extra.txt', 'setores-entorno.txt', 'congregacoes-ad-campinas.txt') for n in (WEB / f).read_text(encoding='utf-8').splitlines() if n.strip() and not n.startswith('#')}),
    # Municípios: só eles são tirados do fim do nome ("Guarujá Park - Trindade" → "Guarujá Park"); bairros como "Sul" não
    'cidades': sorted({n.strip() for n in (WEB / 'cidades-go.txt').read_text(encoding='utf-8').splitlines() if n.strip()} | {'Abadia', 'Aparecida', 'Canedo', 'S. Canedo', 'Goiânia'}),
    # Exterior: "Cidade + País" (Dublin da Irlanda) ou cidade conhecida sozinha (drive/web/exterior-*.txt)
    'exterior': {k: [n.strip() for n in (WEB / f'exterior-{k}.txt').read_text(encoding='utf-8').splitlines() if n.strip() and not n.startswith('#')]
                 for k in ('lugares', 'cidades')},
    'typo': {'prefixo': 'AD CAMPINAS', 'fontSrc': 'upload', 'family': 'Poppins', 'uploadName': 'Poppins', 'fontData': ASSETS['popB'],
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

# 2) Portal único (index.html) com abas: AD Campinas (já carregada) e CONEMAD-GO (baixada ao abrir a aba, conemad.json)
DRIVE = 'https://drive.google.com/drive/folders/1gxvuN3mobyHK-Ow01GV7lzmCzjIXinJT'
# Link "Artes prontas no Drive" (menu e aba Sobre) escondido até decidirem se vai continuar. True = volta a aparecer.
MOSTRAR_DRIVE = False
# Endereço do Apps Script (apps-script/COMO-INSTALAR.md). Vazio = botão "Gerar pasta no Drive" escondido.
import os
DRIVE_API = os.environ.get('DRIVE_API', 'https://script.google.com/macros/s/AKfycbxizXoiJifI8ehcjPkaqLFgmW5bIlnXzFW6J17Lpc1hKxTE4p_9mw_jeqxd6NTfOieJ/exec')  # Drive da conta davicaffagnicb
DEFAULTS['driveApi'] = DRIVE_API
ABAS = ('<a href="#ad" data-p="ad" class="on">AD Campinas</a><a href="#conemad" data-p="conemad">CONEMAD-GO</a>'
        '<a href="#natal" data-p="natal">Natal</a><a href="#anonovo" data-p="anonovo">Ano Novo</a>'
        '<a href="#sobre" data-p="sobre">Sobre o portal</a>'
        + (f'<a class="drive" href="{DRIVE}" target="_blank" rel="noopener">Artes prontas no Drive</a>' if MOSTRAR_DRIVE else ''))

# CONEMAD-GO: mesmas artes oficiais com logo e presidente da CONEMAD-GO (conemad_artes.py); no cabeçalho só o nome da cidade
CON = WEB / 'conemad'
POS_C = {**POS, 'perfil': {'x': .5, 'y': .785, 'size': .03, 'maxW': .44, 'align': 'center', 'logo': OFF}}
CONEMAD = {**DEFAULTS, 'driveApi': DRIVE_API, 'logo': data_url('logo-conemad.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — CONEMAD-GO',
    'marca': 'CONEMAD-GO', 'msgFora': 'Não encontramos esta cidade de Goiás. Confira a grafia (use só o nome da cidade).',
    'zipNome': 'Banners-CONEMAD-GO-2027.zip', 'exterior': None, 'cidades': None, 'incluirSede': False, 'estrito': True, 'exemplo': 'Sua Cidade',
    'setores': [n.strip() for n in (WEB / 'cidades-go.txt').read_text(encoding='utf-8').splitlines() if n.strip()],
    'typo': {**DEFAULTS['typo'], 'prefixo': '', 'vazio': ''},
    'formats': {k: {'img': 'data:image/jpeg;base64,' + base64.b64encode((CON / v).read_bytes()).decode(),
                    'cfg': {**POS_C[k], 'cov': {'on': False, 'x': .5, 'y': .9, 'w': .09, 'h': .1}}} for k, v in ARTS.items()},
    # textos da página que mudam nesta aba: [seletor, propriedade, valor]
    'ui': [['.brand', 'innerHTML', '<span class="oline"></span>CONEMAD-GO<span class="oline"></span>'],
           ['.panel h2', 'textContent', 'Sua cidade'],
           ['#avs', 'innerHTML', '<span>⚠</span><span>Digite o <b>nome da cidade</b> certinho (ex.: Anápolis). <b>Com o nome errado, o download não é liberado.</b></span>'],
           ['.panel .help', 'innerHTML', 'Só o nome da cidade de Goiás, na fonte e na posição oficiais da arte. Para várias igrejas na mesma cidade, use I, II, III.'],
           ['#setor', 'placeholder', 'Caldas Novas\nItaberaí'],
           ['footer', 'innerHTML', '<div class="oline"></div>CONEMAD-GO · 2027 Ano do Aperfeiçoamento · Efésios 4:13']]}

# Natal e Ano Novo (comemorativas/gerar.py, sem cabeçalho): telão, feed e stories, com "AD CAMPINAS - SETOR" no topo
POS_F = {'telao':   {'x': .5, 'y': .0588, 'size': .028, 'maxW': .62, 'align': 'center', 'logo': OFF},
         'feed':    {'x': .5, 'y': .1253, 'size': .025, 'maxW': .84, 'align': 'center', 'logo': OFF},
         'stories': {'x': .5, 'y': .1617, 'size': .019, 'maxW': .84, 'align': 'center', 'logo': OFF}}
def festa(tema, nome, rotulo):
    return {**DEFAULTS, 'titulo': f'{nome} · AD Campinas', 'marca': f'AD Campinas - {nome}', 'sufixo': tema,
            'zipNome': f'Banners-{rotulo}-AD-Campinas.zip',
            'formats': {k: {'img': 'data:image/jpeg;base64,' + base64.b64encode((WEB / tema / ARTS[k]).read_bytes()).decode(),
                            'cfg': {**POS_F[k], 'cov': {'on': False, 'x': .5, 'y': .9, 'w': .09, 'h': .1}}} for k in POS_F},
            'ui': [['.panel .kick', 'textContent', f'Banner de {nome}'],
                   ['footer', 'innerHTML', f'<div class="oline"></div>AD Campinas · {nome} · 2027 Ano do Aperfeiçoamento · Efésios 4:13']]}
FESTAS = {'natal': festa('natal', 'Natal', 'Natal'), 'anonovo': festa('anonovo', 'Ano Novo', 'Ano-Novo')}
# Countdown do Culto da Virada: prévia leve no portal (videos/) e o vídeo completo baixado do Drive
VIDEO_DRIVE = os.environ.get('VIDEO_DRIVE', 'https://drive.google.com/file/d/17kvM6b21fifScfwihpuSMb46a7YPC3fW/view')  # pasta "Countdown Virada 2027 - AD Campinas" no Drive da davicaffagnicb
VIDEO_DRIVE_10 = os.environ.get('VIDEO_DRIVE_10', '')  # versão de 10 min (10min30s), também no Drive; o botão só aparece com o link
FESTAS['anonovo']['extra'] = ('<div class="cd"><div class="kick">Para o telão do culto</div><h2>Countdown do Culto da Virada</h2>'
    '<p class="help">5 minutos de contagem, "Feliz Ano Novo!" e o banner em tela cheia (5min30s, 1920×1080, sem som). Dê play às 23h55 para virar o ano junto com a contagem. '
    + ('Também há a versão de 10 minutos (10min30s): dê play às 23h50.' if VIDEO_DRIVE_10 else '') + '</p>'
    '<video src="videos/previa-culto-da-virada.mp4" poster="videos/previa-culto-da-virada.jpg" controls muted playsinline preload="none"></video>'
    '<ol class="cd-l"><li><b>0:00 – 5:00</b>Contagem com relógio dourado e frases para a virada (Efésios 4:13)</li>'
    '<li><b>4:50</b>Números gigantes nos últimos 10 segundos</li>'
    '<li><b>5:00</b>Clarão dourado e "Feliz Ano Novo!" (meia-noite)</li>'
    '<li><b>5:06 – 5:30</b>Banner do Ano do Aperfeiçoamento em tela cheia</li></ol>'
    f'<a class="btn gold" href="{VIDEO_DRIVE}" target="_blank" rel="noopener">Baixar countdown de 5 min</a>'
    + (f'<a class="btn dark cr-b" href="{VIDEO_DRIVE_10}" target="_blank" rel="noopener">Baixar countdown de 10 min</a>' if VIDEO_DRIVE_10 else '')
    + '<small>Prévia de demonstração (o começo e todo o final). O vídeo completo, em alta qualidade, abre no Google Drive para baixar.</small></div>')

# Carrossel "O que significa ser aperfeiçoado?" (carrossel/gerar.py): só na aba AD Campinas, para os irmãos postarem
# (definido depois de CONEMAD e FESTAS para não ser herdado pelas outras abas)
_C = 'downloads/carrossel/'; _C2 = 'downloads/carrossel2/'
def _modelo(n, pasta, zf, zs):
    """bloco de um modelo de carrossel: miniaturas (abrem o slide em tamanho real) e os dois pacotes"""
    return (f'<div class="cr-m"><span class="cr-t">Modelo {n}</span><div class="cr-g">'
        + ''.join(f'<a href="{pasta}feed/{i:02d}.jpg" target="_blank" rel="noopener"><img src="{pasta}mini/{i:02d}.jpg" alt="Modelo {n}, slide {i} de 8" loading="lazy"></a>' for i in range(1, 9))
        + f'</div><a class="btn gold" href="{pasta}{zf}" download>Baixar modelo {n} para o feed (.zip)</a>'
        f'<a class="btn dark cr-b" href="{pasta}{zs}" download>Baixar modelo {n} para os stories (.zip)</a></div>')
DEFAULTS['extra'] = ('<div class="cd"><div class="kick">Para as redes sociais</div><h2>Carrossel: o que significa ser aperfeiçoado?</h2>'
    '<p class="help">8 slides que explicam Efésios 4:13 e a importância do aperfeiçoamento em 2027, em 2 modelos. Escolha um modelo e use só ele no post. '
    'Toque num slide para ver em tamanho real; para postar, baixe o pacote do feed (1080×1350) ou dos stories (1080×1920).</p>'
    + _modelo(1, _C, 'Carrossel-Aperfeicoamento-Feed.zip', 'Carrossel-Aperfeicoamento-Stories.zip')
    + _modelo(2, _C2, 'Carrossel-Modelo2-Feed.zip', 'Carrossel-Modelo2-Stories.zip')
    + '<small>Poste os slides na ordem, de 1 a 8, como carrossel no Instagram ou Facebook.</small></div>')

# Logo AD Campinas animada no topo (camadas em drive/web/logo-anim, feitas a partir de logo-adcampinas.png).
# Só nas abas da AD (AD Campinas, Natal, Ano Novo); a CONEMAD-GO continua com a logo dela, parada.
LOGO_ANIM = {'src': {k: data_url(f'logo-anim/{v}') for k, v in (('aneis', 'aneis.webp'), ('disco', 'disco.png'), ('trigo', 'trigo.png'))},
             'coef': json.loads((WEB / 'logo-anim' / 'perfil.json').read_text())['coef']}
LOGO_JS = (WEB / 'logo-anim' / 'logo.js').read_text(encoding='utf-8')
DEFAULTS['logoAnim'] = LOGO_ANIM
for f in FESTAS.values():
    f['logoAnim'] = LOGO_ANIM

# Aba "Sobre o portal": o que o portal faz, como usar e tudo o que tem em cada aba.
# Miniaturas leves em downloads/sobre/ (fora do index.html, carregadas só ao abrir a aba).
from PIL import Image
SB = ROOT / 'downloads' / 'sobre'
SB.mkdir(parents=True, exist_ok=True)
FMT_N = {'telao': 'Telão', 'feed': 'Feed', 'stories': 'Stories / Status', 'youtube': 'Capa do YouTube', 'facebook': 'Capa do Facebook', 'perfil': 'Foto de perfil'}
def mini(pasta, aba, fmts):
    out = []
    for k in fmts:
        dst = SB / f'{aba}-{k}.jpg'
        im = Image.open(pasta / ARTS[k]).convert('RGB')
        if aba == 'ad' and k == 'perfil':  # a logo entra pelo portal (POS['perfil']['logo']); na miniatura ela vai colada
            lg = POS[k]['logo']; L = Image.open(WEB / 'logo-adcampinas.png').convert('RGBA')
            h = round(im.height * lg['size']); L = L.resize((round(L.width * h / L.height), h), Image.LANCZOS)
            im.paste(L, (round(im.width * lg['x'] - L.width / 2), round(im.height * lg['y'] - h / 2)), L)
        im.thumbnail((10000, 300), Image.LANCZOS)
        im.save(dst, quality=80, optimize=True, progressive=True)
        out.append(f'<figure><img src="downloads/sobre/{dst.name}" alt="{FMT_N[k]}" loading="lazy"><figcaption>{FMT_N[k]}</figcaption></figure>')
    return '<div class="sb-g">' + ''.join(out) + '</div>'
def abre(p, nome):
    return f'<a class="btn gold sb-ir" href="#{p}" data-p="{p}">Abrir a aba {nome}</a>'
TODOS = tuple(ARTS)
# Sugestões e ideias: o texto vai para a planilha "Sugestões do Portal AD Campinas" (apps-script/Code.gs, acao 'sugestao')
SUGESTOES = ('<section class="card sb-sug" id="sugestoes"><style>'
  '.sb-sug{padding:24px 22px}.sb-sug form{display:grid;gap:10px;margin-top:12px}.sb-sug textarea,.sb-sug input{width:100%;box-sizing:border-box;border:1px solid #efcdb9;'
  'border-radius:14px;padding:12px 14px;font:inherit;font-size:15px;background:#fffaf5;color:#5a2a06}.sb-sug textarea{min-height:110px;resize:vertical}'
  '.sb-sug .dup{display:grid;grid-template-columns:1fr 1fr;gap:10px}.sb-sug .ok{color:#3d7a3a;font-weight:700}.sb-sug .er{color:#a8431c;font-weight:700}'
  '@media(max-width:520px){.sb-sug .dup{grid-template-columns:1fr}}</style>'
  '<div class="kick">Fale com a gente</div><h2>Sugestões e ideias</h2>'
  '<p>Tem uma ideia para o portal, uma arte que faz falta ou algo que podemos melhorar? Escreva aqui. Toda mensagem é lida pela equipe.</p>'
  '<form id="sugForm"><textarea id="sugMsg" maxlength="1000" placeholder="Escreva sua sugestão, ideia ou pedido" required></textarea>'
  '<div class="dup"><input id="sugNome" maxlength="80" placeholder="Seu nome (opcional)"><input id="sugLocal" maxlength="80" placeholder="Sua localidade (opcional)"></div>'
  '<button class="btn gold" type="submit" id="sugBtn">Enviar sugestão</button><div id="sugRes" aria-live="polite"></div></form></section>')
SOBRE = ('<main class="sb">'
  '<section class="card sb-c"><div class="kick">Sobre o portal</div><h2>Os banners oficiais de 2027, prontos com o nome da sua localidade</h2>'
  '<p class="sb-t">Este portal foi desenvolvido para disponibilizar os materiais oficiais da identidade visual de <b>2027 — O Ano do Aperfeiçoamento</b> (Efésios 4:13), '
  'possibilitando a personalização dos banners com o nome de cada setor ou cidade, em conformidade com o padrão visual estabelecido.</p>'
  '<p class="sb-t">De forma prática, rápida e acessível, os materiais podem ser personalizados diretamente pelo celular ou computador, '
  'sem a necessidade de cadastro, instalação de aplicativos ou conhecimentos técnicos em design.</p>'
  '<p class="sb-t">A plataforma também disponibiliza o carrossel oficial para as redes sociais e a contagem regressiva para o Culto da Virada, '
  'promovendo a <b>unidade</b>, a <b>excelência</b> e a <b>padronização</b> da comunicação em todo o Campo de Campinas.</p>'
  '<div class="sb-q"><div class="kick">Por que este portal existe</div>'
  '<p><b>Facilitar a vida de todos.</b> Cada setor e cada igreja tem a sua arte pronta, sem depender de designer e sem esperar ninguém.</p>'
  '<p><b>Uma só identidade.</b> Todas as artes seguem o mesmo padrão visual (cores, fontes, logo e posição do nome), para que a AD Campinas fale com uma só voz em todos os lugares.</p>'
  '<p class="sb-l">Seguindo a orientação do nosso líder, <b>Bispo Oídes José do Carmo</b>, juntamente com o Líder de Mídia, <b>Pr. Henrique Cesar</b>.</p></div>'
  '<div class="sb-n"><div><b>4</b><span>abas de banners</span></div><div><b>6</b><span>formatos por nome</span></div>'
  '<div><b>8</b><span>slides de carrossel</span></div><div><b>5:30</b><span>de countdown da virada</span></div></div></section>'
  '<section class="card sb-c"><div class="kick">Como usar</div><h2>Em 3 passos</h2>'
  '<figure class="sb-tut"><video src="videos/tutorial-obreiro-digital.mp4" poster="videos/tutorial-obreiro-digital.jpg" controls playsinline preload="none"></video>'
  '<figcaption>Vídeo tutorial com o Obreiro Digital: o portal passo a passo, em 3 minutos e meio.</figcaption></figure><ol class="sb-p">'
  '<li><i>1</i><div><b>Digite</b>Escolha a aba e escreva o nome da localidade (bairro ou cidade, no Brasil ou no exterior). Para fazer vários de uma vez, coloque um nome por linha. '
  'Igrejas com o mesmo nome usam I, II, III (ex.: Vila Rosa II).</div></li>'
  '<li><i>2</i><div><b>Confira</b>Toque em <em>Conferir nomes</em>. O portal acerta a grafia, avisa se algum nome não foi encontrado e mostra a prévia de todos os formatos.</div></li>'
  '<li><i>3</i><div><b>Baixe</b>Baixe uma arte por vez, todas juntas em .zip ou toque em <em>Gerar pasta no Drive</em> para receber um link e mandar no WhatsApp.</div></li></ol>'
  '<ul class="sb-d"><li><b>iPhone:</b> as artes abrem a tela de compartilhar. Toque em <em>Salvar imagem</em> para guardar em Fotos.</li>'
  '<li><b>Android:</b> as imagens vão direto para a Galeria.</li>'
  '<li><b>Gráfica:</b> o telão também sai em PDF (50,80 × 28,58 cm, 300 dpi).</li>'
  '<li><b>Nomes aceitos:</b> as congregações da AD Campinas no Brasil e no exterior, da lista oficial da secretaria (pode escrever como no anuário: Jd., Res., Prq.). Se o nome não for aceito, confira a grafia ou peça a inclusão à secretaria.</li></ul></section>'
  '<section class="card sb-c"><div class="kick">O que tem no portal</div><h2>Todo o conteúdo</h2>'
  '<div class="sb-a"><h3>AD Campinas</h3><p>A aba principal. Banners com <b>AD CAMPINAS - SETOR</b> no topo, em 6 formatos: telão, feed, stories, capas do YouTube e do Facebook e foto de perfil.</p>'
  + mini(WEB, 'ad', TODOS) +
  '<h4>Carrossel: o que significa ser aperfeiçoado?</h4><p>8 slides explicando Efésios 4:13, em 2 modelos, para postar no Instagram e no Facebook. Pacotes para o feed (1080×1350) e para os stories (1080×1920).</p>'
  '<div class="sb-g sb-cr">' + ''.join(f'<figure><img src="{_C}mini/{i:02d}.jpg" alt="Slide {i}" loading="lazy"></figure>' for i in range(1, 9)) + '</div>'
  + abre('ad', 'AD Campinas') + '</div>'
  '<div class="sb-a"><h3>CONEMAD-GO</h3><p>As mesmas artes com a logo e o presidente da CONEMAD-GO. No topo entra só o nome da cidade de Goiás.</p>'
  + mini(CON, 'conemad', TODOS) + abre('conemad', 'CONEMAD-GO') + '</div>'
  '<div class="sb-a"><h3>Natal</h3><p>Banner de Natal com o nome da localidade, em telão, feed e stories.</p>'
  + mini(WEB / 'natal', 'natal', tuple(POS_F)) + abre('natal', 'Natal') + '</div>'
  '<div class="sb-a"><h3>Ano Novo</h3><p>Banner de Ano Novo com o nome da localidade, em telão, feed e stories, e o <b>countdown do Culto da Virada</b>: '
  '5 minutos de contagem até a meia-noite, "Feliz Ano Novo!" e o banner em tela cheia (1920×1080, sem som). Dê play às 23h55.</p>'
  + mini(WEB / 'anonovo', 'anonovo', tuple(POS_F)) +
  '<div class="sb-g"><figure class="sb-v"><img src="videos/previa-culto-da-virada.jpg" alt="Countdown do Culto da Virada" loading="lazy"><figcaption>Countdown (prévia na aba)</figcaption></figure></div>'
  + abre('anonovo', 'Ano Novo') + '</div>'
  + (f'<div class="sb-a"><h3>Artes prontas no Drive</h3><p>Pasta do Google Drive com as artes oficiais do designer, para quem precisar dos arquivos originais.</p>'
  f'<a class="btn dark sb-ir" href="{DRIVE}" target="_blank" rel="noopener">Abrir a pasta no Drive</a></div>' if MOSTRAR_DRIVE else '') +
  '</section>' + SUGESTOES + '</main>')

# o código do portal vira uma função para poder reiniciar ao trocar de aba
pjs = block('portal-js').strip()
assert pjs.startswith('(async()=>{') and pjs.endswith('})();')
pjs = 'var iniciar=async()=>{' + pjs[len('(async()=>{'):-len('})();')] + '};'
TROCA = """(()=>{const raiz=document.getElementById('raiz'),MOLDE=raiz.innerHTML,cache={ad:STATE};let atual=null,ocupado=false;
const marcar=(p,ld)=>document.querySelectorAll('.abas a[data-p]').forEach(a=>{a.classList.toggle('on',a.dataset.p===p);a.classList.toggle('load',!!ld&&a.dataset.p===p);});
async function abrir(p){if(p===atual||ocupado)return;ocupado=true;
  try{if(p==='sobre'){STATE=cache.ad;raiz.innerHTML=MOLDE;sobre();marcar(p);atual=p;scrollTo(0,0);return;}
    if(!cache[p]){marcar(p,true);cache[p]=await fetch(p+'.json?v=__VER__').then(r=>{if(!r.ok)throw 0;return r.json();});}
    STATE=cache[p];raiz.innerHTML=MOLDE;
    for(const[sel,prop,val]of(STATE.ui||[])){const el=raiz.querySelector(sel);if(el)el[prop]=val;}
    if(STATE.extra)raiz.querySelector('.show').insertAdjacentHTML('afterend','<section class="card xtra">'+STATE.extra+'</section>');
    marcar(p);const vem=atual==='sobre';atual=p;await iniciar();if(vem)scrollTo(0,0);}
  catch(e){marcar(atual);alert('Não foi possível abrir esta aba. Confira a internet e tente de novo.');}
  finally{ocupado=false;}}
function sobre(){document.title='Sobre o portal · 2027 Ano do Aperfeiçoamento — AD Campinas';
  const st=raiz.querySelector('.steps');if(st)st.remove();const cta=raiz.querySelector('.sug-cta');if(cta)cta.remove();raiz.querySelector('main.app').outerHTML=SOBRE;
  const d=document.createElement('div');d.className='hero-logo lg';logoGlobo(d,STATE.logoAnim.src,STATE.logoAnim.coef);raiz.querySelector('.brand').before(d);}
document.addEventListener('submit',async e=>{if(e.target.id!=='sugForm')return;e.preventDefault();
  const $=id=>document.getElementById(id),b=$('sugBtn'),r=$('sugRes'),msg=$('sugMsg').value.trim();
  if(msg.length<5){r.className='er';r.textContent='Escreva a sua sugestão.';return;}
  b.disabled=true;b.textContent='Enviando…';r.textContent='';
  try{const j=await fetch(cache.ad.driveApi,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},
      body:JSON.stringify({acao:'sugestao',mensagem:msg,nome:$('sugNome').value,localidade:$('sugLocal').value,aba:'portal'})}).then(x=>x.json());
    if(!j.ok)throw new Error(j.erro||'falha');
    e.target.reset();r.className='ok';r.textContent='Obrigado! Sua sugestão foi recebida.';}
  catch(err){r.className='er';r.textContent='Não foi possível enviar agora. Confira a internet e tente de novo.';}
  finally{b.disabled=false;b.textContent='Enviar sugestão';}});
document.addEventListener('click',async e=>{if(!e.target.closest('a[data-sug]'))return;e.preventDefault();await abrir('sobre');const ir=()=>{const s=document.getElementById('sugestoes');if(s)s.scrollIntoView({block:'start'});};[0,300,800,1500,2500].forEach(t=>setTimeout(ir,t));setTimeout(()=>{const m=document.getElementById('sugMsg');if(m)m.focus({preventScroll:true});},2600);});
document.addEventListener('click',e=>{const a=e.target.closest('a[data-p]');if(!a)return;e.preventDefault();abrir(a.dataset.p);});
if(location.hash)history.replaceState(null,'',location.pathname+location.search);
abrir('ad');})(); // sempre abre na aba AD Campinas"""

# Brilho do título da capa em momentos sorteados: reflexo a cada 5–11 s e faíscas a cada 1,5–4 s,
# sempre em pontos que caem sobre as letras (lidos dos pixels da imagem). Funciona também depois de trocar de aba.
BRILHO = """(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
const r=(a,b)=>a+Math.random()*(b-a);let pts=null,src='';
function pontos(img){if(src===img.src&&pts)return pts;src=img.src;pts=[];const W=160,H=Math.round(W*img.naturalHeight/img.naturalWidth)||1;
  const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.drawImage(img,0,0,W,H);const d=x.getImageData(0,0,W,H).data;
  for(let j=0;j<H;j++)for(let i=0;i<W;i++)if(d[(j*W+i)*4+3]>200)pts.push([i/W,j/H]);return pts;}
function alvo(){const t=document.querySelector('.hero .tw');if(!t)return null;const img=t.querySelector('img');
  if(!img.complete||!img.naturalWidth)return null;t.style.setProperty('--tm','url("'+img.src+'")');return [t,img];}
function varrer(){const a=alvo();if(a){const t=a[0];t.style.setProperty('--ang',r(95,125)+'deg');t.style.setProperty('--dur',r(1.2,2.2)+'s');
  t.classList.remove('go');void t.offsetWidth;t.classList.add('go');}setTimeout(varrer,r(5000,11000));}
function faisca(){const a=alvo();if(a){const p=pontos(a[1]);if(p.length){const q=p[Math.floor(Math.random()*p.length)],g=document.createElement('i');
  g.className='gl';g.style.left=q[0]*100+'%';g.style.top=q[1]*100+'%';g.style.setProperty('--s',r(.55,1.1));a[0].appendChild(g);setTimeout(()=>g.remove(),1200);}}
  setTimeout(faisca,r(1500,4000));}
setTimeout(varrer,r(1500,4000));setTimeout(faisca,r(800,2000));})();"""
body = fill(block('portal-body').replace('{{abas}}', ABAS))
import hashlib
# vida no fundo: luzes douradas que passeiam, 2 reflexos de prisma girando devagar e brilhos de diamante que cintilam e somem
_r = __import__('random').Random(2027)
def _pos():  # brilhos mais nas laterais, onde não há conteúdo
    return (_r.choice([_r.uniform(2, 16), _r.uniform(84, 98), _r.uniform(2, 98)]), _r.uniform(4, 96))
VIDA = ('<div class="vida" aria-hidden="true"><i class="lz a"></i><i class="lz b"></i><i class="lz c"></i><i class="rf r1"></i><i class="rf r2"></i>'
        + ''.join(f'<i class="g" style="--x:{x:.1f}%;--y:{y:.1f}%;--s:{_r.choice([14, 18, 22, 26, 34])}px;--t:{_r.uniform(7, 13):.1f}s;--d:-{_r.uniform(0, 13):.1f}s"></i>'
                  for x, y in (_pos() for _ in range(16))) + '</div>')
CJSON = json.dumps(CONEMAD, ensure_ascii=False)
FJSON = {k: json.dumps(v, ensure_ascii=False) for k, v in FESTAS.items()}
TROCA = TROCA.replace('__VER__', hashlib.md5((CJSON + ''.join(FJSON.values())).encode()).hexdigest()[:10])  # versão nova sempre fura o cache
index = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>{html.escape(DEFAULTS["titulo"])}</title><style>{fill(block("portal-css"))}</style></head><body>\n'
         f'{VIDA}<div id="raiz">{body}</div>\n<script>{block("core")}</script><script>{LOGO_JS}\nvar STATE={js(DEFAULTS)},SOBRE={js(SOBRE)};{pjs}\n{TROCA}</script><script>{BRILHO}</script></body></html>')
(ROOT / 'index.html').write_text(index, encoding='utf-8')
(ROOT / 'conemad.json').write_text(CJSON, encoding='utf-8')
for k, v in FJSON.items():
    (ROOT / f'{k}.json').write_text(v, encoding='utf-8')
# link antigo da página separada leva para o portal
(ROOT / 'conemad.html').write_text('<!doctype html><meta charset="utf-8"><title>CONEMAD-GO</title>'
    '<meta http-equiv="refresh" content="0;url=index.html"><script>location.replace("index.html")</script>', encoding='utf-8')
for n in ('gerador.html', 'index.html', 'conemad.json', 'natal.json', 'anonovo.json'):
    print(n, round((ROOT / n).stat().st_size / 1e6, 2), 'MB')
