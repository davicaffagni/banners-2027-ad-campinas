"""Carrossel "O que significa ser aperfeiçoado?" (Efésios 4:13) — feed 1080x1350 e stories 1080x1920.
v2 (panorâmico): o fundo é uma peça só, com a largura dos 8 slides, onde faixas douradas fluem da esquerda
para a direita e atravessam as emendas; a pedra vai sendo lapidada slide a slide (carvão -> diamante) sobre a
faixa e a luz do fundo aumenta até o diamante. Citações na Almeida Revista e Corrigida (ARC).
Uso: python carrossel/gerar.py [feed|stories]  -> carrossel/feed/NN.jpg e carrossel/stories/NN.jpg
"""
import math, pathlib, shutil, sys
from PIL import Image

AQUI = pathlib.Path(__file__).parent.resolve()
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / 'comemorativas'))
from gerar import foto  # noqa: E402

PEDRA = RAIZ / 'motion' / 'telao' / 'assets' / 'img'

SLIDES = [
    dict(img='pedras', kicker='2027 · Ano do Aperfeiçoamento',
         titulo='O que significa<br>ser <g>aperfeiçoado</g>?',
         corpo='Uma jornada em 8 passos pelo versículo que vai guiar a nossa igreja neste ano.',
         extra='<div class="arraste">Arraste para o lado <span>→</span></div>'),
    dict(img='carvao', kicker='O versículo do ano', titulo='Efésios 4:13',
         corpo='“Até que todos cheguemos à unidade da fé e ao conhecimento do Filho de Deus, '
               'a varão perfeito, <b>à medida da estatura completa de Cristo</b>.”',
         ref='Almeida Revista e Corrigida'),
    dict(img='s0', kicker='Onde tudo começa', titulo='Deus começa<br>onde nós estamos',
         corpo='Ele nos encontra como pedra bruta e não desiste da obra: “Aquele que em vós começou a boa obra '
               '<b>a aperfeiçoará</b> até ao Dia de Jesus Cristo.”',
         ref='Filipenses 1:6'),
    dict(img='s1', kicker='A palavra', titulo='Aperfeiçoar é<br>um processo',
         corpo='“Aperfeiçoamento” traduz o grego <b>katartismós</b>: ajustar, restaurar, preparar. '
               'A mesma raiz aparece quando os discípulos <b>consertavam as redes</b>.',
         ref='Efésios 4:12 · Mateus 4:21'),
    dict(img='s2', kicker='Juntos', titulo='Ninguém é<br>lapidado sozinho',
         corpo='Cristo deu à igreja apóstolos, profetas, evangelistas, pastores e doutores, '
               '“<b>querendo o aperfeiçoamento dos santos</b>”. A igreja é a oficina do Lapidador.',
         ref='Efésios 4:11-12'),
    dict(img='s3', kicker='Os três alvos', titulo='Para onde<br>estamos indo?',
         corpo='<span class="n">1</span><b>Unidade da fé</b>: um só corpo<br>'
               '<span class="n">2</span><b>Conhecer o Filho</b>: intimidade com Jesus<br>'
               '<span class="n">3</span><b>Estatura de Cristo</b>: ser como Jesus',
         lista=True, ref='Efésios 4:13'),
    dict(img='s4', kicker='O fruto', titulo='Maturidade<br>dá firmeza',
         corpo='Para que “não sejamos mais meninos inconstantes, levados em roda por todo vento de doutrina”, '
               'mas, “<b>seguindo a verdade em caridade</b>”, cresçamos em tudo em Cristo.',
         ref='Efésios 4:14-15'),
    dict(img='diamante', kicker='Em 2027', titulo='Deixe-se<br><g>lapidar</g>',
         corpo='<span class="n p"></span>Palavra todos os dias<br><span class="n p"></span>Oração e comunhão<br>'
               '<span class="n p"></span>Ensino na igreja<br><span class="n p"></span>Servir com os seus dons',
         lista=True, final=True),
]
N = len(SLIDES)
# cor do fundo no centro de cada slide: do chocolate (carvão) ao dourado claro (diamante); a passagem é contínua nas emendas
CORES = ['rgba(52,22,6,.90)', 'rgba(30,13,4,.93)', 'rgba(74,34,10,.88)', 'rgba(118,64,22,.84)',
         'rgba(226,158,104,.42)', 'rgba(246,206,170,.30)', 'rgba(250,224,168,.30)', 'rgba(255,244,214,.38)']
