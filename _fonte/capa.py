#!/usr/bin/env python3
"""
Gera a capa (1200x630, .webp) de um artigo do blog no visual da MR.

Campos usados do post (_fonte/posts/<slug>.json):
  capa_titulo    título curto da capa (obrigatório na prática)
  capa_destaque  número ou palavra de impacto, ex.: "100%", "R$ 1,58 bi", "27x" (opcional)
  capa_sub       legenda curta do destaque, ex.: "das vendas com nota" (opcional)
  categoria      define a ilustração e a cor da etiqueta

Imagem própria (opcional): se existir _fonte/capas-ia/<slug>.png|.jpg|.webp
(gerada no ChatGPT a partir do "prompt da capa"), ela entra no lado direito
no lugar da ilustração.

Uso:  python3 _fonte/capa.py <slug> [<slug> ...]
      python3 _fonte/capa.py --todas        (regera todas)
      python3 _fonte/capa.py --faltando     (só as que não existem)
"""
import json, os, sys, glob, html, tempfile, io
from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, '_fonte')
F = lambda n: 'file://' + os.path.join(FONTE, 'fontes', n)
LOGO = 'file://' + os.path.join(RAIZ, 'assets', 'logo-mr.webp')

# ---------------- ilustrações por categoria (SVG 520x520) ----------------
OURO = '<defs><linearGradient id="o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE38A"/><stop offset=".5" stop-color="#F2B705"/><stop offset="1" stop-color="#B98500"/></linearGradient><linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2A30"/><stop offset="1" stop-color="#141417"/></linearGradient><filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#000" flood-opacity=".55"/></filter></defs>'

