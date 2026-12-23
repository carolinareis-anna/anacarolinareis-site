#!/usr/bin/env python3
"""Gera uma página estática por artigo (artigos.json -> <slug>.html), a lista de artigos
(artigos.html), os três mais recentes na página inicial, os "Artigos sobre este tema" das
páginas de área e o sitemap.xml. Tudo em HTML pronto, para o Google encontrar os links.

Campos de cada artigo: slug, titulo, area, data (AAAA-MM-DD), resumo, corpo (lista de
parágrafos; o que começa com "## " vira subtítulo), fonte, post (Instagram), video (Short),
pagina (opcional: página fixa do tema, da lista PAGINAS_NOMES)
e atualizado (AAAA-MM-DD, opcional, quando o texto for revisto).

Uso, na raiz do repositório:  python3 ferramentas/gerar_artigos.py
Roda sozinho no GitHub (Actions) sempre que artigos.json muda.
"""
import html
import json
import os
import re
from datetime import date

from topo import topo

SITE = "https://anacarolinareis.adv.br"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = "<!-- gerado por ferramentas/gerar_artigos.py -->"

# Páginas fixas do site que entram no mapa (endereço, data da última mudança de conteúdo).
# "" e "artigos" usam a data do artigo mais recente.
PAGINAS = [
    ("", ""),
    ("para-empresas", "2026-12-23"),
    ("direito-civil-aruja", "2026-12-23"),
    ("direito-de-familia-aruja", "2026-12-23"),
    ("direito-imobiliario-aruja", "2026-12-23"),
    ("divorcio-e-inventario-aruja", "2026-12-23"),
    ("direito-do-consumidor", "2026-12-23"),
    ("produto-com-defeito", "2026-12-23"),
    ("batida-de-carro-quem-paga", "2026-12-23"),
    ("pensao-alimenticia-aruja", "2026-12-23"),
    ("guarda-e-convivencia", "2026-12-23"),
    ("artigos", ""),
    ("politica-de-privacidade", "2026-11-15"),
]
# Área do artigo -> página de área (endereço, nome do link).
AREAS = {
    "Consumidor": ("direito-do-consumidor", "Direito do Consumidor em Arujá"),
    "Família": ("pensao-alimenticia-aruja", "Pensão alimentícia em Arujá"),
    "Cível": ("direito-civil-aruja", "Direito Civil em Arujá"),
    "Imobiliário": ("direito-imobiliario-aruja", "Direito Imobiliário em Arujá"),
    "Tributário": ("para-empresas", "Direito Empresarial em Arujá"),
    "Empresarial": ("para-empresas", "Direito Empresarial em Arujá"),
    "Trabalhista": ("para-empresas", "Direito Empresarial em Arujá"),
    "Para empresas": ("para-empresas", "Direito Empresarial em Arujá"),
}
# Página de área -> áreas dos artigos que ela lista.
TEMAS = {
    "direito-civil-aruja": ["Cível"],
    "direito-de-familia-aruja": ["Família"],
    "para-empresas": ["Tributário", "Empresarial", "Trabalhista", "Imobiliário", "Para empresas"],
    "direito-imobiliario-aruja": ["Imobiliário", "Tributário"],
    "direito-do-consumidor": ["Consumidor"],
    "produto-com-defeito": ["Consumidor"],
    "pensao-alimenticia-aruja": ["Família"],
    "guarda-e-convivencia": ["Família"],
    "batida-de-carro-quem-paga": [],
}
# Páginas que o campo opcional "pagina" do artigo pode indicar, no lugar da página da área.
PAGINAS_NOMES = {
    "batida-de-carro-quem-paga": "Batida de carro: quem paga",
    "divorcio-e-inventario-aruja": "Divórcio e inventário em Arujá",
    "guarda-e-convivencia": "Guarda e convivência em Arujá",
    "produto-com-defeito": "Produto com defeito",
}
RESERVADOS = {p for p, _ in PAGINAS} | {"index", "404", "area-do-cliente", "painel"}


def esc(s):
    return html.escape(s or "", quote=True)


def data_br(d):
    p = (d or "").split("-")
    return f"{p[2]}/{p[1]}/{p[0]}" if len(p) == 3 else ""


