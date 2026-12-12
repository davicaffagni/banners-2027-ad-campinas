"""PSD em camadas do carrossel (um arquivo por slide), em feed 1080x1350 e stories/reels 1080x1920.
Cada elemento do slide vira uma camada: o slide é fotografado várias vezes no Chrome, mostrando um elemento por vez
sobre fundo transparente. Uso: python carrossel/psd.py  ->  carrossel/psd/<formato>/Slide-NN.psd
Os textos são camadas de imagem; os textos e as fontes ficam em carrossel/psd/TEXTOS-E-FONTES.txt para redigitar.
"""
import pathlib, re, subprocess, sys, html as H
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

AQUI = pathlib.Path(__file__).parent
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location('carrossel_gerar', AQUI / 'gerar.py')
gerar = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(gerar)  # html(), SLIDES, FMT
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

CAMADAS = [  # (nome da camada, seletor); de baixo para cima
    ('Fundo (marmore, fio d agua e fio dourado)', '.bg'),
    ('Brilho', '.glow'),
    ('Reflexo da pedra na agua', '.rf'),
    ('Pedra', '.pic'),
    ('Numero do slide', '.num'),
    ('Chamada', '.kicker'),
    ('Titulo', 'h1'),
    ('Linha dourada', '.rule'),
    ('Texto', '.corpo'),
    ('Referencia biblica', '.ref'),
    ('Botao Arraste', '.arraste'),
    ('Lema', '.lema'),
    ('Rodape - AD Campinas Goiania', '.rod span:first-child'),
    ('Rodape - logo', '.rod img'),
    ('Rodape - progresso', '.rod .dots'),
]
NOMES_FMT = {'feed': 'Feed-1080x1350', 'stories': 'Stories-Reels-1080x1920'}


def so(sel):
    return ('<style>html,body{background:transparent!important}body *{visibility:hidden!important}'
            f'{sel},{sel} *{{visibility:visible!important}}</style></head>')


def foto(arq, png, w, h):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--window-size={w},{h}', '--virtual-time-budget=4000', '--allow-file-access-from-files',
                    '--default-background-color=00000000', f'--screenshot={png}', arq.as_uri()], check=True, capture_output=True)


def camada(args):
    fmt, i, nome, sel, doc = args
    w, h = gerar.FMT[fmt]
    tag = f'_psd-{fmt}-{i}-{re.sub(r"[^a-z]", "", nome.lower())}'
    arq, png = AQUI / f'{tag}.html', AQUI / f'{tag}.png'
    arq.write_text(doc.replace('</head>', so(sel), 1), encoding='utf-8')
    foto(arq, png, w, h)
    im = Image.open(png).convert('RGBA'); im.load()
    arq.unlink(); png.unlink()
    return im


def main():
    textos = ['Carrossel "O que significa ser aperfeiçoado?" - textos de cada slide\n',
              'Fontes: Apple Garamond Italic (títulos), Gilroy ExtraBold (palavra dourada e números), Gilroy Light (texto),',
              'Poppins Bold/SemiBold (chamada, referência e rodapé). Cores: #4a1f04, #3d1c05, #7a3c0c, #a8701e, #b07a22, #6e3f0c; água #5eabcc / #8fd0e6.\n']
    for i, sl in enumerate(gerar.SLIDES):
        limpa = lambda s: H.unescape(re.sub(r'<br>', ' / ', re.sub(r'<(?!br)[^>]+>', '', s)))
        textos.append(f'Slide {i + 1}\n  Chamada: {limpa(sl["kicker"])}\n  Título: {limpa(sl["titulo"])}\n  Texto: {limpa(sl["corpo"])}'
                      + (f'\n  Referência: {limpa(sl["ref"])}' if sl.get('ref') else '') + '\n')
    for fmt, (w, h) in gerar.FMT.items():
        pasta = AQUI / 'psd' / NOMES_FMT[fmt]
        pasta.mkdir(parents=True, exist_ok=True)
        for i, sl in enumerate(gerar.SLIDES):
            doc = gerar.html(i, sl, fmt)
            # só os elementos que existem neste slide
            usar = [(n, s) for n, s in CAMADAS if not (s in ('.ref', '.arraste', '.lema') and f'class="{s[1:]}"' not in doc)]
            with ThreadPoolExecutor(4) as ex:
                ims = list(ex.map(camada, [(fmt, i, n, s, doc) for n, s in usar]))
            psd = PSDImage.new('RGBA', (w, h))
            for (nome, _), im in zip(usar, ims):
                bb = im.getchannel('A').getbbox()
                if not bb:
                    continue
                psd.append(PixelLayer.frompil(im.crop(bb), psd, nome, top=bb[1], left=bb[0]))
            out = pasta / f'Slide-{i + 1:02d}.psd'
            psd.save(out)
            print(out.relative_to(AQUI), len(psd))
    (AQUI / 'psd' / 'TEXTOS-E-FONTES.txt').write_text('\n'.join(textos), encoding='utf-8')


if __name__ == '__main__':
    main()
