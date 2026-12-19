"""Countdown de 5 min (telão 1920x1080, mudo) para Natal e Ano Novo — projetos HyperFrames.
Uso (na raiz do repositório):
  python comemorativas/gerar.py --cab "AD CAMPINAS"   # gera o banner final em comemorativas/saida/
  python countdown/gen.py                                    # gera countdown/natal e countdown/anonovo
Linha do tempo: 0–300 s contagem · 300–306 s "Feliz ...!" · 306–330 s banner em tela cheia.
"""
import json, pathlib, shutil

AQUI = pathlib.Path(__file__).parent.resolve()
RAIZ = AQUI.parent
import sys
# --min N  : contagem de N minutos (padrão 5); --tema X : gera só esse tema. Com N != 5 a pasta vira <tema>-<N>min.
_a = sys.argv[1:]; MIN = int(_a[_a.index('--min') + 1]) if '--min' in _a else 5; SO = _a[_a.index('--tema') + 1] if '--tema' in _a else None
CONT = MIN * 60     # segundos de contagem
FIM = 6             # cena "Feliz ...!"
BANNER = 24         # banner em tela cheia
TOTAL = CONT + FIM + BANNER

TEMAS = {
    'natal': dict(titulo='Culto de Natal', feliz='Natal!', emblema='diamante', sub='O culto já vai começar',
                  frases=['Seja bem-vindo à Casa do Senhor!',
                          'Silencie o celular e prepare o coração para adorar.',
                          'Cristo nasceu: Ele é a medida da nossa plenitude.',
                          '2027 · Ano do Aperfeiçoamento · Efésios 4:13',
                          '“Até que todos cheguemos (...) à medida da estatura da plenitude de Cristo.”']),
    'anonovo': dict(titulo='Culto da Virada', feliz='Ano Novo!', emblema='pedras', sub='',  # contagem para a virada do ano, não para o início do culto
                    frases=['2027 está chegando!',
                            'Prepare o coração para o novo ano com Deus.',
                            'Um novo ano para sermos lapidados por Deus.',
                            '2027 · Ano do Aperfeiçoamento · Efésios 4:13',
                            '“Até que todos cheguemos (...) à medida da estatura da plenitude de Cristo.”']),
}

FONTES = """
@font-face{font-family:'Gilroy';src:url('assets/fonts/Gilroy-ExtraBold.otf');font-weight:800}
@font-face{font-family:'Gilroy';src:url('assets/fonts/Gilroy-Light.otf');font-weight:300}
@font-face{font-family:'Poppins';src:url('assets/fonts/Poppins-Bold.ttf');font-weight:700}
@font-face{font-family:'AG';src:url('assets/fonts/AppleGaramond-Italic.ttf');font-style:italic}
"""

JS_BASE = r"""
const W=1920,H=1080;
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
/* Poeira dourada: cada partícula é função pura do tempo (sobe devagar, oscila e cintila). */
function poeira(canvas,n,seed,opts){opts=opts||{};canvas.width=W;canvas.height=H;const c=canvas.getContext('2d');const r=mulberry32(seed);
  const P=[];for(let i=0;i<n;i++)P.push({x:r()*W,y:r()*H,v:(6+r()*16)*(opts.vel||1),a:10+r()*28,f:.15+r()*.35,ph:r()*6.28,s:1.2+r()*2.8,tw:.4+r()*1.2});
  return t=>{c.clearRect(0,0,W,H);c.globalCompositeOperation='lighter';
    for(const p of P){const y=((p.y-t*p.v)%(H+60)+H+60)%(H+60)-30,x=p.x+Math.sin(p.ph+t*p.f)*p.a;
      const k=(.35+.65*Math.pow(Math.sin(p.ph*2+t*p.tw),2))*(opts.alpha||1);
      const g=c.createRadialGradient(x,y,0,x,y,p.s*4);g.addColorStop(0,`rgba(255,246,220,${k})`);g.addColorStop(.35,`rgba(240,190,90,${k*.55})`);g.addColorStop(1,'rgba(240,190,90,0)');
      c.fillStyle=g;c.beginPath();c.arc(x,y,p.s*4,0,6.283);c.fill()}
    c.globalCompositeOperation='source-over'}}
/* Explosão de faíscas a partir de um ponto (para o "Feliz ...!"). */
function explosao(canvas,n,seed,cx,cy){canvas.width=W;canvas.height=H;const c=canvas.getContext('2d');const r=mulberry32(seed);const P=[];
  for(let i=0;i<n;i++){const a=r()*6.283,v=250+r()*900;P.push({vx:Math.cos(a)*v,vy:Math.sin(a)*v,life:1.2+r()*1.8,s:1.5+r()*3,d:1.6+r()*1.4})}
  return t=>{c.clearRect(0,0,W,H);if(t<0)return;c.globalCompositeOperation='lighter';
    for(const p of P){if(t>p.life)continue;const k=1-t/p.life,f=(1-Math.exp(-p.d*t))/p.d;const x=cx+p.vx*f,y=cy+p.vy*f+60*t*t;
      c.fillStyle=`rgba(255,${200+((1-k)*40|0)},${120+(k*100|0)},${k})`;c.beginPath();c.arc(x,y,p.s*(.4+.6*k),0,6.283);c.fill()}
    c.globalCompositeOperation='source-over'}}
function drive(tl,draw,dur){const o={t:0};draw(0);tl.to(o,{t:dur,duration:dur,ease:'none',onUpdate:()=>draw(o.t)},0)}
"""