ESCURO = {0, 1, 2, 3}
import os
ESTILO = os.environ.get('ESTILO', 'fio')  # escolhido: C (fio d'água)  # agua | translucida | faixa | fio | ouro
FMT = {'feed': (1080, 1350), 'stories': (1080, 1920)}
GEO = {  # área do texto, altura da faixa dourada (base das pedras), rodapé
    'feed':    dict(top=90, txt_bot=790, fio=1110, rod=1250, z=1.0, pedra=240, mx=92),
    'stories': dict(top=260, txt_bot=1190, fio=1500, rod=1650, z=1.12, pedra=280, mx=92),
}
FONTES = """@font-face{font-family:G;src:url(assets/Gilroy-ExtraBold.otf);font-weight:800}
@font-face{font-family:G;src:url(assets/Gilroy-Light.otf);font-weight:300}
@font-face{font-family:P;src:url(assets/Poppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(assets/Poppins-SemiBold.ttf);font-weight:600}
@font-face{font-family:AG;src:url(assets/AppleGaramond-Italic.ttf);font-style:italic}"""


# ---------- composição contínua: uma "onda" de cor que corre pelos 8 slides ----------
# Fundo claro (mármore) igual em todos; embaixo, uma onda chocolate -> caramelo -> dourado que sobe e desce
# em alturas diferentes a cada emenda (cada slide fica com um desenho próprio) e cruza as emendas sem corte.
# A pedra fica na crista da onda, no meio do slide, sobre a faixa dourada.
SOBE = [0.55, 0.95, 0.25, 0.85, 0.40, 1.0, 0.15, 0.75, 0.50]  # altura da onda em cada emenda (0..1)