def ler(nome):
    with open(os.path.join(RAIZ, nome), encoding="utf-8") as f:
        return f.read()


def trocar_meta(head, a, url):
    titulo = f"{a['titulo']} | Ana Carolina Reis"
    resumo = a.get("resumo") or a["titulo"]
    head = re.sub(r"<title>.*?</title>", f"<title>{esc(titulo)}</title>", head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="{esc(resumo)}">', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head, count=1)
    head = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="article">', head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(titulo)}">', head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  f'<meta property="og:description" content="{esc(resumo)}">', head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', head, count=1)
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a["titulo"],
            "description": resumo,
            "datePublished": a.get("data") or None,
            "dateModified": a.get("atualizado") or a.get("data") or None,
            "inLanguage": "pt-BR",
            "mainEntityOfPage": url,
            "image": f"{SITE}/og-image.jpg",
            "articleSection": a.get("area") or None,
            "author": {"@type": "Person", "@id": f"{SITE}/#advogada", "name": "Ana Carolina Reis",
                       "jobTitle": "Advogada", "identifier": "OAB/SP 487.883", "url": f"{SITE}/#sobre"},
            "publisher": {"@type": "LegalService", "@id": f"{SITE}/#escritorio", "name": "Ana Carolina Reis — Advocacia & Consultoria Jurídica",
                          "url": f"{SITE}/", "logo": {"@type": "ImageObject", "url": f"{SITE}/logo-ac.png"}},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Artigos", "item": f"{SITE}/artigos"},
                {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": url},
            ],
        },
    ]
    ld[0] = {k: v for k, v in ld[0].items() if v is not None}
    bloco = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return head.replace("</head>", bloco + "</head>", 1)


def cartao(o):
    return (f'<a class="art-c" href="{esc(o["slug"])}"><small>{esc(o.get("area") or "Artigo")}</small>'
            f'<b>{esc(o["titulo"])}</b><span>{esc(o.get("resumo"))}</span></a>')


def corpo(a, outros):
    meta = esc(((a.get("area") + " · ") if a.get("area") else "") + data_br(a.get("data")))
    if a.get("atualizado"):
        meta += " · atualizado em " + data_br(a["atualizado"])
    ps = "".join(f"<h2>{esc(p[3:])}</h2>" if p.startswith("## ") else f"<p>{esc(p)}</p>" for p in a.get("corpo") or [])
    fonte = f'<p class="art-meta">Fundamento: {esc(a["fonte"])}</p>' if a.get("fonte") else ""
    links = ""
    if a.get("post"):
        links += (f'<a class="btn btn-g btn-sm" href="{esc(a["post"])}" target="_blank" rel="noopener">'
                  "Ver a publicação no Instagram</a> ")
    if a.get("video"):
        links += (f'<a class="btn btn-g btn-sm" href="{esc(a["video"])}" target="_blank" rel="noopener">'
                  "Ver o vídeo no YouTube</a>")
    links = f'<p class="art-links">{links.strip()}</p>' if links else ""
    area = AREAS.get(a.get("area"))
    if a.get("pagina") in PAGINAS_NOMES:
        area = (a["pagina"], PAGINAS_NOMES[a["pagina"]])
    mais = f'<p>Mais sobre o tema: <a href="{area[0]}">{esc(area[1])}</a>.</p>' if area else ""
    autora = ('<p class="art-autora"><b>Ana Carolina Reis</b> · Advogada · OAB/SP 487.883 · Arujá/SP. '
              '<a href="./#sobre">Sobre a advogada</a> · <a href="./#contato">Contato</a></p>')
    rel = ""
    if outros:
        cards = "".join(cartao(o) for o in outros)
        rel = ('<section class="sec sec-alt"><div class="wrap"><div class="sec-h"><span class="eyebrow">Leia também</span>'
               f'<h2>Outros artigos.</h2></div><div class="art-g">{cards}</div></div></section>')
    return (
        '<main id="conteudo">'
        + topo([("Início", "./"), ("Artigos", "artigos"), (a.get("area") or "Artigo", None)],
               esc(a["titulo"]), texto=esc(a.get("resumo")), classe="tp-art")
        +         '<section class="sec" style="padding-top:24px"><div class="wrap"><article class="art-body">'
        f'<p class="art-meta">{meta}</p>{ps}{mais}{fonte}'
        '<p class="art-meta">Conteúdo informativo, que não substitui a análise de cada caso.</p>'
        f'{autora}{links}</article></div></section>{rel}</main>'
    )


