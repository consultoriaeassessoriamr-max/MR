#!/usr/bin/env python3
"""
Gerador do site da MR Assessoria.
Monta todas as páginas (cabeçalho, rodapé e tags iguais em todas) e o blog
a partir de _fonte/paginas/*.html e _fonte/posts/*.json.

Uso:  python3 _fonte/gerar.py            (a partir da pasta raiz do site)
"""
import json, os, re, html, datetime, glob

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, '_fonte')
DOMINIO = 'https://mrassessoriaecommerce.com.br'
ZAP = ('https://wa.me/5547992125279?text=Ol%C3%A1!%20Vim%20pelo%20site%20da%20MR%20'
       'e%20quero%20solicitar%20um%20diagn%C3%B3stico%20gratuito.')
ICO_ZAP = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s1 2.6 1.1 2.7c.1.2 1.9 2.9 4.6 4 1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.2-.1Z"/></svg>')
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']

E = lambda s: html.escape(str(s or ''), quote=True)


def data_br(iso):
    d = datetime.date.fromisoformat(iso[:10])
    return f'{d.day} de {MESES[d.month - 1]} de {d.year}'


def head(titulo, descricao, url, raiz='', extra='', tipo='website', imagem=None, busca=''):
    img = imagem or f'{DOMINIO}/og-image.jpg'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<!-- Google tag (gtag.js) - Google Ads MR -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18627342293"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'AW-18627342293');
  /* Conversao: clique em qualquer link de WhatsApp do site */
  (function () {{
    var ultimo = 0;
    document.addEventListener('click', function (e) {{
      var a = e.target && e.target.closest ? e.target.closest('a[href*="wa.me"], a[href*="api.whatsapp.com"], a[href*="whatsapp://"]') : null;
      if (!a) {{ return; }}
      var agora = Date.now(); if (agora - ultimo < 1500) {{ return; }} ultimo = agora;
      gtag('event', 'conversion', {{ 'send_to': 'AW-18627342293/HlSWCJL0vMkdENXfmrJF', 'value': 1.0, 'currency': 'BRL' }});
    }}, true);
  }})();
</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title>
<meta name="claude:search" content="{E(busca or descricao)}">
<meta name="description" content="{E(descricao)}">
<link rel="canonical" href="{E(url)}">
<meta name="theme-color" content="#0A0A0B">
<link rel="icon" type="image/png" href="{raiz}favicon.png">
<link rel="apple-touch-icon" href="{raiz}apple-touch-icon.png">
<meta property="og:type" content="{tipo}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="MR Assessoria para E-commerce">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(descricao)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(img)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{raiz}estilo.css">
{extra}
</head>
<body>
'''


def topo(atual='', raiz=''):
    itens = [('servicos.html', 'Serviços'), ('resultados.html', 'Resultados'), ('sobre.html', 'Quem somos'), ('diagnostico.html#duvidas', 'Dúvidas')]
    links = ''.join(f'<a href="{raiz}{h}"{" aria-current=\"page\"" if h.split("#")[0] == atual else ""}>{t}</a>' for h, t in itens)
    return f'''<header class="topo">
  <div class="wrap">
    <a class="logo" href="{raiz}index.html" aria-label="MR Assessoria, página inicial"><img src="{raiz}assets/logo-mr.webp" alt="MR Assessoria para E-commerce" width="680" height="380"></a>
    <nav aria-label="Páginas">{links}</nav>
    <a class="btn btn-ouro" href="{raiz}diagnostico.html">Diagnóstico gratuito</a>
    <button class="menu-btn" type="button" aria-label="Abrir menu" aria-expanded="false"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
