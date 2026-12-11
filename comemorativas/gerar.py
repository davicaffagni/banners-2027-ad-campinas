"""Artes de Natal e Ano Novo (identidade 2027 Ano do Aperfeiçoamento).
Monta um HTML por tema/formato e fotografa com o Chrome headless.
Uso: python comemorativas/gerar.py [--cab "AD CAMPINAS GOIÂNIA"]
  sem --cab: sai sem cabeçalho (o portal escreve "AD CAMPINAS GOIÂNIA - SETOR")  -> drive/web/<tema>/
  com --cab: escreve o cabeçalho fixo (usado no fim do countdown)               -> comemorativas/saida/
"""
import pathlib, subprocess, sys
from PIL import Image

AQUI = pathlib.Path(__file__).parent.resolve()
RAIZ = AQUI.parent
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

FORMATOS = {  # w, h, s (escala do texto), topo do conteúdo, y do cabeçalho (fração da altura, igual ao portal)
    'telao':   dict(w=1920, h=1080, s=1.00, cab=.0384),
    'feed':    dict(w=1080, h=1440, s=0.86, cab=.1100),
    'stories': dict(w=1080, h=1920, s=0.86, cab=.1500),
}

TEMAS = {
    'natal': dict(
        titulo='<span class="it">Feliz</span> <span class="ouro">Natal!</span>',
        frase='Cristo nasceu: Ele é a medida<br>da nossa plenitude.',
        ref='Efésios 4:13',
        topo='diamante'),
    'anonovo': dict(
        titulo='<span class="it">Feliz</span> <span class="ouro">Ano Novo!</span>',
        frase='“Até que todos cheguemos (...) à medida<br>da estatura da plenitude de Cristo.”',
        ref='Efésios 4:13',
        topo='pedras'),
}

CSS = r"""
@font-face{font-family:G;src:url(assets/Gilroy-ExtraBold.otf);font-weight:800}
@font-face{font-family:G;src:url(assets/Gilroy-Light.otf);font-weight:300}
@font-face{font-family:P;src:url(assets/Poppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(assets/Poppins-SemiBold.ttf);font-weight:600}
@font-face{font-family:AG;src:url(assets/AppleGaramond-Italic.ttf);font-style:italic}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:{w}px;height:{h}px;overflow:hidden;background:#f3e2cf}
.bg{position:absolute;inset:0;background:url(assets/fundo.webp) center/cover}
.glow{position:absolute;left:50%;top:{gy}px;width:{gw}px;height:{gw}px;margin:-{gr}px 0 0 -{gr}px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,236,190,.95) 0%,rgba(255,214,140,.55) 28%,rgba(255,200,120,0) 68%)}
.rays{position:absolute;left:50%;top:{gy}px;width:{rw}px;height:{rw}px;margin:-{rr}px 0 0 -{rr}px;border-radius:50%;opacity:.55;
  background:repeating-conic-gradient(from 0deg,rgba(214,150,40,.55) 0deg 1.2deg,rgba(214,150,40,0) 1.2deg 9deg);
  -webkit-mask:radial-gradient(circle,#000 8%,rgba(0,0,0,.6) 30%,transparent 66%);mask:radial-gradient(circle,#000 8%,rgba(0,0,0,.6) 30%,transparent 66%)}
.cab{position:absolute;left:0;right:0;top:{cy}px;text-align:center;font:700 {cf}px P;letter-spacing:.06em;color:#7a4413}
.col{position:absolute;left:0;right:0;top:{ty}px;display:flex;flex-direction:column;align-items:center;text-align:center}
.top img{display:block;margin:0 auto}
h1{font-weight:400;line-height:1;white-space:nowrap;margin-top:{h1m}px}
h1 .it{font:italic {itf}px AG;color:#5a2a06;letter-spacing:-.01em}
h1 .ouro{font:800 {ouf}px G;letter-spacing:-.02em;background:url(assets/ouro.webp) center/cover;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 2px 0 rgba(90,42,6,.35))}
.tema{margin-top:{tm}px}
.frase{margin-top:{fm}px;font:italic {ff}px/1.15 AG;color:#6b3410}
.ref{margin-top:{rm}px;font:700 {rf}px P;letter-spacing:.22em;color:#a8701e;text-transform:uppercase}
.rule{margin-top:{lm}px;width:{lw}px;height:3px;background:url(assets/ouro.webp) center/cover}
.rod{margin-top:{om}px;display:flex;align-items:center;gap:{og}px;font:700 {of}px/1.35 P;color:#6b3410;text-align:left;text-transform:uppercase}
.rod .r{text-align:left}
.rod img{height:{lh}px}
.sp{position:absolute;width:{sp}px;height:{sp}px;margin:-{sph}px 0 0 -{sph}px;
  background:radial-gradient(circle,#fff 0 6%,rgba(255,240,200,.9) 10%,rgba(255,220,150,0) 46%),
  linear-gradient(90deg,transparent 47%,rgba(255,250,235,.95) 50%,transparent 53%),linear-gradient(0deg,transparent 47%,rgba(255,250,235,.95) 50%,transparent 53%);
  -webkit-mask:radial-gradient(circle,#000 30%,transparent 70%);mask:radial-gradient(circle,#000 30%,transparent 70%)}
"""


# tamanhos por tema/formato: topo (altura do diamante ou largura das pedras), título, tema, frase
TAM = {
    ('natal', 'telao'):     dict(top=300, it=150, ou=170, tema=0,   ff=50, br=True),
    ('natal', 'feed'):      dict(top=360, it=150, ou=172, tema=0,   ff=54, br=True),
    ('natal', 'stories'):   dict(top=520, it=180, ou=205, tema=0,   ff=66, br=True),
    ('anonovo', 'telao'):   dict(top=720, it=120, ou=124, tema=470, ff=42, br=False),
    ('anonovo', 'feed'):    dict(top=960, it=128, ou=132, tema=700, ff=48, br=True),
    ('anonovo', 'stories'): dict(top=1000, it=150, ou=156, tema=880, ff=58, br=True),
}
LINHA = 903 / 1080  # linha dourada do fundo (fração da altura)


