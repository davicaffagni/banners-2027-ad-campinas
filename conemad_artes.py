"""Gera as artes CONEMAD-GO a partir dos modelos oficiais (já sem cabeçalho, em drive/web):
troca o bloco 'Presidentes' pelo presidente da CONEMAD-GO e a logo da AD Campinas pela logo da CONEMAD-GO.
Uso: python conemad_artes.py  ->  drive/web/conemad/*.jpg
"""
import cv2, numpy as np, pathlib
from PIL import Image, ImageDraw, ImageFont
WEB = pathlib.Path(__file__).parent / 'drive' / 'web'
LINHAS = ['PRESIDENTE:', 'BISPO OÍDES JOSÉ DO CARMO']
# caixas (x, y, w, h) do bloco de presidentes e da logo do rodapé em cada modelo oficial
CAIXAS = {
    'telao-1920x1080':   ((444, 923, 353, 83), (910, 921, 102, 84)),
    'feed-1080x1440':    ((177, 1002, 259, 63), (488, 980, 106, 86)),
    'stories-1080x1920': ((193, 1178, 255, 64), (484, 1170, 114, 90)),
    'youtube-2560x1440': ((905, 855, 257, 63), (1229, 857, 84, 66)),
    'facebook-1640x856': ((533, 686, 228, 54), (822, 678, 81, 67)),
}
logo = cv2.imread(str(WEB / 'logo-conemad.png'), cv2.IMREAD_UNCHANGED)

def mascara(im, box, pad):
    x, y, w, h = box; H, W = im.shape[:2]
    x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = np.zeros(im.shape[:2], np.uint8)
    sub = ((hsv[..., 2] < 215) & (hsv[..., 1] > 70) & (hsv[..., 0] < 25))[y0:y1, x0:x1]
    m[y0:y1, x0:x1] = sub.astype(np.uint8) * 255
    return cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2)

for nome, (pres, lg) in CAIXAS.items():
    im = cv2.imread(str(WEB / f'{nome}.jpg'))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); x, y, w, h = pres
    reg = im[y:y + h, x:x + w][(hsv[y:y + h, x:x + w, 2] < 140) & (hsv[y:y + h, x:x + w, 1] > 120)]
    cor = tuple(int(c) for c in np.median(reg, axis=0)[::-1]) if len(reg) else (112, 61, 15)
    m = mascara(im, pres, 6) | mascara(im, lg, 8)
    im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
    # mede as 3 linhas originais (sem dilatação) para repetir posição, altura e largura
    t = ((hsv[..., 2] < 200) & (hsv[..., 1] > 90) & (hsv[..., 0] < 25))[y - 4:y + h + 4, x - 4:x + w + 4]
    rows = np.where(t.sum(1) > 1)[0]; grupos = np.split(rows, np.where(np.diff(rows) > 2)[0] + 1)
    lin = [(g[0] + y - 4, g[-1] + y - 4) for g in grupos if len(g) > 4][:3]
    cols = np.where(t[lin[1][0] - y + 4:lin[1][1] - y + 5].sum(0) > 0)[0]
    esq, larg2 = cols[0] + x - 4, cols[-1] - cols[0]
    passo = lin[1][1] - lin[0][1]
    # desenha grande e reduz para a altura e a largura exatas da linha original (mesmo peso e tracking visual)
    F = ImageFont.truetype(str(WEB / 'Poppins-Bold.ttf'), 240)
    def tinta(txt):
        c = Image.new('L', (int(F.getlength(txt)) + 40, 340), 0); ImageDraw.Draw(c).text((20, 300), txt, font=F, fill=255, anchor='ls')
        return c.crop(c.getbbox())
    t2 = tinta(LINHAS[1]); h2 = lin[1][1] - lin[1][0] + 1
    sx, sy = larg2 / t2.width, h2 / t2.height
    for k, txt in enumerate(LINHAS):  # descem meio passo para as 2 linhas ficarem centradas na logo
        a = tinta(txt); a = np.asarray(a.resize((max(1, round(a.width * sx)), max(1, round(a.height * sy))), Image.LANCZOS)) / 255.0
        fundo = lin[k][1] + int(round(passo / 2)); topo = fundo - a.shape[0] + 1
        roi = im[topo:fundo + 1, esq:esq + a.shape[1]].astype(float)
        im[topo:fundo + 1, esq:esq + a.shape[1]] = (np.array(cor[::-1]) * a[..., None] + roi * (1 - a[..., None])).astype(np.uint8)
    tam = round(240 * sy)
    # logo CONEMAD-GO centralizada onde estava a da AD Campinas
    lx, ly, lw, lh = lg; alt = int(lh * 1.04); larg = int(logo.shape[1] * alt / logo.shape[0])
    L = cv2.resize(logo, (larg, alt), interpolation=cv2.INTER_AREA)
    cx, cy = lx + lw // 2, ly + lh // 2; x0, y0 = cx - larg // 2, cy - alt // 2
    a = L[..., 3:] / 255.0; roi = im[y0:y0 + alt, x0:x0 + larg]
    im[y0:y0 + alt, x0:x0 + larg] = (L[..., :3] * a + roi * (1 - a)).astype(np.uint8)
    cv2.imwrite(str(WEB / 'conemad' / f'{nome}.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(nome, 'cor', cor, 'fonte', tam)