</header>
'''


def rodape(raiz='', alvo_fixa=None, scripts=''):
    alvo = alvo_fixa or f'{raiz}diagnostico.html'
    return f'''<footer class="rodape">
  <div class="wrap grade">
    <div><img src="{raiz}assets/logo-mr.webp" alt="MR Assessoria para E-commerce" width="680" height="380" loading="lazy"><p class="lema">Nós executamos, você cresce.</p><p>Assessoria de marketplaces para fabricantes e importadores.</p></div>
    <div><h4>Páginas</h4><ul><li><a href="{raiz}servicos.html">Serviços</a></li><li><a href="{raiz}resultados.html">Resultados</a></li><li><a href="{raiz}sobre.html">Quem somos</a></li><li><a href="{raiz}diagnostico.html">Diagnóstico gratuito</a></li><li><a href="{raiz}blog/">Conteúdos</a></li></ul></div>
    <div><h4>Contato</h4><ul><li><a href="{ZAP}" target="_blank" rel="noopener">WhatsApp (47) 99212-5279</a></li><li><a href="https://www.instagram.com/mrassessoriaparaecommerce/" target="_blank" rel="noopener">@mrassessoriaparaecommerce</a></li><li>Rio do Sul, SC</li></ul></div>
    <div><h4>Assessorados</h4><ul><li><a href="https://calculadora.mrassessoriaecommerce.com.br">Calculadora MR</a></li><li><a href="{raiz}privacidade.html">Privacidade</a></li><li><a href="{raiz}termos.html">Termos de uso</a></li></ul></div>
  </div>
  <div class="wrap base"><span>© 2026 MR Assessoria para E-commerce · CNPJ 70.064.250/0001-70</span><span>Atendemos fabricantes e importadores de todo o Brasil</span></div>
</footer>

<div class="fixa" id="fixa"><a class="btn btn-ouro" href="{alvo}">Diagnóstico gratuito</a><a class="btn btn-zap" href="{ZAP}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{ICO_ZAP}</a></div>

