"""Carrossel "O que é ser aperfeiçoado?" (Efésios 4:13) — feed 1080x1350 e stories 1080x1920.
Uso: python carrossel/gerar.py   -> carrossel/feed/NN.jpg e carrossel/stories/NN.jpg
"""
import pathlib, shutil, subprocess, sys
from PIL import Image

AQUI = pathlib.Path(__file__).parent.resolve()
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / 'comemorativas'))
from gerar import foto  # noqa: E402

PEDRA = RAIZ / 'motion' / 'telao' / 'assets' / 'img'

SLIDES = [
    dict(img='pedras', kicker='2027 · Ano do Aperfeiçoamento',
         titulo='O que significa<br>ser <b>aperfeiçoado</b>?',
         corpo='Entenda o versículo que vai guiar a nossa igreja durante todo o ano.',
         extra='<div class="arraste">Arraste para o lado →</div>'),
    dict(img='carvao', kicker='O versículo do ano',
         titulo='Efésios 4:13',
         corpo='“Até que todos cheguemos à unidade da fé e ao conhecimento do Filho de Deus, '
               'a varão perfeito, <b>à medida da estatura completa de Cristo</b>.”'),
    dict(img='s0', kicker='A palavra',
         titulo='Aperfeiçoar não é<br>ficar perfeito<br>de uma vez',
         corpo='No verso 12, Paulo usa a palavra grega <b>katartismós</b>: ajustar, restaurar, preparar. '
               'É o mesmo verbo usado para os discípulos que <b>consertavam as redes</b> (Mateus 4:21).'),
    dict(img='s1', kicker='A pedra bruta',
         titulo='Deus começa<br>onde nós estamos',
         corpo='Ele nos encontra como pedra bruta e não desiste da obra. '
               '“Aquele que em vós começou a boa obra <b>a aperfeiçoará</b> até ao dia de Jesus Cristo.”',
         ref='Filipenses 1:6'),
    dict(img='s2', kicker='Juntos',
         titulo='Ninguém é<br>lapidado sozinho',
         corpo='Cristo deu à igreja apóstolos, profetas, evangelistas, pastores e mestres '
               '“<b>para o aperfeiçoamento dos santos</b>”. A igreja é a oficina do Lapidador.',
         ref='Efésios 4:11-12'),
    dict(img='s3', kicker='Os três alvos',
         titulo='Para onde<br>estamos indo?',
         corpo='<span class="n">1</span><b>Unidade da fé</b>: um só corpo.<br>'
               '<span class="n">2</span><b>Conhecer o Filho</b>: intimidade com Jesus.<br>'
               '<span class="n">3</span><b>Estatura de Cristo</b>: ser como Jesus.',
         lista=True),
    dict(img='s4', kicker='Por que isso importa',
         titulo='Maturidade<br>dá firmeza',
         corpo='Para que “não sejamos mais meninos, inconstantes, levados por todo vento de doutrina”, '
               'mas que, <b>seguindo a verdade em amor</b>, cresçamos em tudo naquele que é a cabeça, Cristo.',
         ref='Efésios 4:14-15'),
    dict(img='diamante', kicker='Em 2027',
         titulo='Deixe-se<br><b>lapidar</b>',
         corpo='<span class="n">•</span>Palavra todos os dias<br><span class="n">•</span>Oração e comunhão<br>'
               '<span class="n">•</span>Ensino na igreja<br><span class="n">•</span>Servir com os seus dons',
         lista=True, final=True),
]

FMT = {'feed': (1080, 1350), 'stories': (1080, 1920)}
LINHA = 903 / 1080


