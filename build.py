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
    'logo': data_url('logo-adcampinas.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — AD Campinas', 'incluirSede': False, 'estrito': True,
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

# 2) Portal único (index.html) com abas: AD Campinas (já carregada) e CONEMAD-GO (baixada ao abrir a aba, conemad.json)
DRIVE = 'https://drive.google.com/drive/folders/1gxvuN3mobyHK-Ow01GV7lzmCzjIXinJT'
# Endereço do Apps Script (apps-script/COMO-INSTALAR.md). Vazio = botão "Gerar pasta no Drive" escondido.
import os
DRIVE_API = os.environ.get('DRIVE_API', 'https://script.google.com/macros/s/AKfycbxizXoiJifI8ehcjPkaqLFgmW5bIlnXzFW6J17Lpc1hKxTE4p_9mw_jeqxd6NTfOieJ/exec')  # Drive da conta davicaffagnicb
DEFAULTS['driveApi'] = DRIVE_API
ABAS = ('<a href="#ad" data-p="ad" class="on">AD Campinas</a><a href="#conemad" data-p="conemad">CONEMAD-GO</a>'
        '<a href="#natal" data-p="natal">Natal</a><a href="#anonovo" data-p="anonovo">Ano Novo</a>'
        f'<a class="drive" href="{DRIVE}" target="_blank" rel="noopener">Artes prontas no Drive</a>')

# CONEMAD-GO: mesmas artes oficiais com logo e presidente da CONEMAD-GO (conemad_artes.py); no cabeçalho só o nome da cidade
CON = WEB / 'conemad'
POS_C = {**POS, 'perfil': {'x': .5, 'y': .785, 'size': .03, 'maxW': .44, 'align': 'center', 'logo': OFF}}
CONEMAD = {**DEFAULTS, 'driveApi': DRIVE_API, 'logo': data_url('logo-conemad.png'), 'titulo': '2027 · Ano do Aperfeiçoamento — CONEMAD-GO',
    'marca': 'CONEMAD-GO', 'msgFora': 'Não encontramos esta cidade de Goiás. Confira a grafia (use só o nome da cidade).',
    'zipNome': 'Banners-CONEMAD-GO-2027.zip', 'incluirSede': False, 'estrito': True, 'exemplo': 'Sua Cidade',
    'setores': [n.strip() for n in (WEB / 'cidades-go.txt').read_text(encoding='utf-8').splitlines() if n.strip()],
    'typo': {**DEFAULTS['typo'], 'prefixo': '', 'vazio': ''},
    'formats': {k: {'img': 'data:image/jpeg;base64,' + base64.b64encode((CON / v).read_bytes()).decode(),
                    'cfg': {**POS_C[k], 'cov': {'on': False, 'x': .5, 'y': .9, 'w': .09, 'h': .1}}} for k, v in ARTS.items()},
    # textos da página que mudam nesta aba: [seletor, propriedade, valor]
    'ui': [['.brand', 'innerHTML', '<span class="oline"></span>CONEMAD-GO<span class="oline"></span>'],
           ['.panel h2', 'textContent', 'Sua cidade'],
           ['.panel .help', 'innerHTML', 'Só o nome da cidade de Goiás, na fonte e na posição oficiais da arte. Para várias igrejas na mesma cidade, use I, II, III.'],
           ['#setor', 'placeholder', 'Caldas Novas\nItaberaí'],
           ['footer', 'innerHTML', '<div class="oline"></div>CONEMAD-GO · 2027 Ano do Aperfeiçoamento · Efésios 4:13']]}

# Natal e Ano Novo (comemorativas/gerar.py, sem cabeçalho): telão, feed e stories, com "AD CAMPINAS GOIÂNIA - SETOR" no topo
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
FESTAS['anonovo']['extra'] = ('<div class="cd"><div class="kick">Para o telão do culto</div><h2>Countdown do Culto da Virada</h2>'
    '<p class="help">5 minutos de contagem, "Feliz Ano Novo!" e o banner em tela cheia (5min30s, 1920×1080, sem som). Dê play às 23h55 para virar o ano junto com a contagem.</p>'
    '<video src="videos/previa-culto-da-virada.mp4" poster="videos/previa-culto-da-virada.jpg" controls muted playsinline preload="none"></video>'
    '<ol class="cd-l"><li><b>0:00 – 5:00</b>Contagem com relógio dourado e frases para a virada (Efésios 4:13)</li>'
    '<li><b>4:50</b>Números gigantes nos últimos 10 segundos</li>'
    '<li><b>5:00</b>Clarão dourado e "Feliz Ano Novo!" (meia-noite)</li>'
    '<li><b>5:06 – 5:30</b>Banner do Ano do Aperfeiçoamento em tela cheia</li></ol>'
    f'<a class="btn gold" href="{VIDEO_DRIVE}" target="_blank" rel="noopener">Baixar countdown completo</a>'
    '<small>Prévia de demonstração (o começo e todo o final). O vídeo completo, em alta qualidade, abre no Google Drive para baixar.</small></div>')

# Carrossel "O que significa ser aperfeiçoado?" (carrossel/gerar.py): só na aba AD Campinas, para os irmãos postarem
# (definido depois de CONEMAD e FESTAS para não ser herdado pelas outras abas)
_C = 'downloads/carrossel/'
DEFAULTS['extra'] = ('<div class="cd"><div class="kick">Para as redes sociais</div><h2>Carrossel: o que significa ser aperfeiçoado?</h2>'
    '<p class="help">8 slides que explicam Efésios 4:13 e a importância do aperfeiçoamento em 2027. Toque num slide para ver em tamanho real; '
    'para postar, baixe o pacote do feed (1080×1350) ou dos stories (1080×1920).</p><div class="cr-g">'
    + ''.join(f'<a href="{_C}feed/{i:02d}.jpg" target="_blank" rel="noopener"><img src="{_C}mini/{i:02d}.jpg" alt="Slide {i} de 8" loading="lazy"></a>' for i in range(1, 9))
    + f'</div><a class="btn gold" href="{_C}Carrossel-Aperfeicoamento-Feed.zip" download>Baixar carrossel do feed (.zip)</a>'
    f'<a class="btn dark cr-b" href="{_C}Carrossel-Aperfeicoamento-Stories.zip" download>Baixar versão stories (.zip)</a>'
    '<small>Poste os slides na ordem, de 1 a 8, como carrossel no Instagram ou Facebook.</small></div>')

# Logo AD Campinas animada no topo (camadas em drive/web/logo-anim, feitas a partir de logo-adcampinas.png).
# Só nas abas da AD (AD Campinas, Natal, Ano Novo); a CONEMAD-GO continua com a logo dela, parada.
LOGO_ANIM = {'src': {k: data_url(f'logo-anim/{v}') for k, v in (('aneis', 'aneis.webp'), ('disco', 'disco.png'), ('trigo', 'trigo.png'))},
             'coef': json.loads((WEB / 'logo-anim' / 'perfil.json').read_text())['coef']}
LOGO_JS = (WEB / 'logo-anim' / 'logo.js').read_text(encoding='utf-8')
DEFAULTS['logoAnim'] = LOGO_ANIM
for f in FESTAS.values():
    f['logoAnim'] = LOGO_ANIM

# o código do portal vira uma função para poder reiniciar ao trocar de aba
pjs = block('portal-js').strip()
assert pjs.startswith('(async()=>{') and pjs.endswith('})();')
pjs = 'var iniciar=async()=>{' + pjs[len('(async()=>{'):-len('})();')] + '};'
TROCA = """(()=>{const raiz=document.getElementById('raiz'),MOLDE=raiz.innerHTML,cache={ad:STATE};let atual=null,ocupado=false;
const marcar=(p,ld)=>document.querySelectorAll('.abas a[data-p]').forEach(a=>{a.classList.toggle('on',a.dataset.p===p);a.classList.toggle('load',!!ld&&a.dataset.p===p);});
async function abrir(p){if(p===atual||ocupado)return;ocupado=true;
  try{if(!cache[p]){marcar(p,true);cache[p]=await fetch(p+'.json?v=__VER__').then(r=>{if(!r.ok)throw 0;return r.json();});}
    STATE=cache[p];raiz.innerHTML=MOLDE;
    for(const[sel,prop,val]of(STATE.ui||[])){const el=raiz.querySelector(sel);if(el)el[prop]=val;}
    if(STATE.extra)raiz.querySelector('.panel').insertAdjacentHTML('beforeend',STATE.extra);
    marcar(p);atual=p;await iniciar();}
  catch(e){marcar(atual);alert('Não foi possível abrir esta aba. Confira a internet e tente de novo.');}
  finally{ocupado=false;}}
document.addEventListener('click',e=>{const a=e.target.closest('.abas a[data-p]');if(!a)return;e.preventDefault();abrir(a.dataset.p);});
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
CJSON = json.dumps(CONEMAD, ensure_ascii=False)
FJSON = {k: json.dumps(v, ensure_ascii=False) for k, v in FESTAS.items()}
TROCA = TROCA.replace('__VER__', hashlib.md5((CJSON + ''.join(FJSON.values())).encode()).hexdigest()[:10])  # versão nova sempre fura o cache
index = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>{html.escape(DEFAULTS["titulo"])}</title><style>{fill(block("portal-css"))}</style></head><body>\n'
         f'<div id="raiz">{body}</div>\n<script>{block("core")}</script><script>{LOGO_JS}\nvar STATE={js(DEFAULTS)};{pjs}\n{TROCA}</script><script>{BRILHO}</script></body></html>')
(ROOT / 'index.html').write_text(index, encoding='utf-8')
(ROOT / 'conemad.json').write_text(CJSON, encoding='utf-8')
for k, v in FJSON.items():
    (ROOT / f'{k}.json').write_text(v, encoding='utf-8')
# link antigo da página separada leva para o portal
(ROOT / 'conemad.html').write_text('<!doctype html><meta charset="utf-8"><title>CONEMAD-GO</title>'
    '<meta http-equiv="refresh" content="0;url=index.html"><script>location.replace("index.html")</script>', encoding='utf-8')
for n in ('gerador.html', 'index.html', 'conemad.json', 'natal.json', 'anonovo.json'):
    print(n, round((ROOT / n).stat().st_size / 1e6, 2), 'MB')