<dialog class="zoom" id="zoom" aria-label="Print ampliado"><button class="fechar" type="button" aria-label="Fechar">×</button><div class="imgs"></div><p class="leg"></p></dialog>
<script src="{raiz}app.js"></script>
{scripts}
</body>
</html>
'''


def formulario(titulo='Peça seu diagnóstico'):
    return f'''<form class="form" id="lead" novalidate>
        <h3>{E(titulo)}</h3>
        <fieldset><legend>Sua empresa é</legend>
          <div class="perfis">
            <label><input type="radio" name="perfil" value="Fabricante"><span>Fabricante</span></label>
            <label><input type="radio" name="perfil" value="Importador"><span>Importador</span></label>
            <label><input type="radio" name="perfil" value="Revendedor"><span>Revendo de terceiros</span></label>
          </div>
        </fieldset>
        <div class="aviso-rev" id="avisoRev" hidden>Nossa assessoria é exclusiva para fabricantes e importadores, porque o método depende de controle de produto, estoque e preço. Obrigado pelo interesse.</div>
        <div id="campos" style="display:grid;gap:16px">
          <div class="duplo"><label>Seu nome<input name="nome" autocomplete="name"></label><label>WhatsApp<input name="zap" type="tel" inputmode="numeric" autocomplete="tel" placeholder="(47) 99999-9999"></label></div>
          <div class="duplo"><label>Empresa<input name="empresa" autocomplete="organization"></label><label>O que vocês fabricam? (opcional)<input name="nicho" placeholder="Ex.: utilidades domésticas"></label></div>
          <label class="aceite"><input type="checkbox" name="aceite"><span>Concordo com a <a href="/privacidade.html" target="_blank">Política de Privacidade</a>. Meus dados serão usados só para contato comercial (LGPD).</span></label>
          <p class="erro" id="erro" role="alert"></p>
          <button class="btn btn-ouro" type="submit">Quero meu diagnóstico gratuito</button>
        </div>
      </form>
      <div class="form ok" id="ok" hidden><h3 id="okTit">Pedido recebido.</h3><p>Nossa equipe vai chamar você no WhatsApp para marcar o diagnóstico. Se quiser adiantar, envie seus dados agora:</p><a class="btn btn-ouro" id="okZap" href="https://wa.me/5547992125279" target="_blank" rel="noopener">Enviar pelo WhatsApp</a></div>'''


# ---------------------------------------------------------------- páginas
PAGINAS = {
    'index': dict(titulo='MR Assessoria | Assessoria de marketplaces para fabricantes e importadores',
                  desc='A MR vende os produtos da sua fábrica ou importadora na Shopee, Mercado Livre e TikTok Shop. Cuidamos de cadastro, anúncios, tráfego pago, SEO e atendimento. Você cuida só do estoque e da expedição.',
                  url=f'{DOMINIO}/', fixa='#diagnostico'),
    'servicos': dict(titulo='Serviços | MR Assessoria de marketplaces',
                     desc='Tudo o que a MR executa para sua fábrica vender na Shopee, Mercado Livre, TikTok Shop, Amazon e Magalu: loja, anúncios, SEO, tráfego pago, chat, atendimento 24h e precificação.',
                     url=f'{DOMINIO}/servicos.html'),
    'resultados': dict(titulo='Resultados | MR Assessoria de marketplaces',
                       desc='Prints reais dos painéis de venda de fabricantes e importadores assessorados pela MR: 27x e 22x o faturamento mensal em um ano, e R$ 5 milhões vendidos por um cliente em 2026.',
                       url=f'{DOMINIO}/resultados.html'),
    'sobre': dict(titulo='Quem somos | MR Assessoria de marketplaces',
                  desc='Conheça os sócios e a equipe da MR Assessoria, de Rio do Sul, SC: mais de seis anos dedicados a marketplaces, atendendo fabricantes e importadores de todo o Brasil.',
                  url=f'{DOMINIO}/sobre.html'),
    'diagnostico': dict(titulo='Diagnóstico gratuito | MR Assessoria de marketplaces',
                        desc='Peça um diagnóstico gratuito e descubra o potencial da sua fábrica ou importadora na Shopee, Mercado Livre e TikTok Shop. Sem compromisso, com resposta pelo WhatsApp.',
                        url=f'{DOMINIO}/diagnostico.html', fixa='#diagnostico'),
}


ORG_ID = f'{DOMINIO}/#organizacao'
ORGANIZACAO = {
    '@type': ['Organization', 'ProfessionalService'],
    '@id': ORG_ID,
    'name': 'MR Assessoria para E-commerce',
    'alternateName': 'MR Assessoria',
    'url': f'{DOMINIO}/',
    'logo': f'{DOMINIO}/assets/logo-mr.webp',
    'image': f'{DOMINIO}/og-image.jpg',
    'description': 'Assessoria de marketplaces só para fabricantes e importadores. A MR executa toda a operação na Shopee, Mercado Livre e TikTok Shop: cadastro, anúncios, SEO, tráfego pago, chat e atendimento 24h. A empresa cuida só do estoque e da expedição.',
    'slogan': 'Nós executamos, você cresce.',
    'telephone': '+55 47 99212-5279',
    'taxID': '70.064.250/0001-70',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Rio do Sul', 'addressRegion': 'SC', 'addressCountry': 'BR'},
    'areaServed': {'@type': 'Country', 'name': 'Brasil'},
    'founder': [{'@type': 'Person', 'name': 'Rafael', 'jobTitle': 'Sócio, comercial e estratégia'},
                {'@type': 'Person', 'name': 'Matheus', 'jobTitle': 'Sócio, operação'}],
    'knowsAbout': ['Shopee', 'Mercado Livre', 'TikTok Shop', 'Amazon', 'Magalu', 'Kwai Shop', 'SEO para marketplaces',
                   'Tráfego pago em marketplaces', 'Precificação para marketplaces', 'Venda direta da indústria ao consumidor'],
    'sameAs': ['https://www.instagram.com/mrassessoriaparaecommerce/'],
    'contactPoint': {'@type': 'ContactPoint', 'telephone': '+55 47 99212-5279', 'contactType': 'sales',
                     'availableLanguage': 'Portuguese', 'areaServed': 'BR'},
    'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Serviços da MR', 'itemListElement': [
        {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n}} for n in
        ['Estruturação e decoração da loja', 'Cadastro e lançamento de produtos', 'Otimização de anúncios',
         'SEO para marketplaces', 'Gestão de tráfego pago', 'Chat e atendimento 24h',
         'Precificação para o lucro', 'Rotinas diárias de melhoria', 'Fechamento mensal']]},
}
TIPO_PAGINA = {'index': 'WebPage', 'servicos': 'WebPage', 'resultados': 'WebPage', 'sobre': 'AboutPage', 'diagnostico': 'ContactPage'}
NOME_PAGINA = {'servicos': 'Serviços', 'resultados': 'Resultados', 'sobre': 'Quem somos', 'diagnostico': 'Diagnóstico gratuito'}


def schema_pagina(nome, m, corpo):
    grafo = [ORGANIZACAO,
             {'@type': 'WebSite', '@id': f'{DOMINIO}/#site', 'url': f'{DOMINIO}/', 'name': 'MR Assessoria',
              'inLanguage': 'pt-BR', 'publisher': {'@id': ORG_ID}},
             {'@type': TIPO_PAGINA.get(nome, 'WebPage'), '@id': m['url'] + '#pagina', 'url': m['url'], 'name': m['titulo'],
              'description': m['desc'], 'inLanguage': 'pt-BR', 'isPartOf': {'@id': f'{DOMINIO}/#site'}, 'about': {'@id': ORG_ID}}]
    if nome != 'index':
        grafo.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': f'{DOMINIO}/'},
            {'@type': 'ListItem', 'position': 2, 'name': NOME_PAGINA.get(nome, nome), 'item': m['url']}]})
    perguntas = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', corpo, flags=re.S)
    if perguntas:
        limpa = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
        grafo.append({'@type': 'FAQPage', '@id': m['url'] + '#perguntas', 'mainEntity': [
            {'@type': 'Question', 'name': limpa(q), 'acceptedAnswer': {'@type': 'Answer', 'text': limpa(a)}} for q, a in perguntas]})
    return f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)}</script>'


def gerar_paginas():
    for nome, m in PAGINAS.items():
        corpo = open(os.path.join(FONTE, 'paginas', nome + '.html'), encoding='utf-8').read()
        corpo = corpo.replace('{{FORM}}', formulario()).replace('{{ZAP}}', ZAP).replace('{{ICO_ZAP}}', ICO_ZAP)
        doc = head(m['titulo'], m['desc'], m['url'], extra=schema_pagina(nome, m, corpo)) + topo(nome + '.html') + '<main>\n' + corpo + '\n</main>\n' + rodape(alvo_fixa=m.get('fixa'))
        open(os.path.join(RAIZ, nome + '.html'), 'w', encoding='utf-8').write(doc)


# ---------------------------------------------------------------- blog
def carregar_posts():
    posts = []
    for f in glob.glob(os.path.join(FONTE, 'posts', '*.json')):
        p = json.load(open(f, encoding='utf-8'))
        if p.get('rascunho'):
            continue
        posts.append(p)
    posts.sort(key=lambda p: (p['data'], p.get('hora', ''), p['slug']), reverse=True)
    return posts


def sumario_e_ids(conteudo):
    """Dá id aos H2/H3 do artigo e devolve o sumário."""
    itens, usados = [], set()

    def slugify(t):
        s = re.sub(r'<[^>]+>', '', t).lower()
        s = re.sub(r'[áàâã]', 'a', s); s = re.sub(r'[éê]', 'e', s); s = re.sub(r'í', 'i', s)
        s = re.sub(r'[óôõ]', 'o', s); s = re.sub(r'ú', 'u', s); s = re.sub(r'ç', 'c', s)
        s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60] or 'secao'
        base, n = s, 2
        while s in usados:
            s = f'{base}-{n}'; n += 1
        usados.add(s); return s

    def troca(m):
        nivel, attrs, texto = m.group(1), m.group(2), m.group(3)
        i = slugify(texto)
        if nivel == '2':
            itens.append((i, re.sub(r'<[^>]+>', '', texto)))
        return f'<h{nivel} id="{i}"{attrs}>{texto}</h{nivel}>'
    novo = re.sub(r'<h([23])([^>]*)>(.*?)</h\1>', troca, conteudo, flags=re.S)
    return novo, itens


CTA_MEIO = '''<aside class="cta-meio" aria-label="Diagnóstico gratuito">
  <div><b>Sua fábrica pode vender assim nos marketplaces.</b><span>Um fabricante assessorado pela MR saiu de R$ 53 mil para R$ 1,46 milhão por mês em um ano.</span></div>
  <a class="btn btn-ouro" href="../diagnostico.html">Pedir diagnóstico gratuito</a>