def centro(fmt, x):
    w, h = FMT[fmt]; g = GEO[fmt]
    alto = (g['fio'] - g['txt_bot'] - 40) * .42  # ondas baixas
    k = min(max(int(x // w), 0), N - 1)
    t = (x - k * w) / w  # 0..1 dentro do slide
    if t <= .5:
        a, u = SOBE[k], t / .5
        v = a * (1 - (3 * u * u - 2 * u ** 3))
    else:
        a, u = SOBE[k + 1], (t - .5) / .5
        v = a * (3 * u * u - 2 * u ** 3)
    return g['fio'] - alto * v


def faixa(fmt, fc, larg, passo=8):
    w, _ = FMT[fmt]
    xs = list(range(-60, N * w + 61, passo))
    up = [(x, fc(x) - larg(x) / 2) for x in xs]
    dn = [(x, fc(x) + larg(x) / 2) for x in reversed(xs)]
    return 'M' + ' L'.join(f'{x:.0f},{y:.1f}' for x, y in up + dn) + 'Z'


def linha(fmt, fc, passo=8):
    w, _ = FMT[fmt]
    return 'M' + ' L'.join(f'{x:.0f},{fc(x):.1f}' for x in range(-60, N * w + 61, passo))


def abaixo(fmt, fc, h, passo=8):
    w, _ = FMT[fmt]
    return linha(fmt, fc, passo) + f' L{N * w + 60},{h} L-60,{h}Z'


def pano_html(fmt):
    """Fundo panorâmico: mármore claro em cima e, embaixo, um rio dourado que corre pelos 8 slides —
    camadas de água translúcida, correnteza (linhas de luz no sentido do fluxo) e reflexos cintilando."""
    import random
    rnd = random.Random(2027)
    w, h = FMT[fmt]; W = N * w
    c = lambda x: centro(fmt, x)
    # camadas de água ao fundo (mais altas e transparentes), com fases diferentes: dão profundidade ao rio
    camadas = ''.join(
        f'<path d="{abaixo(fmt, lambda x, a=a, f=f, p=p: c(x) - a - 10 * math.sin(2 * math.pi * x / (w * f) + p), h)}" fill="#a9dcec" opacity="{o}"/>'
        for a, f, p, o in ((40, .83, .4, .3), (26, 1.17, 2.1, .38), (12, .61, 4.0, .48)))
    rio = abaixo(fmt, c, h)
    # correnteza: traços de luz que acompanham a curva do rio, mais fortes perto da superfície
    corr = []
    prof = h - GEO[fmt]['fio'] + 60
    for j in range(16):
        d = 12 + j * prof / 16 + rnd.uniform(-6, 6)
        amp, per, fase = rnd.uniform(3, 9), rnd.uniform(110, 260), rnd.uniform(0, 6.3)
        dash = ' '.join(str(rnd.randint(a, b)) for a, b in ((120, 420), (40, 160), (60, 260), (30, 120)))
        op = max(.06, .42 - j * .022) * rnd.uniform(.7, 1)
        corr.append(f'<path d="{linha(fmt, lambda x, d=d, amp=amp, per=per, fase=fase: c(x) + d + amp * math.sin(x / per + fase))}" fill="none" '
                    f'stroke="#ffffff" stroke-opacity="{op:.2f}" stroke-width="{rnd.uniform(.5, 1.1):.2f}" stroke-linecap="round" '
                    f'stroke-dasharray="{dash}" stroke-dashoffset="{rnd.randint(0, 600)}"/>')
    # reflexos cintilando na superfície
    brilhos = ''.join(
        f'<ellipse cx="{x:.0f}" cy="{c(x) + dd:.0f}" rx="{rnd.uniform(6, 26):.0f}" ry="{rnd.uniform(1.2, 3):.1f}" fill="#fffaf0" opacity="{rnd.uniform(.35, .9):.2f}"/>'
        for x, dd in ((rnd.uniform(0, W), abs(rnd.gauss(0, 1)) * 70 + 6) for _ in range(N * 34)))
    superficie = linha(fmt, c)
    margem = faixa(fmt, lambda x: c(x) - 2, lambda x: 3 + 3 * (0.5 + 0.5 * math.sin(2 * math.pi * x / (w * 1.35) + 1.1)))
    stops = ''.join(f'<stop offset="{k / 32:.4f}" stop-color="{("#9a6216", "#e3b44f", "#fff3cc", "#c08a2c")[k % 4]}"/>' for k in range(33))
    veus = ''.join(f'<div class="lz" style="left:{(k + (.15 if k % 2 else .65)) * w - w * .5:.0f}px;top:{-h * (.35 if k % 2 else .15):.0f}px;'
                   f'width:{w * 1.1:.0f}px;height:{h * .9:.0f}px;opacity:{.5 + .4 * k / N:.2f}"></div>' for k in range(N))
    brilho_sup = ''.join(c_ for k_, c_ in enumerate(brilhos.split('/>')) if k_ % 3 == 0 and c_) .replace('<ellipse', '/><ellipse')[2:] + '/>'
    ouro_borda = f'<path d="{margem}" fill="#ffe08a" opacity=".35" filter="url(#bl)"/><path d="{margem}" fill="url(#og)"/>'
    sup = f'<path d="{superficie}" fill="none" stroke="#fff8e6" stroke-width="1" stroke-opacity=".9"/>'
    if ESTILO == 'agua':
        corpo = (f'{camadas}<g filter="url(#sh)"><path d="{rio}" fill="url(#rio)"/></g>'
                 f'<g clip-path="url(#agua)"><path d="{rio}" fill="url(#fundo)"/>{"".join(corr)}<g filter="url(#sv)">{brilhos}</g></g>{ouro_borda}{sup}')
    elif ESTILO == 'translucida':  # A: a mesma água, mas transparente, deixando o mármore aparecer
        corpo = (f'<g opacity=".42"><path d="{rio}" fill="url(#rio)"/></g>'
                 f'<g clip-path="url(#agua)"><path d="{rio}" fill="url(#esm)"/>{"".join(corr[:6])}<g filter="url(#sv)">{brilho_sup}</g></g>{ouro_borda}{sup}')
    elif ESTILO == 'faixa':  # B: só uma faixa de água logo abaixo das pedras, que se dissolve no mármore
        faixa_agua = faixa(fmt, lambda x: c(x) + 42, lambda x: 84)
        corpo = (f'<defs><clipPath id="fx"><path d="{faixa_agua}"/></clipPath><linearGradient id="dis" x1="0" y1="0" x2="0" y2="1">'
                 f'<stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".55" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                 f'<mask id="mk"><path d="{abaixo(fmt, c, h)}" fill="url(#dmask)"/></mask>'
                 f'<linearGradient id="dmask" gradientUnits="userSpaceOnUse" x1="0" y1="{GEO[fmt]["fio"] - 60}" x2="0" y2="{GEO[fmt]["fio"] + 130}"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
                 f'<g mask="url(#mk)"><path d="{rio}" fill="url(#rio)" opacity=".85"/><g clip-path="url(#agua)">{"".join(corr[:5])}<g filter="url(#sv)">{brilho_sup}</g></g></g>{ouro_borda}{sup}')
    elif ESTILO == 'fio':  # C: sem água preenchida; um fio d'água azul com brilho, ao lado do fio dourado
        azul = ''.join(f'<path d="{linha(fmt, lambda x, k=k: c(x) + k * (9 + 3 * math.sin(x / 170 + k)))}" fill="none" stroke="#5eabcc" stroke-width="{2.2 - k * .5:.1f}" stroke-opacity="{.85 - k * .2:.2f}"/>' for k in (1, 2, 3))
        corpo = (f'<path d="{faixa(fmt, lambda x: c(x) + 18, lambda x: 46)}" fill="#8fd0e6" opacity=".45" filter="url(#bl)"/>{azul}{ouro_borda}'
                 f'<g filter="url(#sv)">{brilho_sup}</g>')
    else:  # D 'ouro': faixa dourada como antes, com um véu de água azul bem leve por baixo
        principal = faixa(fmt, c, lambda x: 14 + 16 * (0.5 + 0.5 * math.sin(2 * math.pi * x / (w * 1.35) + 1.1)))
        corpo = (f'<path d="{rio}" fill="url(#rio)" opacity=".28"/><g clip-path="url(#agua)">{"".join(corr[:5])}</g>'
                 f'<path d="{principal}" fill="#f5c766" opacity=".5" filter="url(#bl)"/><path d="{principal}" fill="url(#og)"/>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0}}html,body{{width:{W}px;height:{h}px;overflow:hidden;background:#f4e4d4}}
.m{{position:absolute;top:0;height:{h}px;background:url(assets/fundo.webp) center/cover}}
.m.f{{transform:scaleX(-1)}}
.claro{{position:absolute;inset:0;background:rgba(255,248,238,.35)}}
.lz{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(255,236,196,.9),rgba(250,214,160,.35) 55%,rgba(250,214,160,0))}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
{''.join(f'<div class="m{" f" if k % 2 else ""}" style="left:{k * w * 1.25:.0f}px;width:{w * 1.25 + 2:.0f}px"></div>' for k in range(math.ceil(N / 1.25) + 1))}
<div class="claro"></div>{veus}
<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}"><defs>
<linearGradient id="og" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">{stops}</linearGradient>
<linearGradient id="rio" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">
<stop offset="0" stop-color="#3f8db4"/><stop offset=".2" stop-color="#4c9bc0"/><stop offset=".42" stop-color="#5eabcc"/>
<stop offset=".62" stop-color="#72bad6"/><stop offset=".82" stop-color="#86c8df"/><stop offset="1" stop-color="#9ad5e6"/></linearGradient>
<linearGradient id="fundo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".6"/><stop offset=".16" stop-color="#e6f7fc" stop-opacity=".15"/>
<stop offset=".55" stop-color="#1d5f86" stop-opacity=".12"/><stop offset="1" stop-color="#123f5e" stop-opacity=".42"/></linearGradient>
<filter id="bl" x="-5%" y="-50%" width="110%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="sv" x="-5%" y="-50%" width="110%" height="200%"><feGaussianBlur stdDeviation="1.3"/></filter>
<filter id="sh" x="-5%" y="-50%" width="110%" height="200%"><feDropShadow dx="0" dy="-4" stdDeviation="12" flood-color="#2a6f96" flood-opacity=".22"/></filter>
<linearGradient id="esm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".5"/><stop offset=".3" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<clipPath id="agua"><path d="{rio}"/></clipPath></defs>
{corpo}</svg></body></html>"""


ROD = """.rod{color:#fff;text-shadow:0 1px 3px rgba(18,63,94,.45)}.rod img{filter:brightness(0) invert(1) drop-shadow(0 1px 2px rgba(18,63,94,.4))}
.dots i{background:rgba(255,255,255,.5)}.dots i.on{background:linear-gradient(90deg,#d8a640,#ffe29a)}"""
ESC_ANTIGO = """.num,.kicker,.ref{color:#e9bb5c}
h1{color:#fff1d8}.corpo{color:#f3e0c4}.corpo b{color:#ffd27a}
.rod{color:#f0d6aa}.rod img{filter:brightness(0) invert(.9) sepia(.35)}
.dots i{background:rgba(240,214,170,.3)}.dots i.on{background:linear-gradient(90deg,#d8a640,#ffe29a)}
.glow{opacity:.55}
.arraste{background:linear-gradient(180deg,#e2b453,#a8701e);color:#2a1204}"""


# Quanto mais lapidada, menor a pedra (observação dos pastores): o corpo visível de cada pedra diminui um pouco
# a cada etapa, do carvão (100%) ao diamante (~83%), a mesma proporção da fileira do portal (drive/web/pedras.webp).
ENCOLHE = {'carvao': 1.0, 's0': .97, 's1': .94, 's2': .91, 's3': .88, 's4': .855, 'diamante': .83}


def altura(img, pedra):
    """altura do PNG para que o corpo visível (alfa > 40) meça pedra*0.9*ENCOLHE[img]"""
    import numpy as np
    im = Image.open(AQUI / 'assets' / f'{img}.png').convert('RGBA'); a = np.array(im)[:, :, 3]
    ys = np.where((a > 40).any(1))[0]
    return round(pedra * .9 * ENCOLHE[img] * im.height / (ys.max() - ys.min()))


def html(i, sl, fmt):
    w, h = FMT[fmt]; g = GEO[fmt]; z = g['z']
    img = sl['img']
    if img == 'pedras':
        src, tam = 'assets/pedras.webp', f'width:{round(880 * z)}px'
    else:
        src, tam = f'assets/{img}.png', f'height:{altura(img, g["pedra"])}px'
    base = centro(fmt, i * w + w / 2)
    ref = f'<div class="ref">{sl["ref"]}</div>' if sl.get('ref') else ''
    fim = '<div class="lema">Lapidados por Deus,<br>para refletir a Sua glória!</div>' if sl.get('final') else ''
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
{FONTES}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden}}
.bg{{position:absolute;inset:0;background:url(_pano-{fmt}.png) -{i * w}px 0/auto 100% no-repeat}}
.glow{{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(255,240,200,.95) 0%,rgba(255,218,150,.45) 32%,rgba(255,200,120,0) 68%)}}
.txt{{position:absolute;left:{g['mx']}px;right:{g['mx']}px;top:{g['top']}px;height:{g['txt_bot'] - g['top']}px;display:flex;flex-direction:column;justify-content:center}}
.topo{{display:flex;align-items:center}}
.num{{font:italic {round(66 * z)}px/1 AG;color:#b07a22}}
.num::after{{content:"";display:inline-block;width:{round(54 * z)}px;height:2px;margin:0 {round(18 * z)}px .3em;vertical-align:middle;background:linear-gradient(90deg,#c8902c,rgba(200,144,44,.2))}}
.kicker{{font:700 {round(22 * z)}px P;letter-spacing:.28em;text-transform:uppercase;color:#a8701e}}
h1{{margin-top:{round(26 * z)}px;font:italic {round(100 * z)}px/1 AG;color:#4a1f04}}
h1 g{{font:800 {round(94 * z)}px/1 G;letter-spacing:-.02em;background:linear-gradient(180deg,#d8a640 0%,#a8701e 55%,#7a4a10 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.rule{{width:{round(120 * z)}px;height:3px;margin:{round(30 * z)}px 0 {round(28 * z)}px;background:linear-gradient(90deg,#7a4a10,#d8a640,#7a4a10);border-radius:2px}}
.corpo{{font:300 {round(38 * z)}px/1.45 G;color:#3d1c05;max-width:{round(860 * z) if fmt == 'feed' else 900}px}}
.corpo b{{font-weight:800;color:#7a3c0c}}
.lista{{line-height:1.85}}
.n{{display:inline-block;width:1.45em;height:1.45em;margin-right:.6em;border-radius:50%;text-align:center;font:800 .72em/2.02em G;color:#fff;background:linear-gradient(180deg,#b07a22,#7a4a10);vertical-align:.12em}}
.n.p{{width:.55em;height:.55em;margin:0 .9em .12em .45em;vertical-align:middle;box-shadow:0 0 0 .22em rgba(176,122,34,.22)}}
.ref{{margin-top:{round(22 * z)}px;font:700 {round(20 * z)}px P;letter-spacing:.22em;text-transform:uppercase;color:#a8701e}}
.arraste{{align-self:flex-start;margin-top:{round(40 * z)}px;font:700 {round(21 * z)}px P;letter-spacing:.2em;text-transform:uppercase;color:#fff;
  background:linear-gradient(180deg,#a8701e,#6e3f0c);border-radius:40px;padding:{round(16 * z)}px {round(32 * z)}px;box-shadow:0 8px 20px rgba(110,63,12,.3)}}
.arraste span{{margin-left:.4em}}
.lema{{margin-top:{round(30 * z)}px;font:italic {round(46 * z)}px/1.12 AG;color:#8C3604}}
.pic{{position:absolute;left:0;right:0;top:{base:.0f}px;display:flex;justify-content:center}}
.pic img.pd{{transform:translateY(-63%);-webkit-mask:linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent),linear-gradient(180deg,#000 58%,transparent 80%);-webkit-mask-composite:source-in;mask:linear-gradient(90deg,transparent,#000 9%,#000 91%,transparent),linear-gradient(180deg,#000 58%,transparent 80%);mask-composite:intersect;filter:none}}
.rf{{position:absolute;left:0;right:0;top:{base - 6:.0f}px;display:flex;justify-content:center;pointer-events:none}}
.rf img{{display:block;transform:scaleY(-1);opacity:.32;filter:blur(1.5px) saturate(1.2);-webkit-mask:linear-gradient(0deg,#000 0%,transparent 55%);mask:linear-gradient(0deg,#000 0%,transparent 55%)}}
.pic img{{display:block;transform:translateY(-90%);filter:drop-shadow(0 16px 16px rgba(74,31,4,.3))}}
.rod{{position:absolute;left:{g['mx']}px;right:{g['mx']}px;top:{g['rod']}px;display:flex;justify-content:space-between;align-items:center;
  font:700 {round(18 * z)}px P;letter-spacing:.18em;text-transform:uppercase;color:#6e3f0c}}
.rod img{{height:{round(50 * z)}px}}
.dots{{display:flex;gap:{round(8 * z)}px;align-items:center}}
.dots i{{width:{round(9 * z)}px;height:{round(9 * z)}px;border-radius:50%;background:rgba(110,63,12,.28)}}
.dots i.on{{width:{round(26 * z)}px;border-radius:9px;background:linear-gradient(90deg,#7a4a10,#d8a640)}}
{ROD if ESTILO == 'agua' else ''}</style></head><body><div class="bg"></div><div class="glow"></div>
{'' if img == 'pedras' else f'<div class="rf"><img src="{src}" style="{tam}"></div>'}<div class="pic"><img src="{src}" style="{tam}"{' class="pd"' if img == 'pedras' else ''}></div>
<div class="txt"><div class="topo"><span class="num">{i + 1:02d}</span><span class="kicker">{sl['kicker']}</span></div>
<h1>{sl['titulo']}</h1><div class="rule"></div>
<div class="corpo{' lista' if sl.get('lista') else ''}">{sl['corpo']}</div>{ref}{sl.get('extra', '')}{fim}</div>
<div class="rod"><span>AD Campinas</span><img src="assets/logo-adcampinas.png"><span class="dots">{''.join('<i class="on"></i>' if k == i else '<i></i>' for k in range(N))}</span></div>
<script>addEventListener('load',()=>{{const r=document.querySelector('.pic img').getBoundingClientRect(),g=document.querySelector('.glow'),d=Math.max(r.width,r.height)*({2.6 if sl.get('final') else 0.75 if img == 'pedras' else 1.7});
Object.assign(g.style,{{left:(r.left+r.width/2-d/2)+'px',top:(r.top+r.height/2-d/2)+'px',width:d+'px',height:d+'px'}});}});</script>
</body></html>"""


def main():
    a = AQUI / 'assets'
    a.mkdir(exist_ok=True)
    for f in (RAIZ / 'comemorativas' / 'assets').iterdir(): shutil.copy(f, a / f.name)
    for n in ['carvao', 's0', 's1', 's2', 's3', 's4']: shutil.copy(PEDRA / f'{n}.png', a / f'{n}.png')
    shutil.copy(RAIZ / 'drive' / 'web' / 'pedras.webp', a / 'pedras.webp')  # fileira nova (diminuindo)
    for fmt in [x for x in sys.argv[1:] if x in FMT] or list(FMT):
        w, h = FMT[fmt]
        pano = AQUI / f'_pano-{fmt}.html'; pano.write_text(pano_html(fmt), encoding='utf-8')
        foto(pano, AQUI / f'_pano-{fmt}.png', N * w, h); pano.unlink()
        (AQUI / fmt).mkdir(exist_ok=True)
        for i, sl in enumerate(SLIDES):
            arq = AQUI / f'_{fmt}-{i}.html'
            arq.write_text(html(i, sl, fmt), encoding='utf-8')
            png = AQUI / f'_{fmt}-{i}.png'
            foto(arq, png, w, h)
            im = Image.open(png).convert('RGB'); assert im.size == (w, h)
            im.save(AQUI / fmt / f'{i + 1:02d}.jpg', quality=93)
            png.unlink(); arq.unlink()
        print(fmt, N)


if __name__ == '__main__':
    main()