def html(i, sl, fmt):
    w, h = FMT[fmt]
    st = fmt == 'stories'
    ly = round(LINHA * h)
    top, bot = (250, ly - 40) if st else (70, ly - 36)
    z = 1.1 if st else 1.0
    img = {'pedras': ('assets/pedras.webp', 'width:{}px'.format(round(820 * z))),
           'diamante': ('assets/diamante.png', 'height:{}px'.format(round(230 * z)))}.get(
        sl['img'], (f'assets/{sl["img"]}.png', 'height:{}px'.format(round(220 * z))))
    ref = f'<div class="ref">{sl["ref"]}</div>' if sl.get('ref') else ''
    fim = ('<div class="lema">Lapidados por Deus,<br>para refletir a Sua glória!</div>' if sl.get('final') else '')
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face{{font-family:G;src:url(assets/Gilroy-ExtraBold.otf);font-weight:800}}
@font-face{{font-family:G;src:url(assets/Gilroy-Light.otf);font-weight:300}}
@font-face{{font-family:P;src:url(assets/Poppins-Bold.ttf);font-weight:700}}
@font-face{{font-family:P;src:url(assets/Poppins-SemiBold.ttf);font-weight:600}}
@font-face{{font-family:AG;src:url(assets/AppleGaramond-Italic.ttf);font-style:italic}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden}}
.bg{{position:absolute;inset:0;background:url(assets/fundo.webp) center/auto 100%}}
.glow{{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(255,236,190,.95) 0%,rgba(255,214,140,.45) 32%,rgba(255,200,120,0) 68%)}}
.col{{position:absolute;left:{70 if st else 90}px;right:{70 if st else 90}px;top:{top}px;height:{bot-top}px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.pic img{{display:block;margin:0 auto {round(26*z)}px}}
.kicker{{font:700 {round(24*z)}px P;letter-spacing:.3em;text-transform:uppercase;color:#a8701e;padding-left:.3em}}
h1{{margin-top:{round(18*z)}px;font:italic {round(86*z)}px/1.02 AG;color:#5a2a06}}
h1 b{{font:800 {round(84*z)}px G;letter-spacing:-.02em;background:url(assets/ouro.webp) center/cover;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 2px 0 rgba(90,42,6,.35))}}
.rule{{width:{round(140*z)}px;height:3px;margin:{round(30*z)}px auto;background:url(assets/ouro.webp) center/cover}}
.corpo{{font:300 {round(40*z)}px/1.42 G;color:#4a2306}}
.corpo b{{font-weight:800;color:#7a3c0c}}
.lista{{text-align:left;line-height:1.75}}
.n{{display:inline-block;width:1.5em;height:1.5em;margin-right:.55em;border-radius:50%;text-align:center;line-height:1.5em;font:800 .78em/1.92em G;
  color:#fff;background:#8C4A12;vertical-align:.1em}}
.ref{{margin-top:{round(22*z)}px;font:700 {round(22*z)}px P;letter-spacing:.22em;text-transform:uppercase;color:#a8701e}}
.arraste{{margin-top:{round(40*z)}px;font:700 {round(22*z)}px P;letter-spacing:.2em;text-transform:uppercase;color:#7a4413;
  border:2px solid #c9993f;border-radius:40px;padding:{round(14*z)}px {round(30*z)}px}}
.lema{{margin-top:{round(34*z)}px;font:italic {round(46*z)}px/1.15 AG;color:#8C3604}}
.rod{{position:absolute;left:{round(70*z)}px;right:{round(70*z)}px;top:{ly+20}px;display:flex;justify-content:space-between;align-items:center;
  font:700 {round(19*z)}px P;letter-spacing:.16em;text-transform:uppercase;color:#7a4413}}
.rod img{{height:{round(54*z)}px}}
</style></head><body><div class="bg"></div><div class="glow"></div>
<div class="col"><div class="pic"><img src="{img[0]}" style="{img[1]}"></div>
<div class="kicker">{sl['kicker']}</div><h1>{sl['titulo']}</h1><div class="rule"></div>
<div class="corpo{' lista' if sl.get('lista') else ''}">{sl['corpo']}</div>{ref}{sl.get('extra', '')}{fim}</div>
<div class="rod"><span>AD Campinas Goiânia</span><img src="assets/logo-adcampinas.png"><span>{i + 1} / {len(SLIDES)}</span></div>
<script>addEventListener('load',()=>{{const r=document.querySelector('.pic img').getBoundingClientRect(),g=document.querySelector('.glow'),d=Math.max(r.width,r.height)*1.9;
Object.assign(g.style,{{left:(r.left+r.width/2-d/2)+'px',top:(r.top+r.height/2-d/2)+'px',width:d+'px',height:d+'px'}});}});</script>
</body></html>"""


def main():
    a = AQUI / 'assets'
    a.mkdir(exist_ok=True)
    for f in (RAIZ / 'comemorativas' / 'assets').iterdir(): shutil.copy(f, a / f.name)
    for n in ['carvao', 's0', 's1', 's2', 's3']: shutil.copy(PEDRA / f'{n}.png', a / f'{n}.png')
    shutil.copy(PEDRA / 's4.png', a / 's4.png')
    for fmt, (w, h) in FMT.items():
        (AQUI / fmt).mkdir(exist_ok=True)
        for i, sl in enumerate(SLIDES):
            arq = AQUI / f'_{fmt}-{i}.html'
            arq.write_text(html(i, sl, fmt), encoding='utf-8')
            png = AQUI / f'_{fmt}-{i}.png'
            foto(arq, png, w, h)
            im = Image.open(png).convert('RGB'); assert im.size == (w, h)
            im.save(AQUI / fmt / f'{i + 1:02d}.jpg', quality=93)
            png.unlink(); arq.unlink()
        print(fmt, len(SLIDES))


if __name__ == '__main__':
    main()