</aside>'''


def artigo_html(p, posts):
    url = f'{DOMINIO}/blog/{p["slug"]}.html'
    capa = f'img/{p["slug"]}.webp'
    conteudo, toc = sumario_e_ids(p['conteudo_html'])
    # chamada no meio do texto: antes do terceiro H2 (ou do segundo, em texto curto)
    pos = [m.start() for m in re.finditer(r'<h2[ >]', conteudo)]
    if len(pos) >= 3:
        conteudo = conteudo[:pos[2]] + CTA_MEIO + conteudo[pos[2]:]
    elif len(pos) == 2:
        conteudo = conteudo[:pos[1]] + CTA_MEIO + conteudo[pos[1]:]
    faq = p.get('faq') or []
    schema = {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'BlogPosting', 'headline': p['titulo'], 'description': p['descricao'], 'image': f'{DOMINIO}/blog/{capa}',
             'datePublished': p['data'], 'dateModified': p.get('atualizado', p['data']), 'inLanguage': 'pt-BR', 'mainEntityOfPage': url,
             'author': {'@type': 'Organization', 'name': 'MR Assessoria para E-commerce', 'url': DOMINIO},
             'publisher': {'@type': 'Organization', 'name': 'MR Assessoria para E-commerce', 'logo': {'@type': 'ImageObject', 'url': f'{DOMINIO}/assets/logo-mr.webp'}},
             'keywords': p.get('palavra_chave', '')},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': f'{DOMINIO}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Conteúdos', 'item': f'{DOMINIO}/blog/'},
                {'@type': 'ListItem', 'position': 3, 'name': p['titulo'], 'item': url}]}]}
    if faq:
        schema['@graph'].append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in faq]})
    extra = (f'<link rel="stylesheet" href="blog.css">\n<meta property="article:published_time" content="{E(p["data"])}">\n'
             f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>')
    relacionados = [o for o in posts if o['slug'] != p['slug'] and o.get('categoria') == p.get('categoria')][:3]
    if len(relacionados) < 3:
        relacionados += [o for o in posts if o['slug'] != p['slug'] and o not in relacionados][:3 - len(relacionados)]
    rel_html = ''.join(cartao(o) for o in relacionados)
    toc_html = ''.join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in toc)
    faq_html = ''.join(f'<details><summary>{E(f["q"])}</summary><p>{E(f["a"])}</p></details>' for f in faq)
    fontes = p.get('fontes') or []
    fontes_html = ''.join(f'<li><a href="{E(f["url"])}" target="_blank" rel="noopener nofollow">{E(f["titulo"])}</a></li>' for f in fontes)
    corpo = f'''<main class="post">