def cena(cid, dur, css, corpo, js):
    return f"""<template>
  <style>
{FONTES}
#root{{position:absolute;inset:0;overflow:hidden}}
.full{{position:absolute;inset:0}}
canvas.fx{{position:absolute;left:0;top:0;width:100%;height:100%}}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-layout-allow-overflow data-layout-allow-overlap>
{corpo}
  </div>
  <script>
{JS_BASE}
const tl=gsap.timeline({{paused:true}});
{js}
window.__timelines["{cid}"]=tl;
  </script>
</template>
"""


def contagem(t):
    natal = t['emblema'] == 'diamante'
    emb = ('<img id="emb" src="assets/img/diamante.png" style="position:absolute;left:50%;top:205px;height:230px;margin-left:-159px">' if natal else
           '<img id="emb" src="assets/img/pedras.webp" style="position:absolute;left:50%;top:190px;width:780px;margin-left:-390px">')
    frases = ''.join(f'<div id="m{i}" class="msg">{t["frases"][i % len(t["frases"])]}</div>' for i in range(CONT // 15))
    css = """
#bg{background:url(assets/img/fundo.webp) center/cover;transform-origin:50% 40%}
#rays{position:absolute;left:50%;top:320px;width:1500px;height:1500px;margin:-750px 0 0 -750px;border-radius:50%;opacity:.5;
  background:repeating-conic-gradient(from 0deg,rgba(214,150,40,.5) 0deg 1.2deg,rgba(214,150,40,0) 1.2deg 9deg);
  -webkit-mask:radial-gradient(circle,#000 6%,rgba(0,0,0,.55) 26%,transparent 60%);mask:radial-gradient(circle,#000 6%,rgba(0,0,0,.55) 26%,transparent 60%)}
#glow{position:absolute;left:50%;top:320px;width:760px;height:760px;margin:-380px 0 0 -380px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,236,190,.95) 0%,rgba(255,214,140,.5) 30%,rgba(255,200,120,0) 68%)}
#cab{position:absolute;left:0;right:0;top:56px;display:flex;justify-content:center;align-items:center;gap:22px;
  font:700 30px Poppins;letter-spacing:.14em;color:#6b3410}
#cab img{height:74px}
#tit{position:absolute;left:0;right:0;top:452px;text-align:center;font:italic 92px/1 AG;color:#5a2a06}
#timer{position:absolute;left:0;right:0;top:560px;text-align:center;font:800 250px/1 Gilroy;letter-spacing:-.01em;white-space:nowrap}
#timer span{display:inline-block;text-align:center}
#timer .d{width:.6em}#timer .c{width:.3em;position:relative;top:-.06em}
.ouro{background:url(assets/img/ouro.webp) center/cover;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(90,42,6,.3))}
#sub{position:absolute;left:0;right:0;top:822px;text-align:center;font:700 24px Poppins;letter-spacing:.42em;color:#a8701e;text-transform:uppercase;padding-left:.42em}
.msg{position:absolute;left:120px;right:120px;top:936px;text-align:center;font:italic 46px/1.1 AG;color:#6b3410;opacity:0}
#big{position:absolute;left:0;right:0;top:170px;text-align:center;font:800 640px/1 Gilroy;opacity:0}
#sweep{position:absolute;inset:0;mix-blend-mode:screen;opacity:.0;
  background:linear-gradient(100deg,rgba(255,220,160,0) 40%,rgba(255,236,200,.55) 50%,rgba(255,220,160,0) 60%);background-size:300% 100%}
"""
    corpo = f"""    <div id="bgw" class="full"><div id="bg" class="full"></div></div>
    <div id="rays"></div><div id="glow"></div>
    <div id="cab"><img src="assets/img/logo.png" alt="">AD CAMPINAS</div>
    <div id="embw">{emb}</div>
    <div id="tit">{t['titulo']}</div>
    <div id="timer" class="ouro"><span class="d" id="d0">0</span><span class="d" id="d1">5</span><span class="c">:</span><span class="d" id="d2">0</span><span class="d" id="d3">0</span></div>
    <div id="sub">{t['sub']}</div>
    {frases}
    <div id="big" class="ouro">10</div>
    <div id="sweep" class="full"></div>
    <canvas id="dust" class="fx"></canvas>"""
    js = f"""
const CONT={CONT};
const dust=poeira(document.getElementById('dust'),90,7);
const D=[0,1,2,3].map(i=>document.getElementById('d'+i)),big=document.getElementById('big'),emb=document.getElementById('emb');
let ult=-1;
drive(tl,t=>{{dust(t);const r=Math.max(0,Math.ceil(CONT-t-1e-6));if(r!==ult){{ult=r;const m=Math.floor(r/60),s=r%60;
  D[0].textContent=Math.floor(m/10);D[1].textContent=m%10;D[2].textContent=Math.floor(s/10);D[3].textContent=s%10;big.textContent=r;}}
  emb.style.transform=`translateY(${{Math.sin(t*.9)*8}}px)`;}},CONT);
tl.fromTo('#bg',{{scale:1}},{{scale:1.08,duration:CONT,ease:'none'}},0);
tl.fromTo('#rays',{{rotation:0}},{{rotation:45,duration:CONT,ease:'none'}},0);
// entrada
tl.from('#cab',{{opacity:0,y:-20,duration:1.2,ease:'power2.out'}},.2);
tl.from('#embw',{{opacity:0,scale:.85,duration:1.4,ease:'power3.out'}},.4);
tl.from('#tit',{{opacity:0,y:20,duration:1.2,ease:'power2.out'}},.9);
tl.from('#timer',{{opacity:0,scale:.92,duration:1.2,ease:'power3.out'}},1.2);
tl.from('#sub',{{opacity:0,duration:1}},1.8);
// brilho que atravessa a tela a cada 20 s
for(let s=6;s<CONT-12;s+=20){{tl.set('#sweep',{{opacity:1,backgroundPosition:'100% 0'}},s);tl.to('#sweep',{{backgroundPosition:'0% 0',duration:2.2,ease:'sine.inOut'}},s);tl.set('#sweep',{{opacity:0}},s+2.25);}}
// mensagens, 15 s cada
for(let i=0;i<{CONT // 15};i++){{const a=i*15+(i?0:2.5),b=Math.min(i*15+14.2,CONT-10.6);if(b<=a)continue;
  tl.fromTo('#m'+i,{{opacity:0,y:12}},{{opacity:1,y:0,duration:.8,ease:'power2.out',immediateRender:false}},a);tl.to('#m'+i,{{opacity:0,duration:.6}},b);}}
// pulso do relógio a cada minuto
for(let s=60;s<CONT-10;s+=60)tl.fromTo('#timer',{{scale:1.06}},{{scale:1,duration:.8,ease:'power2.out',immediateRender:false}},s);
// últimos 10 s: números gigantes
const F=CONT-10;
tl.to(['#tit','#timer','#sub','#embw','#cab'],{{opacity:0,duration:.6,ease:'power1.in'}},F-.6);
tl.to('#glow',{{scale:1.5,y:220,duration:1,ease:'power2.inOut'}},F-.8);
for(let k=0;k<10;k++)tl.fromTo('#big',{{opacity:1,scale:1.35}},{{opacity:1,scale:1,duration:.55,ease:'back.out(2)',immediateRender:false}},F+k);
tl.to('#big',{{scale:1.6,opacity:0,duration:.35,ease:'power2.in'}},CONT-.37);
"""
    return cena('contagem', CONT, css, corpo, js)


def final(t):
    css = """
#bg{background:url(assets/img/fundo.webp) center/cover}
#flash{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,#FFF8E8 0%,#FFE3AA 45%,#F0B860 100%)}
#rays{position:absolute;left:50%;top:50%;width:2200px;height:2200px;margin:-1100px 0 0 -1100px;border-radius:50%;opacity:.6;
  background:repeating-conic-gradient(from 0deg,rgba(214,150,40,.55) 0deg 1.4deg,rgba(214,150,40,0) 1.4deg 8deg);
  -webkit-mask:radial-gradient(circle,#000 5%,rgba(0,0,0,.5) 25%,transparent 55%);mask:radial-gradient(circle,#000 5%,rgba(0,0,0,.5) 25%,transparent 55%)}
#txt{position:absolute;left:0;right:0;top:330px;text-align:center;white-space:nowrap;line-height:1}
#feliz{display:inline-block;font:italic 190px AG;color:#5a2a06;margin-right:.18em}
#nome{display:inline-block;font:800 220px Gilroy;letter-spacing:-.02em;background:url(assets/img/ouro.webp) center/cover;
  -webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 rgba(90,42,6,.3))}
#tema{position:absolute;left:50%;top:640px;width:620px;margin-left:-310px}
#logo{position:absolute;left:50%;top:650px;height:150px;margin-left:-83px}
"""
    abaixo = ('<img id="tema" src="assets/img/tema.webp" alt="">' if t['emblema'] == 'pedras' else '<img id="logo" src="assets/img/logo.png" alt="">')
    corpo = f"""    <div id="bg" class="full"></div><div id="rays"></div>
    <div id="txt"><span id="feliz">Feliz</span><span id="nome">{t['feliz']}</span></div>
    {abaixo}
    <canvas id="fx" class="fx"></canvas>
    <div id="flash"></div>"""
    alvo = '#tema' if t['emblema'] == 'pedras' else '#logo'
    js = f"""
const ex=explosao(document.getElementById('fx'),220,11,960,460);
drive(tl,t=>ex(t-.15),{FIM});
tl.fromTo('#flash',{{opacity:1}},{{opacity:0,duration:.9,ease:'power2.out'}},0);
tl.fromTo('#rays',{{rotation:0,scale:.6}},{{rotation:25,scale:1,duration:{FIM},ease:'power1.out'}},0);
tl.fromTo('#feliz',{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.9,ease:'power3.out'}},.25);
tl.fromTo('#nome',{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:1,ease:'back.out(1.6)'}},.45);
tl.fromTo('{alvo}',{{opacity:0,y:30}},{{opacity:1,y:0,duration:1,ease:'power2.out'}},1.3);
"""
    return cena('final', FIM, css, corpo, js)


def banner(t):
    css = """
#ban{position:absolute;inset:0;background:url(assets/img/banner.jpg) center/cover;transform-origin:50% 35%}
"""
    corpo = """    <div id="ban"></div>
    <canvas id="fx" class="fx"></canvas>"""
    js = f"""
const dust=poeira(document.getElementById('fx'),60,23,{{vel:.6,alpha:.8}});
drive(tl,dust,{BANNER});
tl.fromTo('#root',{{opacity:0}},{{opacity:1,duration:1.2,ease:'power1.inOut'}},0);
tl.fromTo('#ban',{{scale:1.0}},{{scale:1.04,duration:{BANNER},ease:'none'}},0);
"""
    return cena('banner', BANNER, css, corpo, js)


def index(t, tema):
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #f3e2cf; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="contagem" data-composition-id="contagem" data-composition-src="compositions/contagem.html" data-start="0" data-duration="{CONT}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:1"></div>
      <div id="final" data-composition-id="final" data-composition-src="compositions/final.html" data-start="{CONT}" data-duration="{FIM}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:2"></div>
      <div id="banner" data-composition-id="banner" data-composition-src="compositions/banner.html" data-start="{CONT + FIM - 1}" data-duration="{BANNER + 1}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:3"></div>
    </div>
  </body>
</html>
"""


def main():
    ca = RAIZ / 'comemorativas' / 'assets'
    for tema, t in TEMAS.items():
        if SO and tema != SO: continue
        d = AQUI / (tema if MIN == 5 else f'{tema}-{MIN}min')
        for sub in ['compositions', 'assets/img', 'assets/fonts']: (d / sub).mkdir(parents=True, exist_ok=True)
        for f in ['Gilroy-ExtraBold.otf', 'Gilroy-Light.otf', 'Poppins-Bold.ttf', 'AppleGaramond-Italic.ttf']:
            shutil.copy(ca / f, d / 'assets/fonts' / f)
        for f in ['fundo.webp', 'ouro.webp', 'pedras.webp', 'tema.webp', 'diamante.png']:
            shutil.copy(ca / f, d / 'assets/img' / f)
        shutil.copy(ca / 'logo-adcampinas.png', d / 'assets/img/logo.png')
        shutil.copy(RAIZ / 'comemorativas' / 'saida' / f'{tema}-telao-1920x1080.jpg', d / 'assets/img/banner.jpg')
        (d / 'index.html').write_text(index(t, tema), encoding='utf-8')
        (d / 'compositions/contagem.html').write_text(contagem(t), encoding='utf-8')
        (d / 'compositions/final.html').write_text(final(t), encoding='utf-8')
        (d / 'compositions/banner.html').write_text(banner(t), encoding='utf-8')
        (d / 'hyperframes.json').write_text(json.dumps({
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
            "authoringSkill": "hyperframes"}, indent=2), encoding='utf-8')
        (d / 'package.json').write_text(json.dumps({"name": f"countdown-{tema}", "private": True, "type": "module",
            "scripts": {"dev": "npx --yes hyperframes@0.10.25 preview", "check": "npx --yes hyperframes@0.10.25 check",
                        "render": "npx --yes hyperframes@0.10.25 render"}}, indent=2), encoding='utf-8')
        print(d.relative_to(RAIZ))


if __name__ == '__main__':
    main()