def html(tema, fmt, cab):
    F, T, Z = FORMATOS[fmt], TEMAS[tema], TAM[(tema, fmt)]
    w, h = F['w'], F['h']
    v = h > w
    cy = round(F['cab'] * h)
    ly = round(LINHA * h)
    if tema == 'natal':
        top_h = Z['top']; top = f'<img src="assets/diamante.png" style="height:{top_h}px">'
    else:
        top_h = round(Z['top'] * 445 / 1300); top = f'<img src="assets/pedras.webp" style="width:{Z["top"]}px">'
    k = 1.0 if not v else (1.25 if fmt == 'feed' else 1.5)
    css = CSS + f"""
.bg{{background-size:auto 100%}}
.col{{position:absolute;left:0;right:0;top:{cy+50}px;height:{ly-cy-90}px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
h1{{font-size:{Z['it']}px;margin-top:14px}} h1 .it{{font-size:{Z['it']}px}} h1 .ouro{{font-size:{Z['ou']}px}}
.tema{{margin-top:{round(14*k)}px}} .frase{{font-size:{Z['ff']}px;margin-top:{round(22*k)}px}}
.ref{{font-size:{round(22*k)}px}}
.rod{{position:absolute;left:0;right:0;top:{ly+24}px;justify-content:center;margin:0;font-size:{17 if not v else (20 if fmt == "feed" else 25)}px;gap:30px}}
.rod img{{height:{70 if not v else (74 if fmt == "feed" else 96)}px}}
"""
    vals = dict(w=w, h=h, gy=0, gw=0, gr=0, rw=0, rr=0, cy=cy, cf=30, ty=0, h1m=0, itf=0, ouf=0, tm=0, fm=0, ff=0, rm=12, rf=22, lm=0, lw=0,
                om=0, og=30, of=17, lh=70, sp=120, sph=60)
    for kk, val in vals.items(): css = css.replace('{' + kk + '}', str(val))
    frase = T['frase'] if Z['br'] else T['frase'].replace('<br>', ' ')
    tema_img = f'<img class="tema" src="assets/tema.webp" style="width:{Z["tema"]}px">' if Z['tema'] else ''
    rod = ('<div class="rod"><div>Presidentes:<br>Bispo Oídes José do Carmo<br>Bispa Neusa César Carmo</div>'
           '<img src="assets/logo-adcampinas.png"><div class="r">Lapidados por Deus,<br>para refletir a Sua glória!</div></div>')
    # brilho atrás do topo: posição medida depois do layout, via script (o Chrome roda JS antes da foto)
    js = """<script>addEventListener('load',()=>{const t=document.querySelector('.top img').getBoundingClientRect();
const cx=t.left+t.width/2,cy=t.top+t.height*%s,R=Math.max(t.width,t.height);
for(const [sel,f] of [['.glow',%s],['.rays',%s]]){const e=document.querySelector(sel);if(!e)continue;const d=R*f;
Object.assign(e.style,{left:(cx-d/2)+'px',top:(cy-d/2)+'px',width:d+'px',height:d+'px',margin:0});}
document.querySelectorAll('.sp').forEach(e=>{const[dx,dy]=e.dataset.p.split(',').map(Number);e.style.left=(cx+dx*R)+'px';e.style.top=(cy+dy*R)+'px';});});</script>""" % (
        ('.5', '2.1', '3.2') if tema == 'natal' else ('.42', '0.75', '0'))
    sparks = ''
    if tema == 'natal':
        for dx, dy, sc in [(-.36, -.42, 1), (.4, -.3, .7), (.27, .36, .55), (-.42, .26, .6), (.06, -.62, .9)]:
            sparks += f'<div class="sp" data-p="{dx},{dy}" style="transform:scale({sc})"></div>'
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="bg"></div>{'<div class="rays"></div>' if tema == 'natal' else ''}<div class="glow"></div>
{f'<div class="cab">{cab}</div>' if cab else ''}
<div class="col"><div class="top">{top}</div><h1>{T['titulo']}</h1>{tema_img}
<div class="frase">{frase}</div><div class="ref">{T['ref']}</div></div>{rod}{sparks}{js}
</body></html>"""


def foto(arq_html, png, w, h):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--window-size={w},{h}', '--virtual-time-budget=4000', '--allow-file-access-from-files',
                    f'--screenshot={png}', arq_html.as_uri()], check=True, capture_output=True)


def main():
    cab = sys.argv[sys.argv.index('--cab') + 1] if '--cab' in sys.argv else ''
    for tema in TEMAS:
        for fmt, F in FORMATOS.items():
            arq = AQUI / f'_{tema}-{fmt}.html'
            arq.write_text(html(tema, fmt, cab), encoding='utf-8')
            png = AQUI / f'_{tema}-{fmt}.png'
            foto(arq, png, F['w'], F['h'])
            im = Image.open(png).convert('RGB')
            assert im.size == (F['w'], F['h']), im.size
            if cab:
                out = AQUI / 'saida' / f'{tema}-{fmt}-{F["w"]}x{F["h"]}.jpg'
            else:
                out = RAIZ / 'drive' / 'web' / tema / f'{fmt}-{F["w"]}x{F["h"]}.jpg'
            out.parent.mkdir(parents=True, exist_ok=True)
            im.save(out, quality=92)
            png.unlink(); arq.unlink()
            print(out.relative_to(RAIZ))


if __name__ == '__main__':
    main()