<div class="post-topo">
  <div class="wrap">
    <nav class="migalhas" aria-label="Você está em"><a href="../index.html">Início</a><span>›</span><a href="./">Conteúdos</a><span>›</span><span>{E(p.get("categoria", ""))}</span></nav>
    <h1>{E(p["titulo"])}</h1>
    <p class="linha-fina">{E(p.get("resumo") or p["descricao"])}</p>
    <p class="meta">Por MR Assessoria · {data_br(p["data"])} · {E(p.get("leitura", 6))} min de leitura</p>
  </div>
</div>
<div class="wrap post-grade">
  <article class="post-corpo">
    <img class="capa" src="{capa}" alt="{E(p.get("capa_alt") or p["titulo"])}" width="1200" height="630">
    {f'<nav class="toc" aria-label="Neste artigo"><b>Neste artigo</b><ol>{toc_html}</ol></nav>' if toc_html else ''}
    <div class="texto">
{conteudo}
    </div>
    {f'<section class="post-faq"><h2 id="perguntas-frequentes">Perguntas frequentes</h2>{faq_html}</section>' if faq_html else ''}
  </article>
  <aside class="post-lado">
    <div class="lado-cta">
      <span class="tag">Assessoria MR</span>
      <p class="lado-tit">Sua fábrica vendendo direto ao consumidor.</p>
      <div class="lado-nums"><div><b>27x</b><span>faturamento mensal de um fabricante em 1 ano</span></div><div><b>R$ 5 mi</b><span>vendidos por um cliente em 2026</span></div></div>
      <a class="btn btn-ouro" href="../diagnostico.html">Diagnóstico gratuito</a>
      <a class="btn btn-zap" href="{ZAP}" target="_blank" rel="noopener">{ICO_ZAP}WhatsApp</a>
    </div>
  </aside>