def parecidos(a, artigos, n=3):
    """Mesma área primeiro; depois as da mesma página de área; depois as demais."""
    pg = (AREAS.get(a.get("area")) or ("",))[0]
    def peso(o):
        if o.get("area") == a.get("area"):
            return 0
        return 1 if pg and (AREAS.get(o.get("area")) or ("",))[0] == pg else 2
    return sorted((o for o in artigos if o is not a), key=peso)[:n]


def entre(s, nome, conteudo):
    """Troca o que está entre <!-- nome --> e <!-- /nome -->."""
    ini, fim = f"<!-- {nome} -->", f"<!-- /{nome} -->"
    if ini not in s or fim not in s:
        print("marcador não encontrado:", nome)
        return s
    return s[:s.index(ini) + len(ini)] + conteudo + s[s.index(fim):]


def gravar(nome, s):
    if ler(nome) != s:
        with open(os.path.join(RAIZ, nome), "w", encoding="utf-8") as f:
            f.write(s)


def main():
    artigos = [a for a in json.loads(ler("artigos.json")) if a and a.get("slug") and a.get("titulo")]
    modelo = ler("artigos.html")
    i, j = modelo.index("<main"), modelo.index("</main>") + len("</main>")
    head_fim = modelo.index("</head>") + len("</head>")
    gerados = []
    for a in artigos:
        slug = a["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in RESERVADOS:
            print("slug ignorado:", slug)
            continue
        caminho = os.path.join(RAIZ, slug + ".html")
        if os.path.exists(caminho) and MARCA not in ler(slug + ".html"):
            print("já existe uma página fixa com esse nome, não sobrescrevo:", slug)
            continue
        url = f"{SITE}/{slug}"
        outros = parecidos(a, artigos)
        head = trocar_meta(modelo[:head_fim], a, url)
        pagina = head + modelo[head_fim:i] + corpo(a, outros) + modelo[j:]
        pagina = pagina.replace("<html lang=\"pt-BR\">", "<html lang=\"pt-BR\">" + MARCA, 1) if MARCA not in pagina else pagina
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(pagina)
        gerados.append(a)
    # Lista de artigos, página inicial e páginas de área: links prontos no HTML.
    gravar("artigos.html", entre(ler("artigos.html"), "lista-artigos",
                                 '<div class="art-g">' + "".join(cartao(a) for a in gerados) + "</div>"))
    gravar("index.html", entre(ler("index.html"), "artigos-recentes", "".join(cartao(a) for a in gerados[:3])))
    for pg, areas in TEMAS.items():
        do_tema = [a for a in gerados if a.get("area") in areas or a.get("pagina") == pg]
        bloco = ""
        if do_tema:
            mais = len(do_tema) > 9
            do_tema = do_tema[:9]
            bloco = ('<section class="sec sec-alt"><div class="wrap"><div class="sec-h"><span class="eyebrow">Artigos</span>'
                     '<h2>Artigos sobre este tema.</h2></div><div class="art-g">'
                     + "".join(cartao(a) for a in do_tema) + "</div>"
                     + ('<p class="art-all"><a class="btn btn-g" href="artigos">Ver todos os artigos</a></p>' if mais else "")
                     + "</div></section>")
        gravar(pg + ".html", entre(ler(pg + ".html"), "artigos-do-tema", bloco))
    recente = max([a.get("atualizado") or a.get("data") or "" for a in gerados] or [""]) or date.today().isoformat()
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, quando in PAGINAS:
        linhas.append(f"<url><loc>{SITE}/{p}</loc><lastmod>{quando or recente}</lastmod></url>")
    for a in gerados:
        linhas.append(f"<url><loc>{SITE}/{a['slug']}</loc><lastmod>{a.get('atualizado') or a.get('data') or recente}</lastmod></url>")
    linhas.append("</urlset>")
    with open(os.path.join(RAIZ, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    print(f"{len(gerados)} páginas de artigo; sitemap com {len(PAGINAS) + len(gerados)} endereços.")


if __name__ == "__main__":
    main()