ILUS = {
 'Tributação': OURO + '''<g filter="url(#s)"><rect x="110" y="40" width="300" height="400" rx="26" fill="#FAFAFA"/>
  <rect x="140" y="80" width="140" height="18" rx="9" fill="#16171A"/><rect x="140" y="116" width="240" height="12" rx="6" fill="#D9DCE1"/><rect x="140" y="140" width="200" height="12" rx="6" fill="#D9DCE1"/>
  <rect x="140" y="182" width="240" height="1.5" fill="#E4E6EA"/><rect x="140" y="200" width="160" height="12" rx="6" fill="#D9DCE1"/><rect x="330" y="200" width="50" height="12" rx="6" fill="#16171A"/>
  <rect x="140" y="226" width="140" height="12" rx="6" fill="#D9DCE1"/><rect x="330" y="226" width="50" height="12" rx="6" fill="#16171A"/>
  <rect x="140" y="264" width="240" height="70" rx="14" fill="#FFF4CF"/><text x="160" y="308" font-family="A" font-weight="900" font-size="30" fill="#7A5800">+ IMPOSTOS</text>
  <rect x="140" y="356" width="240" height="44" rx="12" fill="#16171A"/><text x="160" y="386" font-family="A" font-weight="800" font-size="22" fill="#FFD24A">TOTAL DA NOTA</text></g>
  <g filter="url(#s)"><circle cx="420" cy="400" r="78" fill="url(#o)"/><path d="M380 402l26 26 50-56" fill="none" stroke="#16171A" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></g>''',
 'TikTok Shop': OURO + '''<g filter="url(#s)"><rect x="150" y="20" width="230" height="460" rx="40" fill="url(#v)" stroke="#3a3a42" stroke-width="3"/>
  <rect x="166" y="40" width="198" height="420" rx="28" fill="#0E0E10"/><rect x="226" y="52" width="78" height="10" rx="5" fill="#2a2a30"/>
  <circle cx="265" cy="220" r="62" fill="url(#o)"/><path d="M248 186v68l56-34z" fill="#16171A"/>
  <rect x="186" y="330" width="158" height="16" rx="8" fill="#2A2A30"/><rect x="186" y="356" width="110" height="16" rx="8" fill="#2A2A30"/>
  <rect x="186" y="392" width="158" height="44" rx="12" fill="url(#o)"/><text x="214" y="421" font-family="A" font-weight="900" font-size="20" fill="#16171A">COMPRAR</text></g>
  <g filter="url(#s)"><path d="M400 150c0-30 40-30 40 0 0-30 40-30 40 0 0 34-40 56-40 56s-40-22-40-56z" fill="#FF4D6D"/></g>
  <g filter="url(#s)"><rect x="40" y="250" width="120" height="130" rx="18" fill="url(#o)"/><path d="M70 262c0-26 60-26 60 0" fill="none" stroke="#16171A" stroke-width="10"/><rect x="62" y="300" width="76" height="10" rx="5" fill="#16171A" opacity=".8"/></g>
  <g filter="url(#s)"><rect x="380" y="300" width="120" height="58" rx="29" fill="#FAFAFA"/><text x="400" y="338" font-family="A" font-weight="900" font-size="26" fill="#16171A">● LIVE</text></g>''',
 'Precificação': OURO + '''<g filter="url(#s)" transform="rotate(-12 260 260)"><path d="M120 120h200l120 140-120 140H120z" fill="url(#o)"/><circle cx="170" cy="260" r="22" fill="#16171A"/>
  <text x="215" y="292" font-family="A" font-weight="900" font-size="96" fill="#16171A">%</text></g>
  <g filter="url(#s)"><ellipse cx="380" cy="430" rx="90" ry="26" fill="#B98500"/><rect x="290" y="380" width="180" height="50" fill="#D9A100"/><ellipse cx="380" cy="380" rx="90" ry="26" fill="#FFD24A"/>
  <ellipse cx="380" cy="350" rx="90" ry="26" fill="#B98500"/><rect x="290" y="300" width="180" height="50" fill="#D9A100"/><ellipse cx="380" cy="300" rx="90" ry="26" fill="#FFE38A"/></g>
  <g filter="url(#s)"><rect x="30" y="360" width="200" height="110" rx="18" fill="#FAFAFA"/><text x="52" y="402" font-family="A" font-weight="800" font-size="22" fill="#6b6f78">LUCRO</text><text x="52" y="448" font-family="A" font-weight="900" font-size="38" fill="#13893f">▲ +</text></g>''',
 'Estratégia': OURO + '''<g filter="url(#s)"><path d="M40 420V230l90 50v-50l90 50v-50l90 50v140z" fill="url(#v)" stroke="#3a3a42" stroke-width="3"/><rect x="230" y="150" width="34" height="120" fill="#2a2a30"/>
  <rect x="70" y="330" width="40" height="40" rx="6" fill="url(#o)"/><rect x="150" y="330" width="40" height="40" rx="6" fill="url(#o)"/><rect x="230" y="330" width="40" height="40" rx="6" fill="url(#o)"/></g>
  <path d="M300 300 C 360 250, 390 220, 440 170" fill="none" stroke="url(#o)" stroke-width="16" stroke-linecap="round" stroke-dasharray="2 30"/>
  <g filter="url(#s)"><path d="M400 120l60 8-26 56z" fill="url(#o)"/></g>
  <g filter="url(#s)"><path d="M360 470v-110l70-60 70 60v110z" fill="#FAFAFA"/><rect x="415" y="410" width="30" height="60" rx="4" fill="#16171A"/></g>
  <g filter="url(#s)"><rect x="300" y="60" width="96" height="80" rx="12" fill="#FAFAFA"/><path d="M300 80h96" stroke="#E4E6EA" stroke-width="3"/><rect x="318" y="96" width="60" height="28" rx="6" fill="url(#o)"/></g>''',
}
ILUS['default'] = OURO + '''<g filter="url(#s)"><rect x="60" y="300" width="80" height="160" rx="14" fill="#2A2A30"/><rect x="170" y="240" width="80" height="220" rx="14" fill="#3A3A42"/>
  <rect x="280" y="160" width="80" height="300" rx="14" fill="url(#o)"/><rect x="390" y="80" width="80" height="380" rx="14" fill="url(#o)"/></g>
  <path d="M80 270 L210 210 L320 130 L440 50" fill="none" stroke="#FAFAFA" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><circle cx="440" cy="50" r="16" fill="#FAFAFA"/>'''


def imagem_ia(slug):
    for ext in ('png', 'jpg', 'jpeg', 'webp'):
        f = os.path.join(FONTE, 'capas-ia', f'{slug}.{ext}')
        if os.path.exists(f):
            return 'file://' + f
    return None