</div>
<section class="sec escuro post-final" id="diagnostico" data-fixa-form>
  <div class="wrap">
    <div><span class="tag">Diagnóstico gratuito</span><h2>Quer saber quanto sua empresa pode vender nos marketplaces?</h2><p class="sub">A MR assume a operação inteira na Shopee, Mercado Livre e TikTok Shop. Sua empresa cuida só do estoque e da expedição.</p></div>
    <div>{formulario()}</div>
  </div>
</section>
{f'<section class="sec cinza"><div class="wrap"><h2 class="rel-tit">Continue lendo</h2><div class="cartoes">{rel_html}</div></div></section>' if rel_html else ''}
</main>
<div class="popup" id="popup" role="dialog" aria-modal="false" aria-labelledby="popTit" hidden>
  <button class="pop-x" type="button" aria-label="Fechar">×</button>
  <span class="tag">Diagnóstico gratuito</span>
  <p class="pop-tit" id="popTit">Sua fábrica pode vender 27x mais?</p>
  <p>Foi o que um fabricante de utilidades domésticas conseguiu em 1 ano com a MR. Descubra o potencial do seu produto.</p>
  <a class="btn btn-ouro" href="../diagnostico.html" data-pop-cta>Quero meu diagnóstico</a>
</div>
'''
    return (head(p.get('seo_titulo') or p['titulo'] + ' | MR Assessoria', p['descricao'], url, raiz='../', extra=extra, tipo='article',
                 imagem=f'{DOMINIO}/blog/{capa}', busca=f'Artigo do blog da MR Assessoria: {p["titulo"]}. {p["descricao"]}')
            + topo('', '../') + corpo + rodape('../', '#diagnostico', '<script src="blog.js"></script>'))


def cartao(o):
    return (f'<a class="cartao" href="{o["slug"]}.html"><img src="img/{o["slug"]}.webp" alt="" loading="lazy" width="1200" height="630">'
            f'<div><span class="cat">{E(o.get("categoria", ""))}</span><h3>{E(o["titulo"])}</h3><p>{E(o["descricao"])}</p>'
            f'<small>{data_br(o["data"])} · {E(o.get("leitura", 6))} min</small></div></a>')


def gerar_blog():
    posts = carregar_posts()
    os.makedirs(os.path.join(RAIZ, 'blog', 'img'), exist_ok=True)
    for p in posts:
        open(os.path.join(RAIZ, 'blog', p['slug'] + '.html'), 'w', encoding='utf-8').write(artigo_html(p, posts))
    cats = []
    for p in posts:
        if p.get('categoria') and p['categoria'] not in cats:
            cats.append(p['categoria'])
    destaque = posts[0] if posts else None
    resto = posts[1:]
    filtros = ''.join(f'<button type="button" class="filtro" data-cat="{E(c)}">{E(c)}</button>' for c in cats)
    cards = ''.join(cartao(o).replace('<a class="cartao"', f'<a class="cartao" data-cat="{E(o.get("categoria", ""))}"', 1) for o in resto)
    dest_html = ''
    if destaque:
        dest_html = (f'<a class="destaque" href="{destaque["slug"]}.html"><img src="img/{destaque["slug"]}.webp" alt="" width="1200" height="630">'
                     f'<div><span class="cat">{E(destaque.get("categoria", ""))} · mais recente</span><h2>{E(destaque["titulo"])}</h2><p>{E(destaque["descricao"])}</p>'
                     f'<span class="link-seta">Ler artigo</span></div></a>')
    corpo = f'''<main>
<section class="blog-topo escuro"><div class="wrap">
  <h1>Conteúdos para fabricantes e importadores que querem vender nos marketplaces</h1>
  <p class="sub">Estratégia, números e o que muda na Shopee, Mercado Livre e TikTok Shop, explicado por quem opera marketplaces todos os dias.</p>
</div></section>
<section class="sec" style="padding-top:48px"><div class="wrap">
  {dest_html}
  {f'<div class="filtros"><button type="button" class="filtro on" data-cat="">Todos</button>{filtros}</div>' if cats and resto else ''}
  <div class="cartoes" id="lista">{cards}</div>
  {'' if posts else '<p>Os primeiros conteúdos estão a caminho.</p>'}
</div></section>
<section class="sec escuro post-final" id="diagnostico" data-fixa-form>
  <div class="wrap">
    <div><span class="tag">Diagnóstico gratuito</span><h2>Quer saber quanto sua empresa pode vender nos marketplaces?</h2><p class="sub">A MR assume a operação inteira. Sua empresa cuida só do estoque e da expedição.</p></div>
    <div>{formulario()}</div>
  </div>
</section>
</main>
<div class="popup" id="popup" role="dialog" aria-modal="false" aria-labelledby="popTit" hidden>
  <button class="pop-x" type="button" aria-label="Fechar">×</button>
  <span class="tag">Diagnóstico gratuito</span>
  <p class="pop-tit" id="popTit">Sua fábrica pode vender 27x mais?</p>
  <p>Foi o que um fabricante de utilidades domésticas conseguiu em 1 ano com a MR. Descubra o potencial do seu produto.</p>
  <a class="btn btn-ouro" href="../diagnostico.html" data-pop-cta>Quero meu diagnóstico</a>
</div>
'''
    doc = (head('Conteúdos sobre marketplaces para fabricantes | MR Assessoria',
                'Artigos sobre como fabricantes e importadores vendem mais na Shopee, Mercado Livre e TikTok Shop: estratégia, precificação, anúncios e tendências.',
                f'{DOMINIO}/blog/', raiz='../', extra='<link rel="stylesheet" href="blog.css">')
           + topo('', '../') + corpo + rodape('../', '#diagnostico', '<script src="blog.js"></script>'))
    open(os.path.join(RAIZ, 'blog', 'index.html'), 'w', encoding='utf-8').write(doc)
    return posts


def gerar_sitemap(posts):
    hoje = datetime.date.today().isoformat()
    urls = [(f'{DOMINIO}/', hoje, '1.0'), (f'{DOMINIO}/servicos.html', hoje, '0.8'), (f'{DOMINIO}/resultados.html', hoje, '0.8'),
            (f'{DOMINIO}/sobre.html', hoje, '0.7'), (f'{DOMINIO}/diagnostico.html', hoje, '0.9'), (f'{DOMINIO}/blog/', hoje, '0.7')]
    urls += [(f'{DOMINIO}/blog/{p["slug"]}.html', p.get('atualizado', p['data'])[:10], '0.6') for p in posts]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>\n' for u, d, pr in urls)
    xml += '</urlset>\n'
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    open(os.path.join(RAIZ, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nDisallow: /_fonte/\n\nSitemap: {DOMINIO}/sitemap.xml\n')


if __name__ == '__main__':
    gerar_paginas()
    posts = gerar_blog()
    gerar_sitemap(posts)
    print(f'ok: {len(PAGINAS)} páginas, {len(posts)} artigos')