def modelo(p, slug):
    titulo = html.escape(p.get('capa_titulo') or p['titulo'])
    cat = html.escape(p.get('categoria', 'Marketplaces'))
    dest = html.escape(p.get('capa_destaque', '') or '')
    sub = html.escape(p.get('capa_sub', '') or '')
    n = len(p.get('capa_titulo') or p['titulo'])
    tam = 66 if n <= 34 else 58 if n <= 48 else 50 if n <= 64 else 44
    ia = imagem_ia(slug)
    direita = (f'<div class="ia"><img src="{ia}" alt=""></div>' if ia else
               f'<svg class="ilus" viewBox="0 0 520 520">{ILUS.get(p.get("categoria"), ILUS["default"])}</svg>')
    destaque = f'<div class="dest"><b>{dest}</b>{f"<span>{sub}</span>" if sub else ""}</div>' if dest else ''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({F('archivo.woff2')}) format('woff2-variations');font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:J;src:url({F('plus-jakarta-sans-latin-700-normal.woff2')});font-weight:700}}
@font-face{{font-family:J;src:url({F('plus-jakarta-sans-latin-500-normal.woff2')});font-weight:500}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;font-family:J;color:#fff;position:relative;
 background:radial-gradient(520px 420px at 80% 50%,rgba(242,183,5,.38),transparent 70%),radial-gradient(600px 400px at 0% 100%,rgba(255,255,255,.07),transparent 60%),#0A0A0B}}
.raios{{position:absolute;right:-120px;top:-120px;width:900px;height:900px;background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(242,183,5,.07) 0 6deg,transparent 6deg 18deg);border-radius:50%;mask-image:radial-gradient(circle,#000 30%,transparent 68%)}}
.ilus{{position:absolute;right:46px;top:55px;width:520px;height:520px}}
.ia{{position:absolute;right:40px;top:45px;width:520px;height:540px;border-radius:28px;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.6),0 0 0 4px rgba(242,183,5,.6)}}
.ia img{{width:100%;height:100%;object-fit:cover}}
.box{{position:absolute;left:64px;top:56px;width:610px;bottom:56px;display:flex;flex-direction:column}}
.cat{{align-self:flex-start;font-family:A;font-stretch:110%;font-weight:800;font-size:22px;color:#16171A;background:linear-gradient(135deg,#FFD24A,#F2B705);padding:10px 20px;border-radius:12px;letter-spacing:.01em}}
h1{{font-family:A;font-stretch:112%;font-weight:900;font-size:{tam}px;line-height:1.02;letter-spacing:-.025em;margin-top:26px;text-shadow:0 6px 24px rgba(0,0,0,.5)}}
.dest{{margin-top:22px;display:flex;align-items:baseline;gap:14px}}
.dest b{{white-space:nowrap;font-family:A;font-stretch:112%;font-weight:900;font-size:76px;line-height:.9;letter-spacing:-.03em;background:linear-gradient(135deg,#FFE38A,#F2B705 55%,#C99200);-webkit-background-clip:text;color:transparent}}
.dest span{{font-weight:700;font-size:24px;color:#E7E9ED;max-width:250px;line-height:1.2}}
.rod{{margin-top:auto;display:flex;align-items:center;gap:16px;font-weight:700;font-size:20px;color:#fff}}
.rod img{{height:58px}}
.rod em{{font-style:normal;margin-left:6px;padding:8px 14px;border-radius:999px;border:2px solid rgba(255,255,255,.25);font-size:17px}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:12px;background:linear-gradient(90deg,#FFD24A,#F2B705,#C99200)}}
</style></head><body><div class="raios"></div>{direita}
<div class="box"{' style="width:548px"' if ia else ''}><span class="cat">{cat}</span><h1>{titulo}</h1>{destaque}<div class="rod"><img src="{LOGO}" alt=""><em>Ler artigo completo</em></div></div><div class="bar"></div></body></html>'''


def gerar(slugs):
    os.makedirs(os.path.join(RAIZ, 'blog', 'img'), exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        for s in slugs:
            p = json.load(open(os.path.join(FONTE, 'posts', s + '.json'), encoding='utf-8'))
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as t:
                t.write(modelo(p, s)); caminho = t.name
            pg.goto('file://' + caminho); pg.wait_for_timeout(500)
            png = pg.screenshot(type='png')
            os.unlink(caminho)
            Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(RAIZ, 'blog', 'img', s + '.webp'), 'WEBP', quality=88, method=6)
            print('capa:', s)
        b.close()


if __name__ == '__main__':
    todos = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(FONTE, 'posts', '*.json')))
    if len(sys.argv) > 1 and sys.argv[1] == '--todas':
        gerar(todos)
    elif len(sys.argv) > 1 and sys.argv[1] == '--faltando':
        gerar([s for s in todos if not os.path.exists(os.path.join(RAIZ, 'blog', 'img', s + '.webp'))])
    else:
        gerar(sys.argv[1:])
